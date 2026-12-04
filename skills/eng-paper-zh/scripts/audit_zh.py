# -*- coding: utf-8 -*-
"""
零依赖中文论文自动化质检脚本 v4（eng-paper-zh）。
支持双赛道（--venue ZH-Core | ZH-Thesis）与 .md/.docx/.tex 草稿：
检查字数体例、孤立图表、过短图题、引言引文密度、英文双语摘要、
摘要-正文量化数值一致性、数学符号混用、占位符残留、摘要-结论雷同、AI 套话及专业术语红线。
"""
import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

VENUE_BASELINES = {
    "ZH-Core": {
        "title_range": (16, 28),
        "abs_range": (250, 420),
        "abs_sents": (3, 7),
        "kw_range": (4, 6),
        "ref_range": (12, 28),
        "recency_min": 0.35,
        "intro_cite_min": 4,
    },
    "ZH-Thesis": {
        "title_range": (14, 32),
        "abs_range": (600, 1450),
        "abs_sents": (9, 22),
        "kw_range": (4, 6),
        "ref_range": (40, 260),
        "recency_min": 0.30,
        "intro_cite_min": 12,
    },
}

AI_CLICHES_ZH = [
    r"随着科技的飞速发展",
    r"取得了长足进步",
    r"众所周知",
    r"需要注意的是",
    r"存在一定风险",
    r"总体表现较好",
    r"性能较为理想",
    r"在一定程度上有所改善",
    r"全新未见盲测",
    r"具有广阔应用前景",
    r"不是.{1,25}而是",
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
    r"\[待补[^\]]*\]",
    r"\[VERIFY\]",
    r"\[X+%?\]",
    r"\[TODO[^\]]*\]",
    r"\bTODO\b",
    r"\bTBD\b",
    r"XX%",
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


def load_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_title(raw: str) -> str:
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            return re.sub(r"^#+\s*", "", s).strip()
        if not s.startswith("\\") and len(s) >= 6:
            return s
    return ""


def extract_abstract(raw: str) -> str:
    m = re.search(
        r"(?:^|\n)#*\s*摘\s*要\s*[：:]?\s*\n?(.*?)(?=\n\s*(?:#+\s+|\*\*)?(?:关键词|中图分类号|0\s*引言|1\s*引言|第\s*1\s*章|Abstract|English)|\n\s*#+\s+)",
        raw,
        re.S,
    )
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def extract_introduction(raw: str) -> str:
    m = re.search(
        r"(?:^|\n)#*\s*(?:(?:0|1)\s+(?:引言|前言)|第\s*1\s*章\s*绪论)\s*\n(.*?)(?=\n(?:#+\s+|(?:\d+|第\s*2\s*章)\s+[\u4e00-\u9fffA-Za-z])|$)",
        raw,
        re.S,
    )
    return m.group(1) if m else ""


def extract_conclusion(raw: str) -> str:
    m = re.search(
        r"(?:^|\n)#*\s*(?:(?:\d+\s+)?结\s*论|第\s*[567]\s*章\s*(?:总结与展望|结论))\s*[：:]?\s*\n(.*?)(?=\n#*\s*(?:参考文献|致谢)|$)",
        raw,
        re.S,
    )
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def extract_keywords(raw: str) -> list:
    m = re.search(r"(?:^|\n)\s*(?:\*\*)?关键词(?:\*\*)?\s*[：:]\s*([^\n]+)", raw)
    if not m:
        return []
    kw_raw = re.sub(r"\*+", "", m.group(1))
    kw_raw = kw_raw.strip()
    return [k.strip(" .;，；·") for k in re.split(r"[;；,，、]|\s{2,}", kw_raw) if len(k.strip(" .;，；·")) >= 1]


def extract_references(raw: str) -> tuple[int, float]:
    m = re.search(r"(?:^|\n)#*\s*参\s*考\s*文\s*献\s*[：:]?\s*\n(.*)", raw, re.S)
    if not m:
        return 0, 0.0
    rtxt = m.group(1)
    bnums = re.findall(r"(?:^|\n)\s*[\[\［]\s*(\d{1,3})\s*[\]\］]", rtxt)
    cnt = max(int(x) for x in bnums) if bnums else len([ln for ln in rtxt.splitlines() if len(ln.strip()) >= 15])
    years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-2]\d)\b", rtxt) if int(y) <= 2026]
    rec = sum(1 for y in years if 2021 <= y <= 2026) / len(years) if years else 0.0
    return cnt, round(rec, 3)


