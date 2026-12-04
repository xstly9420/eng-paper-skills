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
from pathlib import Path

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
    r"\[DATA_PENDING\]",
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
        "meter": "m",
        "meters": "m",
        "millimeter": "mm",
        "centimeter": "cm",
        "kilometer": "km",
        "kilogram": "kg",
        "newton": "N",
        "pascal": "Pa",
        "kilopascal": "kPa",
        "megapascal": "MPa",
        "degree": "deg",
        "degrees": "deg",
        "radian": "rad",
    }

    def fmt_unit(raw_u: str) -> str:
        u = re.sub(r"\\per\b", "/", raw_u.strip())
        parts = [unit_map.get(tok.lstrip("\\").lower(), tok.lstrip("\\")) for tok in re.findall(r"\\[a-zA-Z]+|/|[A-Za-z%]+", u)]
        return "".join(parts)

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
        for ym in re.findall(r"\byear\s*=\s*[\{\"']?\s*(19[5-9]\d|20[0-2]\d)\s*[\}\"']?", btxt, re.I):
            yi = int(ym)
            if yi <= 2026:
                years.append(yi)
    rec = sum(1 for y in years if 2021 <= y <= 2026) / len(years) if years else 0.0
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
            years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-2]\d)\b", raw[raw.find("\\bibitem"):]) if int(y) <= 2026]
            rec = sum(1 for y in years if 2021 <= y <= 2026) / len(years) if years else 0.0
            return len(bibs), round(rec, 3), "inline-bibitem", bib_keys

    m = re.search(r"(?:^|\n)#*\s*(?:References|REFERENCES)\s*:?\s*\n(.*)", raw, re.S)
    if not m:
        return 0, 0.0, "none", set()
    rtxt = m.group(1)
    bnums = re.findall(r"(?:^|\n)\s*\[(\d{1,3})\]", rtxt)
    cnt = max(int(x) for x in bnums) if bnums else len([ln for ln in rtxt.splitlines() if len(ln.strip()) >= 20])
    years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-2]\d)\b", rtxt) if int(y) <= 2026]
    rec = sum(1 for y in years if 2021 <= y <= 2026) / len(years) if years else 0.0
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


def check_figures_tables_captions(raw: str, ext: str) -> tuple[list[str], list[str]]:
    orphans = []
    terse = []

    if ext == ".tex":
        ref_macros = r"(?:ref|cref|Cref|autoref|eqref|figref|tabref|Figref|Tabref|fref|tref)"
        for env in ["figure", "table"]:
            for m in re.finditer(rf"\\begin\{{{env}\*?\}}(.*?)\\end\{{{env}\*?\}}", raw, re.S):
                blk = m.group(1)
                top_blk = _strip_subfigures(blk) if env == "figure" else blk
                # Balanced-brace extraction for top-level \caption{...} inside block
                for cm in re.finditer(r"\\caption\*?(?:\[[^\]]*\])?\s*\{", top_blk):
                    cap_raw, _ = extract_balanced_braces(top_blk, cm.end() - 1)
                    cap_txt = strip_latex_noise(cap_raw)
                    if env == "figure" and len(cap_txt.split()) < 6:
                        terse.append(cap_txt[:50])
                lbls = re.findall(r"\\label\{([^}]+)\}", top_blk)
                if not lbls:
                    lbls = re.findall(r"\\label\{([^}]+)\}", blk)
                # Keep top-level figure/table label (ignore sec/eq labels)
                for lbl in lbls:
                    if lbl.startswith(("sec:", "eq:", "subsec:")):
                        continue
                    # Check standard \ref{lbl} or comma-separated \cref{a,b}
                    short = lbl.split(":", 1)[1] if ":" in lbl else lbl
                    pat_ref = rf"\\{ref_macros}\{{[^}}]*(?<![A-Za-z0-9_:\-])(?:{re.escape(lbl)}|{re.escape(short)})(?![A-Za-z0-9_:\-])"
                    if not re.search(pat_ref, raw):
                        orphans.append(f"{env}:{lbl}")
    else:
        declared_figs = set()
        for m in re.finditer(r"(?:^|\n)\s*(?:Fig\.|Figure)\s*(\d{1,2})\s*[:.]\s*([^\n]+)", raw, re.I):
            num = int(m.group(1))
            declared_figs.add(num)
            if len(m.group(2).strip().split()) < 6:
                terse.append(f"Fig.{num}: {m.group(2).strip()[:40]}")
        if declared_figs:
            body_without_caps = re.sub(r"(?:^|\n)\s*(?:Fig\.|Figure)\s*\d{1,2}\s*[:.][^\n]+", "", raw, flags=re.I)
            cited_figs = {int(x) for x in re.findall(r"\b(?:Fig\.|Figure)\s*(\d{1,2})\b", body_without_caps, re.I)}
            for fnum in sorted(declared_figs - cited_figs):
                orphans.append(f"unreferenced Fig.{fnum}")
            for fnum in sorted(cited_figs - declared_figs):
                orphans.append(f"missing caption for Fig.{fnum}")

    return orphans, terse


