# -*- coding: utf-8 -*-
r"""
Zero-dependency English manuscript auditor (v3) for eng-paper-en.
Supports single-file or multi-file (\input / \include) .tex projects with
external .bib auto-detection, plus .md and .docx across EN-Robotics / EN-Mechanics.
"""
import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal
from pathlib import Path
import unicodedata

CURRENT_YEAR = date.today().year
RECENT_START = CURRENT_YEAR - 4

VENUE_BASELINES = {
    "EN-Robotics": {
        "title_range": (8, 15),
        "abs_range": (140, 230),
        "abs_sents": (6, 10),
        "kw_range": (4, 6),
        "ref_range": (24, 50),
        "recency_min": 0.30,
    },
    "EN-Mechanics": {
        "title_range": (7, 14),
        "abs_range": (170, 300),
        "abs_sents": (7, 13),
        "kw_range": (4, 7),
        "ref_range": (28, 95),
        "recency_min": 0.20,
    },
}

# Hard AI clichés (FAIL) vs mild stylistic warnings (WARN)
AI_CLICHES_HARD = [
    r"\bdelve into\b",
    r"\bshed light on\b",
    r"\bpave the way\b",
    r"\bgroundbreaking\b",
    r"\brevolutionary\b",
    r"\bgame[- ]changing\b",
    r"\bplethora of\b",
    r"\bmyriad of\b",
    r"\btapestry\b",
    r"\btestament to\b",
]

AI_CLICHES_MILD = [
    r"\bmultifaceted\b",
    r"\bit is worth noting\b",
    r"\bseamlessly\b",
    r"\bholistic\b",
    r"\bsynergy\b",
    r"\bunderscores?\b",
    r"\bcrucial role\b",
    r"\butilize[sd]?\b",
    r"\bfacilitate[sd]?\b",
    r"\bparamount\b",
    r"\bpivotal\b",
    r"\bintricate\b",
    r"\brealm\b",
    r"\bleverag(?:e|es|ing)\b",
    r"\btailored\b",
    r"\bfoster(?:s|ing)?\b",
]

DEFENSIVE_HEDGE_EN_PATTERNS = [
    r"\bit should be noted that\b",
    r"\bit is important to note that\b",
    r"\bone should keep in mind that\b",
    r"\bcaution should be exercised when\b",
    r"\bit must be acknowledged that\b",
    r"\b(?:although|while)\b[^.!?\n]{1,65}\b(?:promising|encouraging|effective)\b[^.!?\n]{0,35},\s*(?:further|more|additional)\s+(?:research|investigation|study|studies|work)\s+(?:is|are)\s+(?:needed|required|warranted)\b",
    r"\bdue to\s+(?:unavoidable|potential|various|uncontrollable)\s+(?:noise|disturbances|uncertainties|factors)\b",
    r"\b(?:may|might|could)\s+potentially\b",
    r"\b(?:could|might)\s+possibly\b",
    r"\bto some extent\b",
]


def check_ai_syntactic_tells(raw: str) -> list[str]:
    """Detect structural LLM writing patterns scaled by document word length."""
    tells = []
    n_words = max(len(re.findall(r"[A-Za-z]+", raw)), 1)
    k_words = max(n_words / 1000.0, 0.25)

    trail = len(re.findall(r",\s*(?:thereby|thus|hence)\s+[a-z]{3,}ing\b", raw, re.I))
    if trail >= 2 and (n_words < 1500 or (trail / k_words) >= 1.2):
        tells.append(f"trailing ', thereby/thus + -ing' ({trail}x)")
    if re.search(
        r"\b(?:overall|in summary|in conclusion),?\s+(?:these|the)\s+(?:results|findings|experiments)\s+(?:clearly\s+)?(?:confirm|demonstrate|validate|verify|prove)\s+the\s+(?:effectiveness|efficacy|superiority|robustness)\b",
        raw,
        re.I,
    ):
        tells.append("hollow effectiveness/superiority wrap-up")
    openers = len(re.findall(r"(?:^|[.!?]\s+)(?:Moreover|Furthermore|Additionally|Notably|Importantly),", raw))
    if openers >= 3 and (openers / k_words) >= 2.0:
        tells.append(f"clustered transition openers ({openers}x / {n_words}w)")
    fc = len(re.findall(r"\bnot\s+(?:only|merely|just)\b[^.!?\n]{1,70}\bbut\s+(?:also|rather)\b", raw, re.I))
    if fc >= 2:
        tells.append(f"false-contrast cadence ({fc}x)")
    em_dashes = raw.count("—")
    if em_dashes >= 5 and (em_dashes / k_words) >= 2.5:
        tells.append(f"em-dash overuse ({em_dashes}x / {n_words}w)")

    # Burstiness / sentence-length rhythm check on cleaned prose (skip preamble/tables/refs)
    prose = re.split(r"(?:^|\n)#*\s*(?:References|REFERENCES)|\\bibliography\{|\\begin\{thebibliography\}", raw, maxsplit=1)[0]
    prose = re.sub(r"\\documentclass.*?\\begin\{document\}", " ", prose, flags=re.S)
    prose = re.sub(r"\\begin\{(?:table|tabular|figure|equation|align)\*?\}[\s\S]*?\\end\{(?:table|tabular|figure|equation|align)\*?\}", " ", prose)
    prose = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", prose)
    sent_lens = [len(re.findall(r"[A-Za-z0-9]+", s)) for s in re.split(r"(?<=[.!?])\s+", prose)]
    sent_lens = [w for w in sent_lens if 8 <= w <= 45]
    if len(sent_lens) >= 8:
        mean_l = sum(sent_lens) / len(sent_lens)
        std_l = (sum((x - mean_l) ** 2 for x in sent_lens) / len(sent_lens)) ** 0.5
        if std_l < 3.2 and 15.0 <= mean_l <= 26.0:
            tells.append(f"monotonous sentence rhythm (std={std_l:.1f}, mean={mean_l:.1f})")
    return tells


