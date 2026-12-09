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
from datetime import date
from decimal import Decimal
from pathlib import Path
import unicodedata

CURRENT_YEAR = date.today().year
RECENT_START = CURRENT_YEAR - 4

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

AI_FILLER_ZH_STRICT = re.compile(
    r"(?:赋能|抓手|深度融合|全方位|多维度|奠定了坚实基础|提供了强有力|举足轻重)"
)
AI_FILLER_ZH_DENSE = re.compile(
    r"(?:值得注意的是|需要指出的是|不难发现|由此可见|综上所述|总而言之|至关重要)"
)

DEFENSIVE_HEDGE_ZH_PATTERNS = [
    r"需要说明的是",
    r"应当指出的是",
    r"不可否认的是",
    r"必须承认",
    r"尽管[^。！？\n]{1,28}(?:取得|获得)[^。！？\n]{1,18}(?:成效|进展|结果)，但仍存在[^。！？\n]{1,22}(?:不足|局限)",
    r"有待进一步(?:深入)?(?:研究|探索|完善)",
    r"受(?:各种)?(?:不可控因素|随机干扰|外部环境噪声|复杂环境因素)影响",
    r"在某种程度上",
    r"可能在一定程度上",
    r"视具体情况而定",
    r"难以完全避免",
]


def check_zh_ai_syntactic_tells(raw: str) -> list[str]:
    """按文档字数密度检测中文稿件中的 AI 骨架套路，避免误伤长篇学位论文常规过渡。"""
    tells = []
    cjk_len = len(re.findall(r"[\u4e00-\u9fff]", raw))
    strict_hits = sorted(set(AI_FILLER_ZH_STRICT.findall(raw)))
    dense_hits = AI_FILLER_ZH_DENSE.findall(raw)
    dense_excess = (len(dense_hits) >= 3) or (cjk_len < 2000 and len(dense_hits) >= 2)
    flagged = list(strict_hits)
    if dense_excess:
        flagged.extend(sorted(set(dense_hits)))
    if flagged:
        tells.append("虚词套话: " + "、".join(dict.fromkeys(flagged))[:60])
    if re.search(r"充分(?:验证|证明|表明)了[^。！？\n]{1,18}(?:有效性|优越性)", raw):
        tells.append("段末空洞总结('充分验证了…有效性/优越性')")
    body_no_abs = re.sub(
        r"(?:^|\n)#*\s*摘\s*要.*?(?=\n\s*(?:#+\s+|\*\*)?(?:关键词|0\s*引言|1\s*引言|第\s*1\s*章|Abstract)|\n\s*#+\s+)",
        "\n",
        raw,
        flags=re.S,
    )
    seq_chains = len(re.findall(r"首先[^。！？\n]{4,140}其次", body_no_abs))
    if seq_chains >= 2:
        tells.append(f"正文多处复读'首先…其次'({seq_chains}处)")
    couplets = len(re.findall(r"不仅[^。！？\n]{1,35}而且|一方面[^。！？\n]{1,35}另一方面", raw))
    if couplets >= 2:
        tells.append(f"机械对偶('不仅…而且/一方面…另一方面' {couplets}处)")
    body_zh = re.split(r"(?:^|\n)#*\s*参\s*考\s*文\s*献", raw, maxsplit=1)[0]
    de_chains = [s for s in re.split(r"[。！？\n]", body_zh) if len(re.sub(r"\s+", "", s)) >= 12 and s.count("的") >= 4]
    if len(de_chains) >= 2:
        tells.append(f"长定语'的'字连环({len(de_chains)}句)")
    return tells


