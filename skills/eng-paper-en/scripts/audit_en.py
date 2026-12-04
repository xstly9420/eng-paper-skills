# -*- coding: utf-8 -*-
"""
Zero-dependency English manuscript auditor for eng-paper-en.
Supports .tex, .md, and .docx across EN-Robotics and EN-Mechanics tracks.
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

AI_CLICHES = [
    r"\bdelve into\b",
    r"\bshed light on\b",
    r"\bpave the way\b",
    r"\bgroundbreaking\b",
    r"\brevolutionary\b",
    r"\bgame[- ]changing\b",
    r"\bplethora of\b",
    r"\bmyriad of\b",
    r"\bmultifaceted\b",
    r"\bit is worth noting\b",
    r"\bseamlessly\b",
    r"\bholistic\b",
    r"\bsynergy\b",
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


def load_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    return path.read_text(encoding="utf-8", errors="ignore")


def strip_latex_noise(txt: str) -> str:
    txt = re.sub(r"(?<!\\)(?<!\d)%.*", "", txt)
    txt = txt.replace(r"\%", "%")
    txt = re.sub(r"\\(?:cite|citep|citet|ref|eqref|label)\{[^}]*\}", " [REF] ", txt)
    txt = re.sub(r"\\(?:textbf|textit|emph|mathrm|text)\{([^}]*)\}", r"\1", txt)
    return txt


def extract_title(raw: str, ext: str) -> str:
    if ext == ".tex":
        m = re.search(r"\\title\*?(?:\[[^\]]*\])?\{(.*?)\}", raw, re.S)
        if m:
            t = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", m.group(1))
            return re.sub(r"\s+", " ", t).strip()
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
            return re.sub(r"\s+", " ", strip_latex_noise(m.group(1))).strip()
    m = re.search(
        r"(?:^|\n)#*\s*Abstract\s*[:.\-—]?\s*\n?(.*?)(?=\n\s*(?:#+ |\*\*)?(?:Keywords|Index Terms|1\.|I\.|Introduction))",
        raw,
        re.S | re.I,
    )
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def extract_keywords(raw: str) -> list:
    m = re.search(
        r"(?:Keywords|Index Terms|\\begin\{IEEEkeywords\}|\\begin\{keyword\})\s*[:.\-—}\n]?\s*(.*?)(?=\n\s*(?:#+ |1\.|I\.|Introduction|\\end\{))",
        raw,
        re.S | re.I,
    )
    if not m:
        return []
    kw_raw = re.sub(r"\\sep", ";", m.group(1))
    kw_raw = re.sub(r"\s+", " ", kw_raw).strip()
    return [k.strip(" .;·") for k in re.split(r"[;,·]", kw_raw) if len(k.strip(" .;·")) >= 2]


def extract_references(raw: str, ext: str) -> tuple[int, float]:
    if ext == ".tex":
        bibs = re.findall(r"\\bibitem\b", raw)
        if bibs:
            years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-2]\d)\b", raw[raw.find("\\bibitem"):]) if int(y) <= 2026]
            rec = sum(1 for y in years if 2021 <= y <= 2026) / len(years) if years else 0.0
            return len(bibs), round(rec, 3)

    m = re.search(r"(?:^|\n)#*\s*(?:References|REFERENCES)\s*:?\s*\n(.*)", raw, re.S)
    if not m:
        return 0, 0.0
    rtxt = m.group(1)
    bnums = re.findall(r"(?:^|\n)\s*\[(\d{1,3})\]", rtxt)
    cnt = max(int(x) for x in bnums) if bnums else len([ln for ln in rtxt.splitlines() if len(ln.strip()) >= 20])
    years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-2]\d)\b", rtxt) if int(y) <= 2026]
    rec = sum(1 for y in years if 2021 <= y <= 2026) / len(years) if years else 0.0
    return cnt, round(rec, 3)


def audit(path: Path, venue: str) -> dict:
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

    kws = extract_keywords(raw)
    klo, khi = cfg["kw_range"]
    add("Keywords Count", "PASS" if klo <= len(kws) <= khi else "WARN", len(kws), f"{klo}-{khi}", ", ".join(kws[:6]))

    ref_cnt, rec_ratio = extract_references(raw, ext)
    rlo, rhi = cfg["ref_range"]
    if ref_cnt == 0:
        add("References Count", "WARN", 0, f"{rlo}-{rhi}", "No inline bibliography found (verify external .bib separately)")
    else:
        add("References Count", "PASS" if rlo <= ref_cnt <= rhi else "WARN", ref_cnt, f"{rlo}-{rhi}")
        add("Recent 5-Year Share (2021-2026)", "PASS" if rec_ratio >= cfg["recency_min"] else "WARN", f"{round(rec_ratio*100,1)}%", f">={round(cfg['recency_min']*100)}%")

    ai_hits = [m.group(0) for pat in AI_CLICHES for m in re.finditer(pat, raw, re.I)]
    add("AI Clichés", "FAIL" if ai_hits else "PASS", len(ai_hits), "0", ", ".join(sorted(set(ai_hits))[:8]))

    code_hits = [m.group(0) for pat in CODE_LEAK_PATTERNS for m in re.finditer(pat, raw)]
    add("Code Enum / Slang Leak", "FAIL" if code_hits else "PASS", len(code_hits), "0", ", ".join(sorted(set(code_hits))[:8]))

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
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    p = Path(args.file)
    if not p.exists():
        print(f"File not found: {p}", file=sys.stderr)
        sys.exit(2)

    res = audit(p, args.venue)
    print(json.dumps(res, indent=2) if args.json else format_md(res))
    sys.exit(1 if res["fail"] > 0 else 0)


if __name__ == "__main__":
    main()
