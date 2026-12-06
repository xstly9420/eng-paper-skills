# -*- coding: utf-8 -*-
r"""
Zero-dependency multi-publisher format and double-blind pre-flight checker (eng-paper-formats).
Supports: ieee-ral, ieee-tro, elsevier, copernicus, springer, mdpi, zh-tier1, zh-thesis.
"""
import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

BLIND_LEAK_PATTERNS = [
    ("GitHub / personal URL", r"https?://github\.com/[A-Za-z0-9_.\-]+"),
    ("Email address", r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+"),
    ("Grant / fund number", r"(?:国家自然科学基金|重点研发计划|Grant\s*No\.?|supported by[^.。\n]{0,40}\d{5,})"),
    ("Author / affiliation / ack block", r"(?:\\author\b|\\affiliation\b|\\IEEEmembership\b|First Author|作者简介|致\s*谢)"),
]


def _load_text(path: Path, depth: int = 0, visited: set | None = None) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        with zipfile.ZipFile(path, "r") as z:
            root = ET.fromstring(z.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        return "\n".join("".join(t.text for t in p.findall(".//w:t", ns) if t.text) for p in root.findall(".//w:p", ns))
    txt = path.read_text(encoding="utf-8", errors="ignore")
    if ext == ".tex" and depth <= 4:
        if visited is None:
            visited = set()
        rp = path.resolve()
        if rp in visited:
            return ""
        visited.add(rp)
        txt = re.sub(r"(?<!\\)(?<!\d)%.*", "", txt)

        def repl(m):
            t = m.group(1).strip()
            t_tex = t if t.endswith(".tex") else f"{t}.tex"
            cand = path.parent / t_tex
            return ("\n" + _load_text(cand, depth + 1, visited) + "\n") if cand.exists() else m.group(0)

        txt = re.sub(r"\\(?:input|include)\{([^}]+)\}", repl, txt)
    return txt


def _count_pdf_pages(pdf_path: Path) -> int:
    """Zero-dependency PDF page counter using catalog /Pages /Count or /Type /Page fallback."""
    data = pdf_path.read_bytes()
    counts = [int(x) for x in re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data, re.S)]
    if not counts:
        counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)[^>]*?/Type\s*/Pages\b", data, re.S)]
    if counts:
        return max(counts)
    return len(re.findall(rb"/Type\s*/Page(?!s)\b", data))