COLLOQUIAL_ZH_PATTERNS = [
    r"挺(?:好|稳|快|准)",
    r"很不错",
    r"效果(?:挺|很|非常)好",
    r"特别(?:好|明显)",
    r"搞(?:了|出|一个|得)",
    r"弄(?:了|出|一个|得)",
    r"跑(?:起来|下来)",
    r"压下去",
    r"说白了",
    r"基本上",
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


REFERENCE_HEADING = re.compile(r"(?m)^[ \t]*#*[ \t]*参[ \t]*考[ \t]*文[ \t]*献[ \t]*[：:]?[ \t]*$")
REFERENCE_ENTRY = re.compile(r"(?m)^[ \t]*\[[ \t]*(\d{1,3})[ \t]*\]")


def extract_references(raw: str) -> tuple[int, float]:
    parts = REFERENCE_HEADING.split(raw, maxsplit=1)
    if len(parts) == 1:
        return 0, 0.0
    rtxt = unicodedata.normalize("NFKC", parts[1])
    numbers = REFERENCE_ENTRY.findall(rtxt)
    count = len(numbers) if numbers else len([line for line in rtxt.splitlines() if len(line.strip()) >= 15])
    years = [int(y) for y in re.findall(r"\b(19[5-9]\d|20\d{2})\b", rtxt) if int(y) <= CURRENT_YEAR]
    recent = sum(1 for y in years if RECENT_START <= y <= CURRENT_YEAR) / len(years) if years else 0.0
    return count, round(recent, 3)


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
        body_lines = [ln for ln in scan_txt.splitlines() if ln not in caption_lines]
        body_no_caps = "\n".join(body_lines)
        cited = set(re.findall(rf"{prefix}\s*(\d+(?:[\.\-]\d+)?)", body_no_caps))
        for fn in sorted(declared - cited):
            orphans.append(f"{label}{fn}未在正文引用")
        for fn in sorted(cited - declared):
            orphans.append(f"正文引用{label}{fn}但缺{label}题")
    return orphans, terse


def check_zh_citation_loop(raw: str) -> list[int] | None:
    """Return cited numbers missing from the list, or None for unnumbered references."""
    parts = REFERENCE_HEADING.split(raw, maxsplit=1)
    ref_numbers = set()
    if len(parts) == 2:
        ref_numbers = set(map(int, REFERENCE_ENTRY.findall(unicodedata.normalize("NFKC", parts[1]))))
    body = unicodedata.normalize("NFKC", parts[0]).replace("−", "-")
    cited = set()
    for group in re.findall(r"\[([\d,、\s\-–]+)\]", body):
        for part in re.split(r"[,、]", group):
            item = re.fullmatch(r"\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?\s*", part)
            if item:
                first = int(item[1])
                last = int(item[2]) if item[2] else first
                cited.update(range(first, last + 1))
    if not ref_numbers and not cited:
        return None
    return sorted(cited - ref_numbers)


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


def check_abstract_body_numeric_consistency(abs_txt: str, raw: str) -> list[str]:
    if not abs_txt:
        return []
    m = re.search(
        r"(?:^|\n)#*\s*摘\s*要.*?(?=\n\s*(?:#+\s+|\*\*)?(?:关键词|0\s*引言|1\s*引言|第\s*1\s*章|Abstract|English)|\n\s*#+\s+)",
        raw,
        re.S,
    )
    body = raw.replace(m.group(0), " ") if m else raw
    body = REFERENCE_HEADING.split(body, maxsplit=1)[0]
    body = re.sub(
        r"(?ims)^[ \t]*#*[ \t]*(?:English Title[^\n]*|Abstract\b[^\n]*)\n.*?"
        r"(?=\n[ \t]*#+[ \t]|\n[ \t]*(?:第[ \t]*[1一][ \t]*章|\d+[ \t]*引言)|\Z)",
        " ",
        body,
    )
    body_tokens = metric_tokens(body)
    missing = metric_tokens(abs_txt) - body_tokens
    return [f"{number:f}{unit}" for number, unit in sorted(missing)]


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


def check_zh_title_and_headings(raw: str, title: str) -> list[str]:
    issues: list[str] = []
    t = title.strip()
    if t:
        if re.match(r"^关于.*研究[。！]?$", t):
            issues.append("题名弱起手('关于……研究')")
        if re.search(r"(?:一种)?(?:新型|综合|高效|有效).*(?:方法|模型|系统|研究)", t):
            issues.append("题名含虚词/套话(新型/综合/高效)")
        if t.rstrip().endswith(("。", "！")):
            issues.append("题名末尾含句号/感叹号")

    headings: list[tuple[int, str]] = []
    seen_ln: set[int] = set()
    for idx, ln in enumerate(raw.splitlines()):
        m_md = re.match(r"^\s*(#{2,4})\s+(.+?)\s*$", ln)
        if m_md:
            level = len(m_md.group(1))  # ## -> 2, ### -> 3, #### -> 4
            h_txt = re.sub(r"\s+#+\s*$", "", m_md.group(2)).strip()
            if h_txt:
                headings.append((level, h_txt))
                seen_ln.add(idx)
            continue
        m_sub = re.match(r"^\s*(\d+\.\d+(?:\.\d+)?)\s+([^\n]{1,45})$", ln)
        if m_sub and idx not in seen_ln:
            cand = m_sub.group(2).strip()
            if re.search(r"[\u4e00-\u9fff]", cand) and not cand.startswith("|"):
                level = 3 if m_sub.group(1).count(".") == 1 else 4
                headings.append((level, f"{m_sub.group(1)} {cand}"))

    bare_zh_re = re.compile(r"^(?:方法|模型|建模|实验|试验|仿真|结果|分析|讨论|总结|概述|实现)$")
    for level, h_txt in headings:
        if re.search(r"[。！？；：、]$", h_txt.rstrip()):
            issues.append(f"标题末尾含标点({h_txt[:24]})")
        clean_h = re.sub(
            r"^(?:第\s*[0-9一二三四五六七八九十]+\s*章\s*|[0-9]+(?:\.[0-9]+)*[\s、.]*)",
            "",
            re.sub(r"[。！？；：、]$", "", h_txt.strip()),
        ).strip()
        if len(re.sub(r"\s+", "", clean_h)) > 22:
            issues.append(f"标题过长(>22字:{clean_h[:18]})")
        if level >= 3 and bare_zh_re.match(clean_h):
            issues.append(f"空泛光杆小节名({h_txt[:24]})")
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

    th_issues = check_zh_title_and_headings(raw, title)
    add("题名与各级标题规范", "WARN" if th_issues else "PASS", len(th_issues), "0", "；".join(th_issues[:5]))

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

        has_num = bool(re.search(r"\d+(\.\d+)?\s*(%|ms|Hz|kHz|mm|cm|μm|m/s|km/h|fps|°|℃|°C|N·m|Nm|N|kN|kPa|MPa|kg|rad/s|RMSE|倍|量级)", abs_txt, re.I))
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
        add(f"近5年文献占比({RECENT_START}-{CURRENT_YEAR})", "PASS" if rec_ratio >= cfg["recency_min"] else "WARN", f"{round(rec_ratio*100,1)}%", f">={round(cfg['recency_min']*100)}%")
    missing_cites = check_zh_citation_loop(raw)
    if missing_cites is not None:
        add(
            "文献序号引用闭环",
            "WARN" if missing_cites else "PASS",
            len(missing_cites),
            "0 处缺号",
            "缺失编号: " + ",".join(f"[{x}]" for x in missing_cites[:6]) if missing_cites else "正文引用编号均在参考文献表中",
        )
    has_en_abs = bool(re.search(r"\bAbstract\b.*?\bKey\s*words\b", raw, re.S | re.I))
    add("英文双语摘要完整性", "PASS" if has_en_abs else "WARN", has_en_abs, "True", "按目标期刊或学校要求核对英文摘要与关键词")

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

    ai_tells = check_zh_ai_syntactic_tells(raw)
    add("中文AI句式与空洞套话", "WARN" if ai_tells else "PASS", len(ai_tells), "0 类骨架病", "；".join(ai_tells))

    def_hedges_zh = [m.group(0) for pat in DEFENSIVE_HEDGE_ZH_PATTERNS for m in re.finditer(pat, raw)]
    add(
        "AI防御性叠甲语句",
        "WARN" if def_hedges_zh else "PASS",
        len(def_hedges_zh),
        "0 处空洞叠甲",
        "、".join(sorted(set(def_hedges_zh))[:6]) if def_hedges_zh else "保持直接客观的物理边界表述，无防御性叠甲",
    )

    colloq_zh = [m.group(0) for pat in COLLOQUIAL_ZH_PATTERNS for m in re.finditer(pat, raw)]
    add(
        "学术语域(防口水化)",
        "WARN" if colloq_zh else "PASS",
        len(colloq_zh),
        "0 处口语化",
        "、".join(sorted(set(colloq_zh))[:6]) if colloq_zh else "保持工科书面学术语域",
    )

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

    # 13. 二阶弱起句、表号主语与数据文件名/Diff.残留
    weak2_zh = []
    txt_no_url = re.sub(r"https?://\S+", " ", raw)
    if re.search(r"(?:^|[。！？，；\n]\s*)表\s*\d+(?:[\.\-]\d+)?\s*(?:展示|显示|给出|汇总|列出|的差值均为)", txt_no_url):
        weak2_zh.append("表号弱起句('表X显示/的差值均为')")
    if re.search(r"(?:^|[。！？\n]\s*)(?:上一节|上一小节|这里我们|如上所述)", txt_no_url):
        weak2_zh.append("元话语弱起句('上一节/这里我们/如上所述')")
    for m in re.finditer(r"\b[A-Za-z0-9_\-]+\.(?:csv|json|mat|py|npz)\b", txt_no_url, re.I):
        weak2_zh.append(f"数据文件名:{m.group(0)}")
    if re.search(r"\bDiff\.", txt_no_url):
        weak2_zh.append("非正式缩写:Diff.")
    add(
        "二阶弱起句与文件名残留",
        "WARN" if weak2_zh else "PASS",
        len(weak2_zh),
        "0 处",
        "；".join(dict.fromkeys(weak2_zh))[:120] if weak2_zh else "物理对象作主语，无表号弱起句或源码文件残留",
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