def check_zh_figures_tables(raw: str) -> tuple[list[str], list[str]]:
    orphans = []
    terse = []
    fw_trans = str.maketrans("０１２３４５６７８９", "0123456789")
    norm_raw = raw.translate(fw_trans)

    # Filter out TOC / List-of-Figures dotted lines and front-matter figure indexes
    body_lines_clean = []
    skip_toc = False
    for ln in norm_raw.splitlines():
        s = ln.strip()
        if re.match(r"^(?:#*\s*)?(?:图目录|表目录|插图清单|表格清单)\s*$", s):
            skip_toc = True
            continue
        if skip_toc and re.match(r"^(?:#*\s*)?(?:第\s*[1一]\s*章|\d+\s+引言|主要符号)", s):
            skip_toc = False
        if skip_toc or re.search(r"(?:\.{4,}|…{2,})\s*\d+\s*$", s):
            continue
        body_lines_clean.append(ln)
    scan_txt = "\n".join(body_lines_clean)

    prose_skip = re.compile(
        r"^(?:所示|可见|可知|分别|如图|如表|结果(?:显示|表明|可见|为)|中(?:的|所)|为|是|与|和|及|的|展示|显示|给出|描述|表明|说明|反映|表现|及图|和图)"
    )

    for prefix, label in [("图", "图"), ("表", "表")]:
        declared = set()
        caption_lines = set()
        for m in re.finditer(rf"(?:^|\n)(\s*{prefix}\s*(\d+(?:[\.\-]\d+)?)\s+([^\n]+))", scan_txt):
            full_ln = m.group(1)
            fid = m.group(2)
            cap_raw = m.group(3).strip()
            cap = re.sub(r"\s+", "", cap_raw)
            if prose_skip.match(cap) or re.match(r"^[(\[（]?[a-fA-F][)\]）]", cap_raw):
                continue
            declared.add(fid)
            caption_lines.add(full_ln)
            if prefix == "图" and len(cap) < 8:
                terse.append(f"图{fid}: {cap_raw[:30]}")
        if declared:
            body_lines = [ln for ln in scan_txt.splitlines() if ln not in caption_lines]
            body_no_caps = "\n".join(body_lines)
            cited = set(re.findall(rf"{prefix}\s*(\d+(?:[\.\-]\d+)?)", body_no_caps))
            for fn in sorted(declared - cited):
                orphans.append(f"{label}{fn}未在正文引用")
            for fn in sorted(cited - declared):
                orphans.append(f"正文引用{label}{fn}但缺{label}题")
    return orphans, terse


def check_zh_citation_loop(raw: str, ref_cnt: int) -> list[int]:
    """Detect citation indices [N] in prose exceeding the detected reference list length."""
    if ref_cnt <= 0:
        return []
    body = re.split(r"(?:^|\n)#*\s*参\s*考\s*文\s*献", raw, maxsplit=1)[0]
    norm_body = body.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    cited = set()
    for grp in re.findall(r"[\[\［]\s*([\d,\s\-–]+)\s*[\]\］]", norm_body):
        for part in re.split(r"[,，\s]+", grp):
            m_rng = re.match(r"^(\d+)[\-–](\d+)$", part.strip())
            if m_rng:
                a, b = int(m_rng.group(1)), int(m_rng.group(2))
                if 1 <= a <= b <= a + 30:
                    cited.update(range(a, b + 1))
            elif part.strip().isdigit():
                k = int(part.strip())
                if 1 <= k <= 500:
                    cited.add(k)
    return sorted(k for k in cited if k > ref_cnt)