def check_format(
    path: Path,
    venue: str,
    blind: bool = False,
    log_path: Path | None = None,
    pdf_path: Path | None = None,
) -> dict:
    raw = _load_text(path)
    ext = path.suffix.lower()
    findings = []

    def add(item: str, status: str, val, target, note: str = ""):
        findings.append({"item": item, "status": status, "value": val, "target": target, "note": note})

    # Extract abstract plain word count when available
    abs_m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", raw, re.S)
    if not abs_m:
        abs_m = re.search(r"(?:^|\n)#*\s*Abstract\s*\n(.*?)(?=\n#+\s+|\n\s*(?:Keywords|Key\s*words|Introduction))", raw, re.S | re.I)
    abs_words = len(re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})?", " ", abs_m.group(1)).split()) if abs_m else 0

    # Universal LaTeX table rule check
    if ext == ".tex":
        vert_specs = [m.group(1) for m in re.finditer(r"\\begin\{tabular\*?\}(?:\{[^}]*\})?\{([^}]+)\}", raw) if "|" in m.group(1)]
        add("Table Rules (No Vertical Lines)", "WARN" if vert_specs else "PASS", len(vert_specs), "0 vertical rules", "Use booktabs without vertical grid lines")

        has_subfig_old = bool(re.search(r"\\usepackage(?:\[[^\]]*\])?\{[^}]*\bsubfigure\b", raw))
        has_subcap = bool(re.search(r"\\usepackage(?:\[[^\]]*\])?\{[^}]*\bsubcaption\b", raw))
        add("Subfigure Package Clash", "FAIL" if (has_subfig_old and has_subcap) else "PASS", has_subfig_old and has_subcap, "False", "Never load subfigure and subcaption together")

        cap_fmt_hits = []
        if re.search(r"\\caption\s*\{[^}]*\b(?:Figure|Fig\.|Table)\s*(?:~?\\ref\{[^}]+\}|\d+)\s*[\.:]", raw, re.I):
            cap_fmt_hits.append("duplicate Figure/Table prefix in \\caption")
        if re.search(r"\\textbf\s*\{\s*\\textbf\{", raw):
            cap_fmt_hits.append("nested \\textbf{\\textbf{...}}")
        add(
            "LaTeX Caption & Formatting Hygiene",
            "WARN" if cap_fmt_hits else "PASS",
            len(cap_fmt_hits),
            "0 leaks",
            "; ".join(cap_fmt_hits) if cap_fmt_hits else "Clean captions and non-nested bold styling",
        )

    # Publisher-specific checks
    if venue in ("ieee-ral", "ieee-tro"):
        is_tex = ext == ".tex"
        if is_tex:
            cls_m = re.search(r"\\documentclass(?:\[[^\]]*\])?\{([^}]+)\}", raw)
            cls_name = cls_m.group(1).strip() if cls_m else "none"
            valid = cls_name in ("ieeeconf", "IEEEtran")
            add("IEEE Document Class", "PASS" if valid else "FAIL", cls_name, "ieeeconf or IEEEtran", "Check official RAS ieeeconf vs IEEEtran")
            if venue == "ieee-tro":
                has_kw = r"\begin{IEEEkeywords}" in raw
                add("IEEEkeywords Block", "PASS" if has_kw else "WARN", has_kw, "True", "T-RO requires IEEEkeywords")
            has_bibstyle = bool(re.search(r"\\bibliographystyle\{[^}]*IEEEtran[^}]*\}", raw))
            add("IEEEtran BibStyle", "PASS" if has_bibstyle else "WARN", has_bibstyle, "True", "Use \\bibliographystyle{IEEEtran}")

    elif venue == "elsevier":
        if ext == ".tex":
            has_cls = bool(re.search(r"\\documentclass(?:\[[^\]]*\])?\{elsarticle\}", raw))
            add("Elsevier Document Class", "PASS" if has_cls else "FAIL", has_cls, "elsarticle")
            hl_m = re.search(r"\\begin\{highlights\}(.*?)\\end\{highlights\}", raw, re.S)
            if not hl_m:
                add("Elsevier Highlights", "FAIL", 0, "3-5 items <=85 chars", "Missing highlights environment")
            else:
                items = [re.sub(r"\s+", " ", it.strip()) for it in re.split(r"\\item\b", hl_m.group(1)) if it.strip()]
                too_long = [len(it) for it in items if len(it) > 85]
                ok = 3 <= len(items) <= 5 and not too_long
                add("Elsevier Highlights", "PASS" if ok else "WARN", f"{len(items)} items (over85={len(too_long)})", "3-5 items, <=85 chars each")
            has_credit = bool(re.search(r"CRediT", raw, re.I))
            has_comp = bool(re.search(r"competing interest", raw, re.I))
            add("Elsevier Declarations", "PASS" if (has_credit and has_comp) else "WARN", f"CRediT={has_credit}, Competing={has_comp}", "Both required")

    elif venue == "copernicus":
        if ext == ".tex":
            has_cls = bool(re.search(r"\\documentclass(?:\[[^\]]*\])?\{copernicus\}", raw))
            add("Copernicus Document Class", "PASS" if has_cls else "FAIL", has_cls, "copernicus")
            has_da = bool(re.search(r"(?:code|data).{0,20}availab", raw, re.I))
            add("Code/Data Availability", "PASS" if has_da else "WARN", has_da, "True", "Mandatory in Copernicus publications")

    elif venue == "springer":
        if ext == ".tex":
            has_cls = bool(re.search(r"\\documentclass(?:\[[^\]]*\])?\{sn-jnl\}", raw))
            add("Springer Document Class", "PASS" if has_cls else "FAIL", has_cls, "sn-jnl")
            has_decl = bool(re.search(r"Declarations|Competing interests|Conflict of interest", raw, re.I))
            add("Springer Declarations", "PASS" if has_decl else "WARN", has_decl, "True")

    elif venue == "mdpi":
        if ext == ".tex":
            has_cls = bool(re.search(r"\\documentclass(?:\[[^\]]*\])?\{[^}]*mdpi[^}]*\}", raw))
            add("MDPI Document Class", "PASS" if has_cls else "FAIL", has_cls, "mdpi")
        if abs_words > 0:
            add("MDPI Abstract Hard Cap", "FAIL" if abs_words > 200 else "PASS", abs_words, "<=200 words", "MDPI rejects >200-word abstracts")
        has_decl = bool(re.search(r"(?:authorcontributions|Author Contributions)", raw, re.I))
        add("MDPI Author Contributions", "PASS" if has_decl else "WARN", has_decl, "True")

    elif venue in ("zh-tier1", "zh-thesis"):
        has_en_abs = bool(re.search(r"\bAbstract\b.*?\bKey\s*words\b", raw, re.S | re.I))
        add("双语英文摘要", "PASS" if has_en_abs else "WARN", has_en_abs, "True", "一级学报与学位论文须配英文 Abstract + Key words")
        has_gb_codes = bool(re.search(r"\[[JCMDSP](?:/OL)?\]", raw))
        add("GB/T 7714 文献类型码", "PASS" if has_gb_codes else "WARN", has_gb_codes, "[J]/[C]/[M]/[D]", "核对文献条目类型标志是否齐全")
        if venue == "zh-thesis":
            chaps = len(re.findall(r"(?:^|\n)#*\s*第\s*[1-6一二三四五六]\s*章", raw))
            add("学位论文分章结构", "PASS" if chaps >= 5 else "WARN", chaps, ">=5 章", "工学硕博学位论文应按第1章至第6章组织")

    # Optional Double-Blind Anonymization Check
    if blind:
        leaks = []
        for label, pat in BLIND_LEAK_PATTERNS:
            m = re.search(pat, raw, re.I)
            if m:
                leaks.append(f"{label}: {m.group(0)[:35]}")
        add("Double-Blind Anonymization", "FAIL" if leaks else "PASS", len(leaks), "0 leaks", " ; ".join(leaks[:4]))

    # Optional compiled LaTeX .log audit (auto-detect beside .tex if present)
    eff_log = log_path or (path.with_suffix(".log") if ext == ".tex" and path.with_suffix(".log").exists() else None)
    if eff_log and eff_log.exists():
        ltxt = eff_log.read_text(encoding="utf-8", errors="ignore")
        undef = re.findall(r"LaTeX Warning:\s*(?:Reference|Citation)\s*[`']([^'`]+)'[^\n]*undefined", ltxt)
        has_undef_summary = bool(re.search(r"There were undefined (?:references|citations)", ltxt))
        if undef or has_undef_summary:
            add("LaTeX Log Undefined Refs/Cites", "FAIL", max(len(undef), 1), "0 undefined", ", ".join(sorted(set(undef))[:6]))
        else:
            add("LaTeX Log Undefined Refs/Cites", "PASS", 0, "0 undefined", f"Scanned {eff_log.name}")

        overfull = [float(x) for x in re.findall(r"Overfull \\hbox \((\d+(?:\.\d+)?)pt too wide\)", ltxt)]
        sig_ov = [w for w in overfull if w >= 5.0]
        add(
            "LaTeX Log Overfull Hbox",
            "WARN" if sig_ov else "PASS",
            len(sig_ov),
            "0 (>=5pt)",
            f"Max overfull={max(sig_ov):.1f}pt" if sig_ov else "No significant line/table overflow",
        )

    # Optional compiled .pdf page-budget check (auto-detect beside .tex if present)
    eff_pdf = pdf_path or (path.with_suffix(".pdf") if ext == ".tex" and path.with_suffix(".pdf").exists() else None)
    if eff_pdf and eff_pdf.exists():
        pages = _count_pdf_pages(eff_pdf)
        if venue == "ieee-ral":
            p_status = "FAIL" if pages > 8 else ("WARN" if pages > 6 else "PASS")
            p_target = "6p base (max 8p)"
        elif venue == "ieee-tro":
            p_status = "WARN" if pages > 18 else "PASS"
            p_target = "<=18p regular"
        else:
            p_status = "PASS"
            p_target = "Recorded"
        add("Compiled PDF Page Budget", p_status, f"{pages}p", p_target, eff_pdf.name)

    return {
        "file": str(path),
        "venue": venue,
        "blind": blind,
        "pass": sum(1 for f in findings if f["status"] == "PASS"),
        "warn": sum(1 for f in findings if f["status"] == "WARN"),
        "fail": sum(1 for f in findings if f["status"] == "FAIL"),
        "findings": findings,
    }


