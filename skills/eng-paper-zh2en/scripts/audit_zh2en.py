# -*- coding: utf-8 -*-
r"""
Zero-dependency Chinese-to-English academic translation auditor (eng-paper-zh2en).
Compares a Chinese source manuscript (.md/.tex/.docx) against its English translation
for numeric/unit preservation, scope-qualifier fidelity, structure parity, and Chinglish traps.
"""
import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

CHINGLISH_CALQUES = [
    r"\bin order to solve the problem of\b",
    r"\bwith the rapid development of\b",
    r"\bmore and more important\b",
    r"\beach other\b",
    r"\bachieve better performance\b",
    r"\bit can be seen from fig\.?\b",
    r"\bresearch on\b.+\bbased on\b",
    r"\bdelve into\b",
    r"\bgroundbreaking\b",
    r"\brevolutionary\b",
    r"\bthereby\s+[a-z]{3,}ing\b",
    r"\butilize[sd]?\b",
    r"\bfacilitate[sd]?\b",
    r"\bleverag(?:e|es|ing)\b",
    r"\beffectively\s+(?:mitigate|address|improve|enhance|reduce)[sd]?\b",
    r"\bconfirm(?:s|ed)?\s+the\s+(?:effectiveness|superiority)\b",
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

SCOPE_PAIRS = [
    ("仿真", r"\bsimulat(?:ion|ed|or)\b", "Chinese specifies simulation; verify EN does not imply hardware deployment"),
    ("平雪/水平", r"\b(?:flat|level|horizontal)\b", "Chinese bounds test to flat/level snow; retain flat/level qualifier in EN"),
    ("静站/静态", r"\b(?:static|stance|stationary)\b", "Chinese specifies static stance; do not overclaim dynamic traversal"),
    ("未标定/估算", r"\b(?:uncalibrated|estimat(?:e|ed|es))\b", "Chinese labels signal as uncalibrated/estimated; preserve qualifier in EN"),
    ("仅限/限于/受限于", r"\b(?:limited|bounded|restricted|constrained|only)\b", "Chinese sets explicit scope boundary; preserve qualifying words in EN"),
]


def _read_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path, "r") as z:
            root = ET.fromstring(z.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        return "\n".join(
            "".join(t.text for t in p.findall(".//w:t", ns) if t.text)
            for p in root.findall(".//w:p", ns)
        )
    return path.read_text(encoding="utf-8", errors="ignore")


def _normalize_metric_text(txt: str) -> str:
    s = txt.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    s = re.sub(r"\\(?:SI|qty)\s*\{([^{}]+)\}\s*\{([^{}]*)\}", r"\1 \2", s)
    s = re.sub(r"\\num\s*\{([^{}]+)\}|\\ang\s*\{([^{}]+)\}", lambda m: (m.group(1) or m.group(2)), s)
    s = re.sub(r"\\meter\s*\\per\s*\\second", "m/s", s)
    s = re.sub(r"\\hertz\b", "hz", s)
    s = re.sub(r"\\millisecond\b", "ms", s)
    s = re.sub(r"\\kilopascal\b", "kpa", s)
    s = re.sub(r"\\megapascal\b", "mpa", s)
    s = re.sub(r"\\percent\b", "%", s)
    s = s.replace(r"\%", "%")
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    s = s.replace("°", " deg ").replace("m·s⁻¹", " m/s ").replace("m·s-1", " m/s ")
    s = re.sub(r"\bm\s*s\^\{?-1\}?", "m/s", s)
    s = re.sub(r"\bdegrees?\b", "deg", s, flags=re.I)
    for zh_u, en_u in [("千帕", "kpa"), ("兆帕", "mpa"), ("毫米", "mm"), ("厘米", "cm"), ("赫兹", "hz"), ("毫秒", "ms"), ("度", "deg")]:
        s = re.sub(rf"(\d)\s*{zh_u}", rf"\1 {en_u}", s)
    return s


def _extract_metrics(txt: str) -> set[str]:
    norm = _normalize_metric_text(txt)
    metrics = set()
    for m in re.finditer(r"(\d+(?:\.\d+)?%|\d+\.\d+|(?:\d{2,}|\d+\.\d+)\s*(?:hz|khz|ms|kpa|mpa|mm|cm|m/s|km/h|deg|n·m|n))", norm, re.I):
        tok = re.sub(r"\s+", "", m.group(1).lower())
        metrics.add(tok)
    return metrics


def _extract_zh_abstract(zh: str) -> str:
    m = re.search(
        r"(?:^|\n)#*\s*摘\s*要\s*[：:]?\s*\n?(.*?)(?=\n\s*(?:#+\s+|\*\*)?(?:关键词|0\s*引言|1\s*引言|第\s*1\s*章|Abstract|English)|\n\s*#+\s+)",
        zh,
        re.S,
    )
    return m.group(1).strip() if m else ""


def _extract_en_abstract(en: str) -> str:
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", en, re.S)
    if m:
        return m.group(1).strip()
    m2 = re.search(
        r"(?:^|\n)#*\s*Abstract\s*[:.\-—]?\s*\n?(.*?)(?=\n\s*(?:#+\s+|\*\*)?(?:Keywords|Key\s*words|1\.|I\.|Introduction)|\n\s*#+\s+)",
        en,
        re.S | re.I,
    )
    return m2.group(1).strip() if m2 else ""


def audit_pair(zh_path: Path, en_path: Path) -> dict:
    zh = _read_text(zh_path)
    en = _read_text(en_path)
    findings = []

    def add(item: str, status: str, val, target, note: str = ""):
        findings.append({"item": item, "status": status, "value": val, "target": target, "note": note})

    # 1. Bidirectional Numeric & Unit Preservation
    zh_nums = _extract_metrics(zh)
    en_nums = _extract_metrics(en)
    en_norm = re.sub(r"\s+", "", _normalize_metric_text(en).lower())
    zh_norm = re.sub(r"\s+", "", _normalize_metric_text(zh).lower())
    missing_nums = []
    for tok in sorted(zh_nums):
        core = re.sub(r"(deg|hz|khz|ms|kpa|mpa|mm|cm|m/s|km/h|n·m|n|%)$", "", tok)
        if tok not in en_norm and core not in en_norm:
            missing_nums.append(tok)
    add(
        "Numeric & Unit Preservation",
        "FAIL" if missing_nums else "PASS",
        len(missing_nums),
        "0 missing from ZH",
        ", ".join(missing_nums[:8]) if missing_nums else f"All {len(zh_nums)} ZH metrics preserved",
    )

    hallucinated_nums = []
    for tok in sorted(en_nums):
        core = re.sub(r"(deg|hz|khz|ms|kpa|mpa|mm|cm|m/s|km/h|n·m|n|%)$", "", tok)
        if core.isdigit() and 1900 <= int(core) <= 2030:
            continue
        if tok not in zh_norm and core not in zh_norm:
            hallucinated_nums.append(tok)
    add(
        "Hallucinated Metrics Check (EN->ZH)",
        "WARN" if hallucinated_nums else "PASS",
        len(hallucinated_nums),
        "0 extra EN numbers",
        ", ".join(hallucinated_nums[:8]) if hallucinated_nums else "No ungrounded numbers introduced in EN",
    )

    # 2. Scope-qualifier fidelity (document + Abstract isolation)
    dropped_scopes = []
    for zh_term, en_pat, msg in SCOPE_PAIRS:
        zh_terms = zh_term.split("/")
        if any(t in zh for t in zh_terms) and not re.search(en_pat, en, re.I):
            dropped_scopes.append(f"{zh_term}: {msg}")
    add(
        "Scope Qualifier Fidelity",
        "FAIL" if dropped_scopes else "PASS",
        len(dropped_scopes),
        "0 dropped",
        " | ".join(dropped_scopes[:4]) if dropped_scopes else "Simulation/static/uncalibrated/scope bounds preserved",
    )

    zh_abs = _extract_zh_abstract(zh)
    en_abs = _extract_en_abstract(en)
    if len(zh_abs) >= 20 and len(en_abs.split()) >= 12:
        abs_dropped = []
        for zh_term, en_pat, _ in SCOPE_PAIRS:
            if any(t in zh_abs for t in zh_term.split("/")) and not re.search(en_pat, en_abs, re.I):
                abs_dropped.append(zh_term)
        add(
            "Abstract Scope Qualifier Fidelity",
            "FAIL" if abs_dropped else "PASS",
            len(abs_dropped),
            "0 dropped in Abstract",
            ", ".join(abs_dropped) if abs_dropped else "ZH and EN Abstracts carry matching boundary qualifiers",
        )

    # 3. Structural expansion check (ZH->EN sentence ratio)
    zh_chars = len(re.sub(r"[^\u4e00-\u9fff]", "", zh))
    en_words = len(re.findall(r"[A-Za-z0-9]+(?:\.[0-9]+)?", en))
    ratio = round(en_words / zh_chars, 2) if zh_chars > 20 else 0.0
    if zh_chars > 40:
        r_status = "PASS" if 0.35 <= ratio <= 1.05 else "WARN"
        add("ZH->EN Expansion Ratio", r_status, ratio, "0.45-0.85 ENw/ZHc", f"ZH={zh_chars}c -> EN={en_words}w")

    # 4. Run-on English sentence detection (>55 words without split)
    long_sents = []
    for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", en)):
        wc = len(s.split())
        if wc > 55 and not s.strip().startswith("|"):
            long_sents.append(f"{wc}w: {s[:45]}...")
    add(
        "Clause Splitting (>55w Run-ons)",
        "WARN" if long_sents else "PASS",
        len(long_sents),
        "0 run-ons >55 words",
        " ; ".join(long_sents[:3]),
    )

    # 5. Chinglish calque & dry-snow saturation trap
    calques = [m.group(0) for pat in CHINGLISH_CALQUES for m in re.finditer(pat, en, re.I)]
    sat_traps = []
    for m in re.finditer(r".{0,25}\bsaturation\b.{0,25}", en, re.I):
        if ("压实" in zh or "密实" in zh) and not re.search(r"\b(water|liquid|wet|torque|actuator)\b", m.group(0), re.I):
            sat_traps.append(m.group(0).strip())
    add(
        "Chinglish Calques & Traps",
        "WARN" if (calques or sat_traps) else "PASS",
        len(calques) + len(sat_traps),
        "0 calques",
        ", ".join(sorted(set(calques + sat_traps))[:6]),
    )

    def_hedges = [m.group(0) for pat in DEFENSIVE_HEDGE_EN_PATTERNS for m in re.finditer(pat, en, re.I)]
    add(
        "Defensive AI Hedging",
        "WARN" if def_hedges else "PASS",
        len(def_hedges),
        "0 CYA hedges",
        ", ".join(sorted(set(def_hedges))[:6]) if def_hedges else "No CYA disclaimers injected during translation",
    )

    # 6. Figure & citation count parity
    zh_figs = len(set(re.findall(r"图\s*(\d+(?:[\.\-]\d+)?)", zh)))
    en_figs = len(set(re.findall(r"\b(?:Fig\.|Figure)\s*(\d+(?:[\.\-]\d+)?)|\\label\{fig:([^}]+)\}", en, re.I)))
    if zh_figs > 0:
        add(
            "Figure Reference Parity",
            "WARN" if en_figs < zh_figs else "PASS",
            f"EN={en_figs}/ZH={zh_figs}",
            "EN>=ZH",
            "Check missing figure callouts" if en_figs < zh_figs else "Aligned",
        )

    return {
        "zh_file": str(zh_path),
        "en_file": str(en_path),
        "pass": sum(1 for f in findings if f["status"] == "PASS"),
        "warn": sum(1 for f in findings if f["status"] == "WARN"),
        "fail": sum(1 for f in findings if f["status"] == "FAIL"),
        "findings": findings,
    }


def format_md(res: dict) -> str:
    lines = [
        "## Bilingual ZH->EN Translation Audit",
        f"- Source ZH: `{res['zh_file']}`",
        f"- Target EN: `{res['en_file']}`",
        f"- Summary: **PASS {res['pass']}** | **WARN {res['warn']}** | **FAIL {res['fail']}**\n",
        "| Check | Status | Measured | Target | Notes |",
        "| :--- | :---: | :--- | :--- | :--- |",
    ]
    for f in res["findings"]:
        lines.append(f"| {f['item']} | **{f['status']}** | {f['value']} | {f['target']} | {str(f['note']).replace('|','/')} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Audit ZH-to-EN academic paper translations for numeric, scope, and stylistic parity.")
    ap.add_argument("zh_file", help="Path to Chinese source (.md/.docx/.tex)")
    ap.add_argument("en_file", help="Path to English translation (.md/.tex/.docx)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    zp, ep = Path(args.zh_file), Path(args.en_file)
    if not zp.exists() or not ep.exists():
        print("Input file not found.", file=sys.stderr)
        sys.exit(2)

    res = audit_pair(zp, ep)
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else format_md(res))
    sys.exit(1 if res["fail"] > 0 else 0)


if __name__ == "__main__":
    main()