def check_abstract_body_numeric_consistency(abs_txt: str, raw: str, ext: str) -> list[str]:
    """Verify quantitative metrics (percentages, decimals, Hz/ms/deg values) in Abstract appear in Body."""
    if not abs_txt:
        return []
    # Build body outside Abstract
    if ext == ".tex":
        body = re.sub(r"\\begin\{abstract\}.*?\\end\{abstract\}", " ", raw, flags=re.S)
        body_clean = strip_latex_noise(body)
    else:
        m = re.search(r"(?:^|\n)#*\s*Abstract.*?(?=\n\s*(?:#+\s+|\*\*)?(?:1\.|I\.|Introduction|Keywords)|\n\s*#+\s+)", raw, re.S | re.I)
        body_clean = raw.replace(m.group(0), " ") if m else raw
    if len(body_clean.split()) < 40:
        return []

    body_norm = re.sub(r"\s+", "", body_clean.lower())
    # Extract concrete metric numbers: percentages (e.g., 34.2%), decimals (e.g., 0.14), or multi-digit/unit metrics (200 Hz, 15 deg)
    nums = set()
    for m in re.finditer(r"(\d+\.\d+%?|\d+%|(?:\d{2,}|\d+\.\d+)\s*(?:Hz|ms|kPa|MPa|deg|mm|cm|m/s|km/h))", abs_txt, re.I):
        tok = re.sub(r"\s+", "", m.group(1).lower())
        nums.add(tok)

    missing = []
    for tok in sorted(nums):
        num_core = re.sub(r"[a-z%/]+$", "", tok)
        if tok not in body_norm and num_core not in body_norm:
            missing.append(tok)
    return missing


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

        has_num = bool(re.search(r"\d+(\.\d+)?\s*(%|ms|Hz|mm|cm|m/s|deg|°|N|kPa|MPa|RMSE|x)", abs_txt))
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
        add("Recent 5-Year Share (2021-2026)", "PASS" if rec_ratio >= cfg["recency_min"] else "WARN", f"{round(rec_ratio*100,1)}%", f">={round(cfg['recency_min']*100)}%")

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

    orphans, terse_caps = check_figures_tables_captions(raw, ext)
    add("Orphan Figures/Tables", "WARN" if orphans else "PASS", len(orphans), "0", ", ".join(orphans[:6]))
    add("Caption Completeness (>=6 words)", "WARN" if terse_caps else "PASS", len(terse_caps), "0 terse", ", ".join(terse_caps[:4]))

    ph_hits = [m.group(0) for pat in PLACEHOLDER_PATTERNS for m in re.finditer(pat, raw)]
    add("Unresolved Placeholders", "FAIL" if ph_hits else "PASS", len(ph_hits), "0", ", ".join(sorted(set(ph_hits))[:6]))

    hard_ai = [m.group(0) for pat in AI_CLICHES_HARD for m in re.finditer(pat, raw, re.I)]
    add("Hard AI Clichés", "FAIL" if hard_ai else "PASS", len(hard_ai), "0", ", ".join(sorted(set(hard_ai))[:8]))

    mild_ai = [m.group(0) for pat in AI_CLICHES_MILD for m in re.finditer(pat, raw, re.I)]
    add("Mild Stylistic Filler", "WARN" if mild_ai else "PASS", len(mild_ai), "0", ", ".join(sorted(set(mild_ai))[:8]))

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