def format_md(res: dict) -> str:
    lines = [
        f"## Publisher Format Pre-Flight (`{res['venue']}`, blind={res['blind']})",
        f"- File: `{res['file']}`",
        f"- Summary: **PASS {res['pass']}** | **WARN {res['warn']}** | **FAIL {res['fail']}**\n",
        "| Check | Status | Measured | Target | Notes |",
        "| :--- | :---: | :--- | :--- | :--- |",
    ]
    for f in res["findings"]:
        lines.append(f"| {f['item']} | **{f['status']}** | {f['value']} | {f['target']} | {str(f['note']).replace('|','/')} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Multi-publisher format and blind-review pre-flight checker.")
    ap.add_argument("file", help="Path to .tex, .md, or .docx manuscript")
    ap.add_argument("--venue", required=True, choices=["ieee-ral", "ieee-tro", "elsevier", "copernicus", "springer", "mdpi", "zh-tier1", "zh-thesis"])
    ap.add_argument("--blind", action="store_true", help="Enable double-blind anonymization leak checks")
    ap.add_argument("--log", help="Optional explicit path to compiled LaTeX .log")
    ap.add_argument("--pdf", help="Optional explicit path to compiled .pdf for page-limit check")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    p = Path(args.file)
    if not p.exists():
        print(f"File not found: {p}", file=sys.stderr)
        sys.exit(2)

    lp = Path(args.log) if args.log else None
    pp = Path(args.pdf) if args.pdf else None
    res = check_format(p, venue=args.venue, blind=args.blind, log_path=lp, pdf_path=pp)
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else format_md(res))
    sys.exit(1 if res["fail"] > 0 else 0)


if __name__ == "__main__":
    main()