COLLOQUIAL_EN_PATTERNS = [
    r"\ba lot of\b",
    r"\bpretty (?:good|fast|well|small|large|much)\b",
    r"\bworks (?:well|great|fine)\b",
    r"\bgets? (?:better|worse)\b",
    r"\bvery (?:good|nice|bad|big)\b",
    r"\b(?:kind|sort) of\b",
    r"\bbasically\b",
]

CODE_LEAK_PATTERNS = [
    r"\bbottom_hit\b",
    r"\bslip_flag\b",
    r"\bmax_excess\b",
    r"\bmax excess\b",
    r"\bsim_v\d+\b",
    r"\bdata_raw\b",
    r"\bdiff\b",
]

PLACEHOLDER_PATTERNS = [
    r"\[VERIFY\]",
    r"\[DATA[_-]PENDING\]",
    r"\[X+%?\]",
    r"\[TODO[^\]]*\]",
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bXX%",
    r"\?\?\?",
]


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path, "r") as z:
        xml_bytes = z.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paras = []
    for p in root.findall(".//w:p", ns):
        texts = [t.text for t in p.findall(".//w:t", ns) if t.text]
        if texts:
            paras.append("".join(texts))
    return "\n".join(paras)


def strip_tex_comments(txt: str) -> str:
    return re.sub(r"(?<!\\)(?<!\d)%.*", "", txt)


def expand_tex_inputs(path: Path, root_dir: Path, depth: int = 0, visited: set | None = None) -> str:
    if visited is None:
        visited = set()
    rp = path.resolve()
    if depth > 5 or rp in visited or not path.exists():
        return ""
    visited.add(rp)
    raw = strip_tex_comments(path.read_text(encoding="utf-8", errors="ignore"))

    def repl(m):
        target = m.group(1).strip()
        if not target.endswith(".tex"):
            target_tex = f"{target}.tex"
        else:
            target_tex = target
        cand = path.parent / target_tex
        if not cand.exists():
            cand = root_dir / target_tex
        if cand.exists():
            return "\n" + expand_tex_inputs(cand, root_dir, depth + 1, visited) + "\n"
        return m.group(0)

    return re.sub(r"\\(?:input|include)\{([^}]+)\}", repl, raw)