def check_abstract_body_numeric_consistency(abs_txt: str, raw: str) -> list[str]:
    if not abs_txt:
        return []
    m = re.search(
        r"(?:^|\n)#*\s*摘\s*要.*?(?=\n\s*(?:#+\s+|\*\*)?(?:关键词|0\s*引言|1\s*引言|第\s*1\s*章|Abstract|English)|\n\s*#+\s+)",
        raw,
        re.S,
    )
    body_clean = raw.replace(m.group(0), " ") if m else raw
    # Strip references section from body_clean check? Actually keep results/tables/conclusion
    if len(re.sub(r"\s+", "", body_clean)) < 120:
        return []

    body_norm = re.sub(r"\s+", "", body_clean.lower())
    nums = set()
    for nm in re.finditer(r"(\d+\.\d+%?|\d+%|(?:\d{2,}|\d+\.\d+)\s*(?:Hz|ms|kPa|MPa|deg|mm|cm|m/s|km/h|°))", abs_txt, re.I):
        nums.add(re.sub(r"\s+", "", nm.group(1).lower()))

    missing = []
    for tok in sorted(nums):
        num_core = re.sub(r"[a-z%°/]+$", "", tok)
        if tok not in body_norm and num_core not in body_norm:
            missing.append(tok)
    return missing


def check_symbol_hygiene(raw: str) -> list[str]:
    issues = []
    greek_pairs = [
        ("α", r"\\alpha\b"), ("β", r"\\beta\b"), ("γ", r"\\gamma\b"),
        ("θ", r"\\theta\b"), ("λ", r"\\lambda\b"), ("μ", r"\\mu\b"),
        ("ρ", r"\\rho\b"), ("σ", r"\\sigma\b"), ("τ", r"\\tau\b"),
        ("φ", r"\\phi\b"), ("ω", r"\\omega\b"),
    ]
    for uni, tex_pat in greek_pairs:
        if uni in raw and re.search(tex_pat, raw):
            issues.append(f"混用 {uni} 与 {tex_pat[:-2]}")
    return issues


def cjk_bigram_jaccard(a: str, b: str) -> float:
    ca = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", a)
    cb = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", b)
    if len(ca) < 10 or len(cb) < 10:
        return 0.0
    ba = {ca[i:i+2] for i in range(len(ca) - 1)}
    bb = {cb[i:i+2] for i in range(len(cb) - 1)}
    return round(len(ba & bb) / len(ba | bb), 3)