def load_text(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".tex":
        return expand_tex_inputs(path, path.parent)
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_balanced_braces(txt: str, open_brace_idx: int) -> tuple[str, int]:
    """Return (content_inside_braces, index_after_closing_brace)."""
    if open_brace_idx >= len(txt) or txt[open_brace_idx] != "{":
        return "", open_brace_idx
    depth = 0
    i = open_brace_idx
    start = open_brace_idx + 1
    while i < len(txt):
        ch = txt[i]
        if ch == "\\" and i + 1 < len(txt):
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return txt[start:i], i + 1
        i += 1
    return txt[start:], len(txt)


def _expand_siunitx(txt: str) -> str:
    """Normalize siunitx macros before general command stripping so numeric metrics stay intact."""
    unit_map = {
        "percent": "%",
        "hertz": "Hz",
        "kilohertz": "kHz",
        "millisecond": "ms",
        "milliseconds": "ms",
        "second": "s",
        "seconds": "s",
        "metre": "m",
        "metres": "m",
        "millimetre": "mm",
        "centimetre": "cm",
        "kilometre": "km",
        "meter": "m",
        "meters": "m",
        "millimeter": "mm",
        "centimeter": "cm",
        "kilometer": "km",
        "kilogram": "kg",
        "newton": "N",
        "kilonewton": "kN",
        "watt": "W",
        "kilo": "k",
        "mega": "M",
        "milli": "m",
        "squared": "^2",
        "cubed": "^3",
        "pascal": "Pa",
        "kilopascal": "kPa",
        "megapascal": "MPa",
        "degree": "deg",
        "celsius": "°C",
        "degreecelsius": "°C",
        "degrees": "deg",
        "radian": "rad",
    }

    def fmt_unit(raw_u: str) -> str:
        u = re.sub(r"\\per\b", "/", raw_u.strip())
        u = re.sub(r"\\square\s*(\\[A-Za-z]+)", r"\1\\squared", u)
        u = re.sub(r"\\cubic\s*(\\[A-Za-z]+)", r"\1\\cubed", u)
        parts = [unit_map.get(tok.lstrip("\\").lower(), tok.lstrip("\\")) for tok in re.findall(r"\\[a-zA-Z]+|/|[A-Za-z%]+", u)]
        unit = "".join(parts)
        return "N·m" if unit == "Nm" else unit

    def repl_two(m: re.Match) -> str:
        val = m.group(1).strip()
        u_clean = fmt_unit(m.group(2))
        if not u_clean:
            return f" {val} "
        return f" {val}% " if u_clean == "%" else f" {val} {u_clean} "

    def repl_range(m: re.Match) -> str:
        v1, v2 = m.group(1).strip(), m.group(2).strip()
        u_clean = fmt_unit(m.group(3))
        if not u_clean:
            return f" {v1}-{v2} "
        return f" {v1}-{v2}% " if u_clean == "%" else f" {v1}-{v2} {u_clean} "

    txt = re.sub(r"\\(?:SI|qty)range\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}\s*\{([^{}]+)\}\s*\{([^{}]*)\}", repl_range, txt)
    txt = re.sub(r"\\(?:SI|qty)\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}\s*\{([^{}]*)\}", repl_two, txt)
    txt = re.sub(r"\\num\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}", r" \1 ", txt)
    txt = re.sub(r"\\ang\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}", r" \1 deg ", txt)
    return txt


def strip_latex_noise(txt: str) -> str:
    txt = _expand_siunitx(txt)
    txt = txt.replace(r"\%", "%")
    txt = re.sub(r"\\[,;! ]", " ", txt)
    txt = re.sub(r"\\(?:cite|citep|citet|ref|cref|Cref|autoref|eqref|figref|tabref|Figref|Tabref|fref|tref|label)\{[^}]*\}", " [REF] ", txt)
    # Iteratively unwrap formatting commands like \textbf{...}, \rev{...}
    for _ in range(3):
        txt = re.sub(r"\\[a-zA-Z]+\{([^{}]*)\}", r"\1", txt)
    txt = re.sub(r"\\[a-zA-Z]+\*?", " ", txt)
    txt = txt.replace("{", " ").replace("}", " ")
    return re.sub(r"\s+", " ", txt).strip()


def extract_title(raw: str, ext: str) -> str:
    if ext == ".tex":
        m = re.search(r"\\title\*?(?:\[[^\]]*\])?\s*\{", raw)
        if m:
            content, _ = extract_balanced_braces(raw, m.end() - 1)
            t = strip_latex_noise(content.replace("\\\\", " "))
            return t
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            return re.sub(r"^#+\s*", "", s).strip()
        if not s.startswith("\\") and len(s) >= 8:
            return s
    return ""


def extract_abstract(raw: str, ext: str) -> str:
    if ext == ".tex":
        m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", raw, re.S)
        if m:
            return strip_latex_noise(m.group(1))
        m2 = re.search(r"\\abstract\s*\{", raw)
        if m2:
            content, _ = extract_balanced_braces(raw, m2.end() - 1)
            return strip_latex_noise(content)
    m = re.search(
        r"(?:^|\n)#*\s*Abstract\s*[:.\-—]?\s*\n?(.*?)(?=\n\s*(?:#+\s+|\*\*)?(?:Keywords|Index Terms|1\.|I\.|Introduction)|\n\s*#+\s+)",
        raw,
        re.S | re.I,
    )
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def extract_introduction(raw: str, ext: str) -> str:
    if ext == ".tex":
        m = re.search(
            r"\\section\*?\{(?:[\dIVX]+\.?\s*)?Introduction\}(.*?)(?=\\section|\\end\{document\})",
            raw,
            re.S | re.I,
        )
        return m.group(1) if m else ""
    m = re.search(
        r"(?:^|\n)#+\s*(?:[\dIVX]+\.?\s*)?Introduction\s*\n(.*?)(?=\n#+\s+|$)",
        raw,
        re.S | re.I,
    )
    return m.group(1) if m else ""


def extract_conclusion(raw: str, ext: str) -> str:
    if ext == ".tex":
        m = re.search(
            r"\\section\*?\{Conclusions?(?:\s+and\s+Future\s+Work)?\}(.*?)(?=\\section|\\begin\{thebibliography\}|\\bibliography|\\end\{document\})",
            raw,
            re.S | re.I,
        )
        if m:
            return strip_latex_noise(m.group(1))
    m = re.search(
        r"(?:^|\n)#+\s*(?:[\dIVX]+\.?\s*)?Conclusions?\s*\n(.*?)(?=\n#+\s*(?:Acknowledgments?|References|Appendix)|$)",
        raw,
        re.S | re.I,
    )
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def extract_keywords(raw: str) -> list:
    m = re.search(
        r"\\begin\{(?:IEEEkeywords|keyword)\}(.*?)\\end\{(?:IEEEkeywords|keyword)\}",
        raw,
        re.S | re.I,
    )
    if not m:
        m_cmd = re.search(r"\\keywords\s*\{", raw, re.I)
        if m_cmd:
            kw_brace, _ = extract_balanced_braces(raw, m_cmd.end() - 1)
            kw_raw = re.sub(r"\\and\b|\\sep\b", ";", kw_brace)
            kw_raw = strip_latex_noise(kw_raw)
            return [k.strip(" .;·") for k in re.split(r"[;,·]", kw_raw) if len(k.strip(" .;·")) >= 2]
    if not m:
        m = re.search(r"(?:^|\n)\s*(?:\*\*)?(?:Keywords|Key\s*words|Index Terms)(?:\*\*)?\s*[:.\-—]\s*([^\n]+)", raw, re.I)
    if not m:
        return []
    kw_raw = re.sub(r"\\sep", ";", m.group(1))
    kw_raw = re.sub(r"\*+", "", kw_raw)
    kw_raw = re.sub(r"\s+", " ", kw_raw).strip()
    return [k.strip(" .;·") for k in re.split(r"[;,·]", kw_raw) if len(k.strip(" .;·")) >= 2]


def parse_bib_files(bib_paths: list[Path]) -> tuple[int, float, set[str]]:
    entries = 0
    years = []
    keys = set()
    for bp in bib_paths:
        if not bp.exists():
            continue
        btxt = bp.read_text(encoding="utf-8", errors="ignore")
        for km in re.finditer(r"(?:^|\n)\s*@(?!comment|preamble|string)[a-zA-Z]+\s*\{\s*([^,\s\}]+)", btxt, re.I):
            entries += 1
            keys.add(km.group(1).strip())
        for ym in re.findall(r"\byear\s*=\s*[\{\"']?\s*(19[5-9]\d|20\d{2})\s*[\}\"']?", btxt, re.I):
            yi = int(ym)
            if yi <= CURRENT_YEAR:
                years.append(yi)
    rec = sum(1 for y in years if RECENT_START <= y <= CURRENT_YEAR) / len(years) if years else 0.0
    return entries, round(rec, 3), keys


def extract_references(raw: str, ext: str, doc_path: Path, explicit_bib: Path | None) -> tuple[int, float, str, set[str]]:
    if explicit_bib is not None:
        cnt, rec, keys = parse_bib_files([explicit_bib])
        return cnt, rec, f"bib:{explicit_bib.name}", keys

    if ext == ".tex":
        bib_names = []
        for m in re.finditer(r"\\bibliography\{([^}]+)\}", raw):
            for part in m.group(1).split(","):
                p = part.strip()
                if p:
                    bib_names.append(p if p.endswith(".bib") else f"{p}.bib")
        for m in re.finditer(r"\\addbibresource\{([^}]+)\}", raw):
            p = m.group(1).strip()
            if p:
                bib_names.append(p)
        if bib_names:
            existing = []
            for bn in bib_names:
                cands = [doc_path.parent / bn] + list(doc_path.parent.rglob(Path(bn).name))
                for c in cands:
                    if c.exists() and c not in existing:
                        existing.append(c)
                        break
            if existing:
                cnt, rec, keys = parse_bib_files(existing)
                return cnt, rec, "auto-bib:" + ",".join(bp.name for bp in existing), keys

        bib_keys = set(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", raw))
        bibs = re.findall(r"\\bibitem\b", raw)
        if bibs:
            years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20\d{2})\b", raw[raw.find("\\bibitem"):]) if int(y) <= CURRENT_YEAR]
            rec = sum(1 for y in years if RECENT_START <= y <= CURRENT_YEAR) / len(years) if years else 0.0
            return len(bibs), round(rec, 3), "inline-bibitem", bib_keys

    m = re.search(r"(?:^|\n)#*\s*(?:References|REFERENCES)\s*:?\s*\n(.*)", raw, re.S)
    if not m:
        return 0, 0.0, "none", set()
    rtxt = m.group(1)
    bnums = re.findall(r"(?:^|\n)\s*\[(\d{1,3})\]", rtxt)
    cnt = max(int(x) for x in bnums) if bnums else len([ln for ln in rtxt.splitlines() if len(ln.strip()) >= 20])
    years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20\d{2})\b", rtxt) if int(y) <= CURRENT_YEAR]
    rec = sum(1 for y in years if RECENT_START <= y <= CURRENT_YEAR) / len(years) if years else 0.0
    return cnt, round(rec, 3), "inline-text", set()


def _strip_subfigures(blk: str) -> str:
    """Remove subfigure environments and \\subfloat/\\subfigure macros before checking main captions."""
    cleaned = re.sub(r"\\begin\{subfigure\*?\}.*?\\end\{subfigure\*?\}", " ", blk, flags=re.S)
    out = []
    idx = 0
    pat = re.compile(r"\\(?:subfloat|subfigure)\*?(?:\[[^\]]*\])*\s*\{")
    while idx < len(cleaned):
        m = pat.search(cleaned, idx)
        if not m:
            out.append(cleaned[idx:])
            break
        out.append(cleaned[idx:m.start()])
        _, nxt = extract_balanced_braces(cleaned, m.end() - 1)
        out.append(" ")
        idx = nxt
    return "".join(out)


LATEX_LABEL = re.compile(r"\\label\s*\{([^{}]+)\}")
LATEX_REFERENCE = re.compile(
    r"\\(?:ref|cref|Cref|autoref|Autoref|eqref|figref|tabref|Figref|Tabref|fref|tref|subref|labelcref)"
    r"\*?\s*\{([^{}]+)\}"
)
LATEX_REFERENCE_RANGE = re.compile(r"\\(?:crefrange|Crefrange)\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
LATEX_LINK_REFERENCE = re.compile(r"\\hyperref\s*\[([^\]]+)\]")


def latex_references(raw: str) -> set[str]:
    keys = set()
    for group in LATEX_REFERENCE.findall(raw):
        keys.update(label.strip() for label in group.split(",") if label.strip())
    for start, end in LATEX_REFERENCE_RANGE.findall(raw):
        keys.update((start.strip(), end.strip()))
    keys.update(label.strip() for label in LATEX_LINK_REFERENCE.findall(raw))
    return keys


def check_figures_tables_captions(raw: str, ext: str) -> tuple[list[str], list[str]]:
    orphans = []
    terse = []

    if ext == ".tex":
        references = latex_references(raw)
        for env in ("figure", "table"):
            for match in re.finditer(rf"\\begin\{{{env}\*?\}}(.*?)\\end\{{{env}\*?\}}", raw, re.S):
                block = match.group(1)
                top_block = _strip_subfigures(block) if env == "figure" else block
                for cap in re.finditer(r"\\caption\*?(?:\[[^\]]*\])?\s*\{", top_block):
                    caption, _ = extract_balanced_braces(top_block, cap.end() - 1)
                    caption = strip_latex_noise(caption)
                    if env == "figure" and len(caption.split()) < 6:
                        terse.append(caption[:50])
                parent_labels = [label.strip() for label in LATEX_LABEL.findall(top_block)]
                all_labels = set(label.strip() for label in LATEX_LABEL.findall(block))
                if all_labels and all_labels.isdisjoint(references):
                    for label in parent_labels or sorted(all_labels):
                        if not label.startswith(("sec:", "eq:", "subsec:")):
                            orphans.append(f"{env}:{label}")
    else:
        number = r"(?:S?\d+(?:[.-]\d+)?|(?-i:[IVXLCDM]+))"
        for kind, names in (("Fig.", r"Fig\.|Figure"), ("Table ", "Table")):
            caption_pattern = re.compile(
                rf"^[ \t]*(?:\*\*)?(?:{names})[ \t]*({number})[ \t]*[.:|](?:\*\*)?[ \t]+([^\n]+)",
                re.I | re.M,
            )
            declared = set()
            for match in caption_pattern.finditer(raw):
                label = match[1].upper()
                declared.add(label)
                if kind == "Fig." and len(match[2].strip().split()) < 6:
                    terse.append(f"{kind}{label}: {match[2].strip()[:40]}")
            body = caption_pattern.sub("", raw)
            callout = re.compile(rf"\b(?:{names})[ \t]*({number})(?:[a-h])?\b", re.I)
            cited = {label.upper() for label in callout.findall(body)}
            orphans.extend(f"unreferenced {kind}{label}" for label in sorted(declared - cited))
            orphans.extend(f"missing caption for {kind}{label}" for label in sorted(cited - declared))

    return orphans, terse


# Spellings commonly encountered in mechanics plots, prose and exported Word text.
UNIT_SEPARATOR = r"(?:[ \t~]*[·⋅][ \t~]*|[ \t~]+)"
COMPOUND_UNITS = (
    (rf"kg(?:[ \t]*/[ \t]*m\^?[ \t]*3|{UNIT_SEPARATOR}m\^?[ \t]*-3)", "kg/m^3"),
    (rf"g(?:[ \t]*/[ \t]*cm\^?[ \t]*3|{UNIT_SEPARATOR}cm\^?[ \t]*-3)", "g/cm^3"),
    (rf"m(?:[ \t]*/[ \t]*s\^?[ \t]*2|{UNIT_SEPARATOR}s\^?[ \t]*-2)", "m/s^2"),
    (rf"m(?:[ \t]*/[ \t]*s|{UNIT_SEPARATOR}s\^?-1)", "m/s"),
    (rf"N{UNIT_SEPARATOR}m", "N·m"),
)
METRIC_PATTERN = re.compile(
    r"(?<![\d.])(?P<number>[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d{1,3})?)"
    r"(?:[ \t~]*\$?(?P<unit>%|°[ \t]*C\b|°(?![ \t]*C\b)|(?:kg/m\^3|g/cm\^3|m/s\^2|m/s|km/h|N·m|N/mm|N/m|"
    r"kHz|Hz|MPa|mPa|kPa|Pa|mm|cm|ms|deg|rad|kN|N|kg|W|s|m)(?![A-Za-z0-9/^])))?"
    r"(?!\d|\.\d)",
)


def metric_tokens(text: str) -> set[tuple[Decimal, str]]:
    """Match common quantities by normalized spelling, preserving scale and dimensions."""
    normalized = unicodedata.normalize("NFKC", text).replace("−", "-")
    for pattern, canonical in COMPOUND_UNITS:
        normalized = re.sub(pattern + r"(?![A-Za-z0-9/^])", canonical, normalized)
    tokens = set()
    for match in METRIC_PATTERN.finditer(normalized):
        number, unit = match.groups()
        if unit is None and not any(char in number for char in ".eE"):
            continue
        symbol = re.sub(r"[ 	]+", "", unit or "")
        tokens.add((Decimal(number), "deg" if symbol == "°" else symbol))
    return tokens


def check_abstract_body_numeric_consistency(abs_txt: str, raw: str, ext: str) -> list[str]:
    if not abs_txt:
        return []
    if ext == ".tex":
        body = re.sub(r"\\begin\{abstract\}.*?\\end\{abstract\}", " ", raw, flags=re.S)
        body = re.split(r"\\(?:begin\{thebibliography\}|bibliography\{|printbibliography\b)", body, maxsplit=1)[0]
        body = strip_latex_noise(body)
    else:
        m = re.search(r"(?:^|\n)#*\s*Abstract.*?(?=\n\s*(?:#+\s+|\*\*)?(?:1\.|I\.|Introduction|Keywords)|\n\s*#+\s+)", raw, re.S | re.I)
        body = raw.replace(m.group(0), " ") if m else raw
        body = re.split(r"(?im)^[ \t]*#*[ \t]*References[ \t]*:?[ \t]*$", body, maxsplit=1)[0]
    body_tokens = metric_tokens(body)
    missing = metric_tokens(abs_txt) - body_tokens
    return [f"{number:f}{unit}" for number, unit in sorted(missing)]


def check_symbol_hygiene(raw: str, ext: str) -> list[str]:
    """Detect mixed Unicode Greek vs LaTeX commands in .tex or malformed math tokens."""
    issues = []
    greek_pairs = [
        ("α", r"\\alpha\b"), ("β", r"\\beta\b"), ("γ", r"\\gamma\b"),
        ("θ", r"\\theta\b"), ("λ", r"\\lambda\b"), ("μ", r"\\mu\b"),
        ("ρ", r"\\rho\b"), ("σ", r"\\sigma\b"), ("τ", r"\\tau\b"),
        ("φ", r"\\phi\b"), ("ω", r"\\omega\b"),
    ]
    for uni, tex_pat in greek_pairs:
        if uni in raw and re.search(tex_pat, raw):
            issues.append(f"mixed {uni} and {tex_pat[:-2]}")
    if ext == ".tex":
        # Detect obvious raw markdown **bold** left inside .tex prose
        if re.search(r"\*\*[A-Za-z0-9 ]{3,30}\*\*", raw):
            issues.append("raw markdown **bold** inside .tex")
    return issues


def check_title_and_headings(raw: str, ext: str, title: str) -> list[str]:
    issues: list[str] = []
    t = title.strip()
    if t:
        if re.match(r"^(?:(?:a|an)\s+(?:[a-z-]+\s+){0,2})?(?:study|research|investigation|analysis)\s+(?:on|of)\b", t, re.I):
            issues.append("weak title opener ('A Study/Research on')")
        if re.search(r"\b(?:novel|comprehensive|effective)\b", t, re.I):
            issues.append("title fluff (novel/comprehensive/effective)")
        if t.rstrip().endswith("."):
            issues.append("title trailing period")

    headings: list[tuple[int, str]] = []
    if ext == ".tex":
        for m in re.finditer(r"\\(sub)*section\*?\s*(?:\[[^\]]*\])?\s*\{", raw):
            subs = (m.group(1) or "")
            level = 1 + m.group(0).count("sub")
            content, _ = extract_balanced_braces(raw, m.end() - 1)
            h_txt = strip_latex_noise(content)
            if h_txt:
                headings.append((level, h_txt))
    else:
        for ln in raw.splitlines():
            m = re.match(r"^\s*(#{2,4})\s+(.+?)\s*$", ln)
            if m:
                level = len(m.group(1)) - 1  # ## -> 1, ### -> 2, #### -> 3
                h_txt = re.sub(r"\s+#+\s*$", "", m.group(2)).strip()
                if h_txt:
                    headings.append((level, h_txt))

    bare_sub_re = re.compile(
        r"^(?:method|methods|methodology|result|results|analysis|experiment|experiments|"
        r"simulation|simulations|discussion|model|modeling|evaluation|overview)$",
        re.I,
    )
    for level, h_txt in headings:
        if h_txt.rstrip().endswith("."):
            issues.append(f"heading trailing period ({h_txt[:36]})")
        clean_h = re.sub(r"^(?:[IVXLC]+\.|[A-Z]\.|\d+(?:\.\d+)*\.?|\(\d+\)|\d+\))\s+", "", h_txt.rstrip(".").strip())
        words = clean_h.split()
        if len(words) > 14:
            issues.append(f"heading >14 words ({clean_h[:36]}...)")
        if level >= 2 and bare_sub_re.match(clean_h):
            issues.append(f"bare generic subsection ({h_txt[:36]})")
    return issues


def word_jaccard(a: str, b: str) -> float:
    ta = set(re.findall(r"[a-zA-Z]{4,}", a.lower()))
    tb = set(re.findall(r"[a-zA-Z]{4,}", b.lower()))
    if not ta or not tb:
        return 0.0
    return round(len(ta & tb) / len(ta | tb), 3)


def audit(path: Path, venue: str, bib_path: Path | None = None) -> dict:
    cfg = VENUE_BASELINES[venue]
    raw = load_text(path)
    ext = path.suffix.lower()
    findings = []

    def add(item: str, status: str, val, target, note: str = ""):
        findings.append({"item": item, "status": status, "value": val, "target": target, "note": note})

    title = extract_title(raw, ext)
    t_len = len(title.split())
    lo, hi = cfg["title_range"]
    add("Title Length", "PASS" if lo <= t_len <= hi else "WARN", t_len, f"{lo}-{hi} words", title[:80])

    th_issues = check_title_and_headings(raw, ext, title)
    add("Title & Heading Quality", "WARN" if th_issues else "PASS", len(th_issues), "0", "; ".join(th_issues[:5]))

    abs_txt = extract_abstract(raw, ext)
    if not abs_txt:
        add("Abstract Presence", "FAIL", 0, "Required", "Abstract section not detected")
    else:
        a_len = len(abs_txt.split())
        alo, ahi = cfg["abs_range"]
        add("Abstract Length", "PASS" if alo <= a_len <= ahi else "WARN", a_len, f"{alo}-{ahi} words")

        sents = len([s for s in re.split(r"(?<=[.!?])\s+", abs_txt) if len(s) > 6])
        slo, shi = cfg["abs_sents"]
        add("Abstract Sentences", "PASS" if slo <= sents <= shi else "WARN", sents, f"{slo}-{shi}")

        abs_norm = _expand_siunitx(abs_txt).replace(r"\%", "%")
        has_num = bool(re.search(r"\d+(\.\d+)?\s*(%|ms|Hz|kHz|mm|cm|m/s|km/h|fps|deg|°|N·m|Nm|N|kN|kPa|MPa|kg|rad/s|RMSE|x)", abs_norm, re.I))
        add("Abstract Numeric Metric", "PASS" if has_num else "WARN", has_num, "True", "Include >=1 quantitative metric")

        has_leak = bool(re.search(r"(\[\d+\]|\[REF\]|\bFig\.?\s*\d+|\bFigure\s*\d+)", abs_txt))
        add("Abstract Forbidden Refs/Figs", "FAIL" if has_leak else "PASS", has_leak, "False", "No citations or figure tags inside Abstract")

    conc_txt = extract_conclusion(raw, ext)
    if abs_txt and conc_txt:
        overlap = word_jaccard(abs_txt, conc_txt)
        add("Abstract-Conclusion Overlap", "WARN" if overlap > 0.55 else "PASS", overlap, "<=0.55", "Conclusion should synthesize verified rules rather than paraphrase Abstract")

    missing_nums = check_abstract_body_numeric_consistency(abs_txt, raw, ext)
    add("Abstract-Body Numeric Consistency", "WARN" if missing_nums else "PASS", len(missing_nums), "0 mismatches", ", ".join(missing_nums[:6]))

    sym_issues = check_symbol_hygiene(raw, ext)
    add("Math Symbol Hygiene", "WARN" if sym_issues else "PASS", len(sym_issues), "0", ", ".join(sym_issues[:6]))

    intro_txt = extract_introduction(raw, ext)
    if intro_txt and len(intro_txt.split()) > 80:
        if ext == ".tex":
            cite_keys = set()
            for cm in re.findall(r"\\(?:cite|citep|citet)\{([^}]+)\}", intro_txt):
                for x in cm.split(","):
                    if x.strip():
                        cite_keys.add(x.strip())
            intro_cites = len(cite_keys)
        else:
            unique_cites = set()
            for grp in re.findall(r"\[([\d,\s\-–]+)\]", intro_txt):
                for part in re.split(r"[,，\s]+", grp):
                    m_rng = re.match(r"^(\d+)[\-–](\d+)$", part.strip())
                    if m_rng:
                        a, b = int(m_rng.group(1)), int(m_rng.group(2))
                        if a <= b <= a + 30:
                            unique_cites.update(str(k) for k in range(a, b + 1))
                    elif part.strip().isdigit():
                        unique_cites.add(part.strip())
            for ay in re.findall(r"\([A-Z][a-z]+(?:\s+et\s+al\.)?,?\s*(?:19|20)\d{2}\)", intro_txt):
                unique_cites.add(ay)
            intro_cites = len(unique_cites)
        add("Intro Citation Density", "PASS" if intro_cites >= 5 else "WARN", intro_cites, ">=5 unique citations", "48%–56% of total citations typically sit in Intro/Related Work")

    kws = extract_keywords(raw)
    klo, khi = cfg["kw_range"]
    is_ieeeconf = (ext == ".tex") and bool(re.search(r"\\documentclass(?:\[[^\]]*\])?\{ieeeconf\}", raw))
    if is_ieeeconf and not kws:
        add("Keywords Count", "PASS", 0, "optional", "Optional in ieeeconf conference template")
    else:
        add("Keywords Count", "PASS" if klo <= len(kws) <= khi else "WARN", len(kws), f"{klo}-{khi}", ", ".join(kws[:6]))

    ref_cnt, rec_ratio, ref_src, bib_keys = extract_references(raw, ext, path, bib_path)
    rlo, rhi = cfg["ref_range"]
    if ref_cnt == 0:
        add("References Count", "WARN", 0, f"{rlo}-{rhi}", "No bibliography detected; pass --bib <file.bib> if external")
    else:
        add("References Count", "PASS" if rlo <= ref_cnt <= rhi else "WARN", ref_cnt, f"{rlo}-{rhi}", ref_src)
        add(f"Recent 5-Year Share ({RECENT_START}-{CURRENT_YEAR})", "PASS" if rec_ratio >= cfg["recency_min"] else "WARN", f"{round(rec_ratio*100,1)}%", f">={round(cfg['recency_min']*100)}%")

    if ext == ".tex" and bib_keys:
        cited_all = set()
        for cm in re.findall(r"\\(?:cite\w*|Cite\w*)(?:\[[^\]]*\])*\{([^}]+)\}", raw):
            for ck in cm.split(","):
                if ck.strip():
                    cited_all.add(ck.strip())
        missing_bib_keys = sorted(cited_all - bib_keys)
        add(
            "BibTeX Key Sync",
            "WARN" if missing_bib_keys else "PASS",
            len(missing_bib_keys),
            "0 undefined",
            ", ".join(missing_bib_keys[:6]) if missing_bib_keys else "All cited keys found in bibliography",
        )

    if ext == ".tex":
        vert_specs = [m.group(1) for m in re.finditer(r"\\begin\{tabular\*?\}(?:\{[^}]*\})?\{([^}]+)\}", raw) if "|" in m.group(1)]
        add(
            "Booktabs Table Hygiene",
            "WARN" if vert_specs else "PASS",
            len(vert_specs),
            "0 vertical rules",
            "Remove vertical grid lines (|) in favor of booktabs \\toprule/\\midrule/\\bottomrule" if vert_specs else "No vertical tabular grid lines",
        )

    if ext == ".tex":
        known_labels = {label.strip() for label in LATEX_LABEL.findall(raw)}
        unresolved = sorted(latex_references(raw) - known_labels)
        if unresolved and re.search(r"\\externaldocument\b", raw):
            note = "Check against external documents or the compiled project: " + ", ".join(unresolved[:6])
        else:
            note = ", ".join(unresolved[:6])
        add("LaTeX Label References", "WARN" if unresolved else "PASS", len(unresolved), "0 unresolved in source", note)

    orphans, terse_caps = check_figures_tables_captions(raw, ext)
    add("Orphan Figures/Tables", "WARN" if orphans else "PASS", len(orphans), "0", ", ".join(orphans[:6]))
    add("Caption Completeness (>=6 words)", "WARN" if terse_caps else "PASS", len(terse_caps), "0 terse", ", ".join(terse_caps[:4]))

    ph_hits = [m.group(0) for pat in PLACEHOLDER_PATTERNS for m in re.finditer(pat, raw)]
    add("Unresolved Placeholders", "FAIL" if ph_hits else "PASS", len(ph_hits), "0", ", ".join(sorted(set(ph_hits))[:6]))

    hard_ai = [m.group(0) for pat in AI_CLICHES_HARD for m in re.finditer(pat, raw, re.I)]
    add("Hard AI Clichés", "FAIL" if hard_ai else "PASS", len(hard_ai), "0", ", ".join(sorted(set(hard_ai))[:8]))

    mild_ai = [m.group(0) for pat in AI_CLICHES_MILD for m in re.finditer(pat, raw, re.I)]
    n_words_doc = max(len(re.findall(r"[A-Za-z]+", raw)), 1)
    k_words_doc = max(n_words_doc / 1000.0, 0.25)
    mild_warn = len(mild_ai) >= 3 or (n_words_doc < 1500 and len(mild_ai) >= 1) or ((len(mild_ai) / k_words_doc) >= 0.8)
    mild_note = (
        ", ".join(sorted(set(mild_ai))[:8])
        if mild_warn
        else (f"{len(mild_ai)} isolated hit(s) in {n_words_doc}w (below density threshold)" if mild_ai else "")
    )
    add("Mild Stylistic Filler", "WARN" if mild_warn else "PASS", len(mild_ai), "0 (<0.8/1k w)", mild_note)

    ai_tells = check_ai_syntactic_tells(raw)
    add("AI Syntactic Tells", "WARN" if ai_tells else "PASS", len(ai_tells), "0 patterns", "; ".join(ai_tells))

    def_hedges = [m.group(0) for pat in DEFENSIVE_HEDGE_EN_PATTERNS for m in re.finditer(pat, raw, re.I)]
    add(
        "Defensive AI Hedging",
        "WARN" if def_hedges else "PASS",
        len(def_hedges),
        "0 CYA hedges",
        ", ".join(sorted(set(def_hedges))[:6]) if def_hedges else "Concrete physical boundaries stated without CYA hedging",
    )

    colloq_hits = [m.group(0) for pat in COLLOQUIAL_EN_PATTERNS for m in re.finditer(pat, raw, re.I)]
    add(
        "Academic Register (Anti-Colloquial)",
        "WARN" if colloq_hits else "PASS",
        len(colloq_hits),
        "0 casual phrases",
        ", ".join(sorted(set(colloq_hits))[:6]) if colloq_hits else "Formal academic register maintained",
    )

    code_hits = [m.group(0) for pat in CODE_LEAK_PATTERNS for m in re.finditer(pat, raw)]
    add("Code Enum / Slang Leak", "FAIL" if code_hits else "PASS", len(code_hits), "0", ", ".join(sorted(set(code_hits))[:8]))

    sat_hits = []
    for m in re.finditer(r".{0,25}\bsnow\s+saturation\b.{0,25}", raw, re.I):
        ctx = m.group(0)
        if not re.search(r"\b(water|liquid|wet|moisture)\b", ctx, re.I):
            sat_hits.append(ctx.strip())
    add("Snow Terminology Trap", "WARN" if sat_hits else "PASS", len(sat_hits), "0", "Use compaction ratio/relative density for dry snow instead of saturation")

    fig_openers = len(re.findall(r"(?:^|\n)\s*(?:Fig\.|Figure)\s*\d+\s+(?:shows|illustrates|presents|depicts)\b", raw, re.I))
    add("Conclusion-First Opening", "WARN" if fig_openers else "PASS", fig_openers, "0", "State the physical conclusion first; place (Fig. X) at sentence end")

    # Script-assembly, LaTeX cross-ref & raw-data filename hygiene
    assembly_hits = []
    txt_no_url = re.sub(r"https?://\S+|\\(?:url|href|bibliography|includegraphics)\{[^}]*\}", " ", raw)
    txt_clean = strip_tex_comments(txt_no_url) if ext == ".tex" else txt_no_url
    for m in re.finditer(r"\b[A-Za-z0-9_\-]+\.(?:csv|json|mat|py|npz)\b", txt_clean, re.I):
        assembly_hits.append(f"file:{m.group(0)}")
    for m in re.finditer(r"\bDiff\.", txt_clean):
        assembly_hits.append("abbrev:Diff.")
    if ext == ".tex":
        body_tex = txt_clean.split(r"\begin{document}", 1)[-1]
        body_tex = re.split(r"\\bibliography\{|\\begin\{thebibliography\}", body_tex, maxsplit=1)[0]
        if re.search(r"\\caption\s*\{[^}]*\b(?:Figure|Fig\.|Table)\s*(?:~?\\ref\{[^}]+\}|\d+)\s*[\.:]", body_tex, re.I):
            assembly_hits.append("duplicate Figure/Table prefix inside \\caption")
        if re.search(r"\\textbf\s*\{\s*\\textbf\{", body_tex):
            assembly_hits.append("nested \\textbf{\\textbf{...}}")
        body_no_cap = re.sub(r"\\caption\s*\{[^}]*\}", " ", body_tex)
        if re.search(r"\b(?:Fig\.|Figure|Table)\s+\d+(?:\([a-zA-Z0-9]+\))?", body_no_cap):
            assembly_hits.append("hardcoded Fig./Table number (use \\ref/\\cref)")
        if any(
            re.search(r"\bet\s+al\.", s) and not re.search(r"(?:\\cite|\\citep|\\citet|\[\d+\]|\(\d{4}\))", s)
            for s in re.split(r"(?<=[.!?])\s+|\n", body_no_cap)
        ):
            assembly_hits.append("et al. missing \\cite in sentence")
    add(
        "LaTeX Assembly & Data-File Hygiene",
        "WARN" if assembly_hits else "PASS",
        len(assembly_hits),
        "0 leaks",
        "; ".join(dict.fromkeys(assembly_hits))[:200] if assembly_hits else "No duplicate captions, hardcoded refs, or raw filenames",
    )

    # Second-order weak openers, metatext & repetitive phrasing
    weak2_hits = []
    prose_2 = re.split(r"(?:^|\n)#*\s*(?:References|REFERENCES)|\\bibliography\{|\\begin\{thebibliography\}", txt_clean, maxsplit=1)[0]
    prose_2 = re.sub(r"\\begin\{(?:table|tabular|figure|equation|align)\*?\}[\s\S]*?\\end\{(?:table|tabular|figure|equation|align)\*?\}", " ", prose_2)
    if re.search(r"(?:^|\n|[.!?]\s+)(?:Table|Tab\.)\s*(?:\d+|[IVX]+|~?\\ref\{[^}]+\})\s+(?:shows?|lists?|presents?|summarizes?|gives?)\b", prose_2):
        weak2_hits.append("Table X shows/lists opener")
    if re.search(r"(?:^|\n|[.!?]\s+)(?:The preceding (?:section|subsection|analysis)|Here,?\s+we\b|As mentioned above)", prose_2):
        weak2_hits.append("metatext opener (The preceding/Here we)")
    for sent in re.split(r"(?<=[.!?])\s+|\n", prose_2):
        if len(re.findall(r"\brespectively\b", sent, re.I)) >= 2:
            weak2_hits.append("double 'respectively' in one sentence")
            break
    for para in re.split(r"\n\s*\n", prose_2):
        run = 0
        for sent in re.split(r"(?<=[.!?])\s+", para.strip()):
            if re.match(r"^We\s+[a-z]{2,}\b", sent):
                run += 1
                if run >= 3:
                    weak2_hits.append("3+ consecutive 'We <verb>' sentences")
                    break
            else:
                run = 0
        if "3+ consecutive 'We <verb>' sentences" in weak2_hits:
            break
    add(
        "Second-Order Weak Openers",
        "WARN" if weak2_hits else "PASS",
        len(weak2_hits),
        "0 patterns",
        "; ".join(dict.fromkeys(weak2_hits)) if weak2_hits else "Direct physical subjects and clean sentence variation",
    )

    return {
        "file": str(path),
        "venue": venue,
        "pass": sum(1 for f in findings if f["status"] == "PASS"),
        "warn": sum(1 for f in findings if f["status"] == "WARN"),
        "fail": sum(1 for f in findings if f["status"] == "FAIL"),
        "findings": findings,
    }


def format_md(res: dict) -> str:
    lines = [
        f"## Manuscript Audit Report (`{res['venue']}`)",
        f"- File: `{res['file']}`",
        f"- Summary: **PASS {res['pass']}** | **WARN {res['warn']}** | **FAIL {res['fail']}**\n",
        "| Check | Status | Measured | Target | Notes |",
        "| :--- | :---: | :--- | :--- | :--- |",
    ]
    for f in res["findings"]:
        lines.append(f"| {f['item']} | **{f['status']}** | {f['value']} | {f['target']} | {str(f['note']).replace('|','/')} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Audit English robotics/mechanics manuscripts.")
    ap.add_argument("file", help="Path to .tex, .md, or .docx file")
    ap.add_argument("--venue", choices=["EN-Robotics", "EN-Mechanics"], default="EN-Robotics")
    ap.add_argument("--bib", help="Optional explicit path to .bib file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    p = Path(args.file)
    if not p.exists():
        print(f"File not found: {p}", file=sys.stderr)
        sys.exit(2)

    bib_p = Path(args.bib) if args.bib else None
    res = audit(p, args.venue, bib_p)
    print(json.dumps(res, indent=2) if args.json else format_md(res))
    sys.exit(1 if res["fail"] > 0 else 0)


if __name__ == "__main__":
    main()