def audit(path: Path, venue: str = "ZH-Core") -> dict:
    cfg = VENUE_BASELINES[venue]
    raw = load_text(path)
    findings = []

    def add(item: str, status: str, val, target, note: str = ""):
        findings.append({"item": item, "status": status, "value": val, "target": target, "note": note})

    # 1. 题目
    title = extract_title(raw)
    t_len = len(re.sub(r"\s+", "", title))
    lo, hi = cfg["title_range"]
    add("题目字数", "PASS" if lo <= t_len <= hi else "WARN", t_len, f"{lo}-{hi} 字", title[:60])
    if ":" in title or "：" in title:
        add("题目冒号规范", "WARN", "含冒号", "无冒号", "中文期刊与学位论文极少使用冒号副标题")

    # 2. 摘要
    abs_txt = extract_abstract(raw)
    if not abs_txt:
        add("摘要完整性", "FAIL", 0, "必填", "未检测到“摘要”段落")
    else:
        a_len = len(re.sub(r"\s+", "", abs_txt))
        alo, ahi = cfg["abs_range"]
        add("摘要字数", "PASS" if alo <= a_len <= ahi else "WARN", a_len, f"{alo}-{ahi} 字")

        sents = len([s for s in re.split(r"[。！？]", abs_txt) if len(s.strip()) > 3])
        slo, shi = cfg["abs_sents"]
        add("摘要句数", "PASS" if slo <= sents <= shi else "WARN", sents, f"{slo}-{shi} 句")

        has_num = bool(re.search(r"\d+(\.\d+)?\s*(%|ms|Hz|mm|cm|m/s|°|N|kPa|MPa|RMSE|倍|量级)", abs_txt))
        add("摘要量化指标", "PASS" if has_num else "WARN", has_num, "True", "建议写入至少 1 个具体量化数值")

        has_leak = bool(re.search(r"(\[\d+\]|［\d+］|图\s*\d+|表\s*\d+|Fig\.?\s*\d+)", abs_txt))
        add("摘要禁止文献/图表号", "FAIL" if has_leak else "PASS", has_leak, "False", "摘要禁止出现 [1] 或图/表编号")

    # 3. 摘要与正文数值一致性 & 结论雷同度
    missing_nums = check_abstract_body_numeric_consistency(abs_txt, raw)
    add("摘要-正文数值一致性", "WARN" if missing_nums else "PASS", len(missing_nums), "0 处不一致", "、".join(missing_nums[:6]))

    conc_txt = extract_conclusion(raw)
    if abs_txt and conc_txt:
        ov = cjk_bigram_jaccard(abs_txt, conc_txt)
        add("摘要-结论雷同度", "WARN" if ov > 0.55 else "PASS", ov, "<=0.55", "结论应提炼已验证机理与核心指标，避免复写摘要")

    # 4. 引言引文密度
    intro_txt = extract_introduction(raw)
    if intro_txt and len(re.sub(r"\s+", "", intro_txt)) > 150:
        unique_cites = set()
        for grp in re.findall(r"[\[\［]\s*([\d,\s\-–]+)\s*[\]\］]", intro_txt):
            for part in re.split(r"[,，\s]+", grp):
                m_rng = re.match(r"^(\d+)[\-–](\d+)$", part.strip())
                if m_rng:
                    a, b = int(m_rng.group(1)), int(m_rng.group(2))
                    if a <= b <= a + 30:
                        unique_cites.update(range(a, b + 1))
                elif part.strip().isdigit():
                    unique_cites.add(int(part.strip()))
        intro_cites = len(unique_cites)
        cmin = cfg["intro_cite_min"]
        add("引言引文密度", "PASS" if intro_cites >= cmin else "WARN", intro_cites, f">={cmin} 篇独立引用", "引言/绪论应承载充分文献综述")

    # 5. 关键词
    kws = extract_keywords(raw)
    klo, khi = cfg["kw_range"]
    k_status = "PASS" if klo <= len(kws) <= khi else ("FAIL" if not kws else "WARN")
    add("关键词数量", k_status, len(kws), f"{klo}-{khi} 个", "；".join(kws[:6]))

    # 6. 参考文献 & 双语英文摘要
    ref_cnt, rec_ratio = extract_references(raw)
    rlo, rhi = cfg["ref_range"]
    if ref_cnt == 0:
        add("参考文献数量", "FAIL", 0, f"{rlo}-{rhi} 篇", "未检测到参考文献列表（GB/T 7714）")
    else:
        add("参考文献数量", "PASS" if rlo <= ref_cnt <= rhi else "WARN", ref_cnt, f"{rlo}-{rhi} 篇")
        add("近5年文献占比(2021-2026)", "PASS" if rec_ratio >= cfg["recency_min"] else "WARN", f"{round(rec_ratio*100,1)}%", f">={round(cfg['recency_min']*100)}%")
        oob_cites = check_zh_citation_loop(raw, ref_cnt)
        add(
            "文献序号引用闭环",
            "WARN" if oob_cites else "PASS",
            len(oob_cites),
            "0 越界",
            "越界编号: " + ",".join(f"[{x}]" for x in oob_cites[:6]) if oob_cites else "正文引用编号均落在参考文献表内",
        )
        has_en_abs = bool(re.search(r"\bAbstract\b.*?\bKey\s*words\b", raw, re.S | re.I))
        add("英文双语摘要完整性", "PASS" if has_en_abs else "WARN", has_en_abs, "True", "中文核心与学位论文须配英文 Abstract 与 Key words")

    # 7. 孤立图表、图题与数学符号规范
    orphans, terse_caps = check_zh_figures_tables(raw)
    add("孤立图表交叉引用", "WARN" if orphans else "PASS", len(orphans), "0", "；".join(orphans[:6]))
    add("图题信息量(>=8字)", "WARN" if terse_caps else "PASS", len(terse_caps), "0 个过短图题", "；".join(terse_caps[:4]))

    sym_issues = check_symbol_hygiene(raw)
    add("数学符号规范一致性", "WARN" if sym_issues else "PASS", len(sym_issues), "0", "；".join(sym_issues[:6]))

    # 8. 占位符残留
    ph_hits = [m.group(0) for pat in PLACEHOLDER_PATTERNS for m in re.finditer(pat, raw)]
    add("未清理占位符", "FAIL" if ph_hits else "PASS", len(ph_hits), "0", "、".join(sorted(set(ph_hits))[:6]))

    # 9. AI 套话与禁用句式
    ai_hits = [m.group(0) for pat in AI_CLICHES_ZH for m in re.finditer(pat, raw)]
    add("AI套话与禁用句式", "FAIL" if ai_hits else "PASS", len(ai_hits), "0", "、".join(sorted(set(ai_hits))[:8]))

    # 10. 代码枚举词残留
    code_hits = [m.group(0) for pat in CODE_LEAK_PATTERNS for m in re.finditer(pat, raw)]
    add("代码枚举词残留", "FAIL" if code_hits else "PASS", len(code_hits), "0", "、".join(sorted(set(code_hits))[:8]))

    # 11. 雪力学易混术语检查
    sat_hits = []
    for m in re.finditer(r".{0,15}雪.{0,12}饱和度.{0,15}", raw):
        ctx = m.group(0)
        if not re.search(r"(含水|液态|融水|水饱和)", ctx):
            sat_hits.append(ctx.strip())
    add("物理术语误用(饱和度)", "WARN" if sat_hits else "PASS", len(sat_hits), "0", "干雪压实程度请用“相对密度/体积压实率/孔隙率”，勿用“饱和度”")

    # 12. “图X展示了”反模式
    fig_openers = len(re.findall(r"(?:^|\n)\s*图\s*\d+(?:[\.\-]\d+)?\s*(?:展示|显示|给出|描述)了", raw))
    add("结果段首句结论先行", "WARN" if fig_openers else "PASS", fig_openers, "0", "首句应先给物理结论，将（图 X）放句尾")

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
        f"## 中文稿件质检报告 (`{res['venue']}`)",
        f"- 文件：`{res['file']}`",
        f"- 汇总：**PASS {res['pass']}** | **WARN {res['warn']}** | **FAIL {res['fail']}**\n",
        "| 检查项 | 状态 | 实测值 | 建议区间 | 说明 |",
        "| :--- | :---: | :--- | :--- | :--- |",
    ]
    for f in res["findings"]:
        lines.append(f"| {f['item']} | **{f['status']}** | {f['value']} | {f['target']} | {str(f['note']).replace('|','/')} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="中文期刊与学位论文自动化质检脚本")
    ap.add_argument("file", help="待检稿件路径（.md / .docx / .tex）")
    ap.add_argument("--venue", choices=["ZH-Core", "ZH-Thesis"], default="ZH-Core")
    ap.add_argument("--json", action="store_true", help="输出 JSON 格式")
    args = ap.parse_args()

    p = Path(args.file)
    if not p.exists():
        print(f"未找到文件: {p}", file=sys.stderr)
        sys.exit(2)

    res = audit(p, venue=args.venue)
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else format_md(res))
    sys.exit(1 if res["fail"] > 0 else 0)


if __name__ == "__main__":
    main()
