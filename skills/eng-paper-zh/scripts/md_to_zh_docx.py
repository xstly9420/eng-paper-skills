# -*- coding: utf-8 -*-
r"""
Zero-dependency Markdown -> Chinese Academic Word (.docx) exporter for eng-paper-zh.
Generates publication-ready OOXML (.docx) with:
  - Chinese journal typography (宋体 / 黑体 / Times New Roman, 1.35x line spacing)
  - Standard academic three-line tables (三线表: 1.5pt top/bottom, 0.75pt header rule, zero vertical lines)
  - Automatic superscript citation brackets ([1], [1-3], [2,5]) in body paragraphs
  - Centered figure/table captions and first-line 2-char body indents
"""
import argparse
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>"""

RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

DOC_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>"""

FOOTER_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p>
    <w:pPr><w:jc w:val="center"/></w:pPr>
    <w:fldSimple w:instr=" PAGE "><w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>
  </w:p>
</w:ftr>"""


def build_styles_xml(title_font: str, body_font: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="{escape(body_font)}" w:cs="Times New Roman"/>
        <w:sz w:val="21"/>
        <w:szCs w:val="21"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr>
      <w:spacing w:line="320" w:lineRule="auto" w:after="60"/>
    </w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:pPr><w:jc w:val="center"/><w:spacing w:before="120" w:after="160"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="{escape(title_font)}"/><w:b/><w:sz w:val="32"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:pPr><w:spacing w:before="180" w:after="80"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="{escape(title_font)}"/><w:b/><w:sz w:val="26"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:pPr><w:spacing w:before="120" w:after="60"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="{escape(title_font)}"/><w:b/><w:sz w:val="22"/></w:rPr>
  </w:style>
</w:styles>"""


def make_runs(text: str, bold: bool = False, superscript_cites: bool = False, font: str | None = None, size_hp: int | None = None) -> str:
    """Convert markdown inline **bold** and [1]/[1-3] citations into <w:r> XML runs."""
    def run_xml(seg: str, is_b: bool = False, is_sup: bool = False) -> str:
        if not seg:
            return ""
        rpr = []
        if font:
            rpr.append(f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="{escape(font)}"/>')
        if is_b or bold:
            rpr.append("<w:b/>")
        if is_sup:
            rpr.append('<w:vertAlign w:val="superscript"/>')
        if size_hp:
            rpr.append(f'<w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/>')
        rpr_s = f"<w:rPr>{''.join(rpr)}</w:rPr>" if rpr else ""
        return f'<w:r>{rpr_s}<w:t xml:space="preserve">{escape(seg)}</w:t></w:r>'

    out = []
    # Split by **bold** tokens first
    parts = re.split(r"(\*\*[^*]+\*\*)", text)
    for part in parts:
        if not part:
            continue
        is_b = part.startswith("**") and part.endswith("**") and len(part) > 4
        inner = part[2:-2] if is_b else part
        inner = inner.replace("`", "")
        if superscript_cites:
            # Split citation brackets like [1], [1-3], [2,5], ［1］
            subparts = re.split(r"([\[\［]\s*\d+(?:[\-–,，]\s*\d+)*\s*[\]\］])", inner)
            for sp in subparts:
                if not sp:
                    continue
                is_cite = bool(re.match(r"^[\[\［]\s*\d+(?:[\-–,，]\s*\d+)*\s*[\]\］]$", sp))
                out.append(run_xml(sp, is_b=is_b, is_sup=is_cite))
        else:
            out.append(run_xml(inner, is_b=is_b, is_sup=False))
    return "".join(out)


def make_paragraph(text: str, style: str | None = None, align: str | None = None, indent_chars: int = 0, left_twips: int = 0, hanging_twips: int = 0, bold: bool = False, superscript_cites: bool = False, font: str | None = None, size_hp: int | None = None, space_before: int = 0, space_after: int = 0) -> str:
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    if indent_chars > 0 or left_twips > 0 or hanging_twips > 0:
        attrs = []
        if left_twips > 0:
            attrs.append(f'w:left="{left_twips}"')
        if hanging_twips > 0:
            attrs.append(f'w:hanging="{hanging_twips}"')
        if indent_chars > 0:
            attrs.append(f'w:firstLineChars="{indent_chars * 100}"')
        ppr.append(f'<w:ind {" ".join(attrs)}/>')
    if space_before > 0 or space_after > 0:
        sp_attrs = []
        if space_before > 0:
            sp_attrs.append(f'w:before="{space_before}"')
        if space_after > 0:
            sp_attrs.append(f'w:after="{space_after}"')
        ppr.append(f'<w:spacing {" ".join(sp_attrs)}/>')
    ppr_s = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    return f"<w:p>{ppr_s}{make_runs(text, bold=bold, superscript_cites=superscript_cites, font=font, size_hp=size_hp)}</w:p>"


def build_three_line_table(table_lines: list[str], title_font: str) -> str:
    rows = []
    for ln in table_lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in cells if c):
            continue
        rows.append(cells)
    if not rows:
        return ""

    ncols = max(len(r) for r in rows)
    tbl_pr = (
        '<w:tblPr>'
        '<w:tblW w:w="9000" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
        '</w:tblPr>'
    )
    tr_xml = []
    for r_idx, row in enumerate(rows):
        padded = row + [""] * (ncols - len(row))
        is_hdr = r_idx == 0
        tcs = []
        for cell in padded:
            tc_bdr = (
                '<w:tcBorders><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'
                if is_hdr else ""
            )
            p = make_paragraph(cell, align="center", bold=is_hdr, font=(title_font if is_hdr else None), size_hp=19)
            tcs.append(f"<w:tc><w:tcPr>{tc_bdr}</w:tcPr>{p}</w:tc>")
        tr_xml.append(f"<w:tr>{''.join(tcs)}</w:tr>")
    return f"<w:tbl>{tbl_pr}{''.join(tr_xml)}</w:tbl>"


def convert_md_to_docx(md_path: Path, out_path: Path, title_font: str = "黑体", body_font: str = "宋体") -> None:
    lines = md_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    blocks = []
    in_refs = False
    in_abstract_en = False
    i = 0
    n = len(lines)

    while i < n:
        ln = lines[i].rstrip()
        s = ln.strip()
        if not s or s == "---":
            i += 1
            continue

        # Markdown pipe table
        if s.startswith("|") and "|" in s[1:]:
            tlines = []
            while i < n and lines[i].strip().startswith("|"):
                tlines.append(lines[i])
                i += 1
            tbl_xml = build_three_line_table(tlines, title_font)
            if tbl_xml:
                blocks.append(tbl_xml)
            continue

        # Headings
        m_h = re.match(r"^(#{1,3})\s+(.+)$", s)
        if m_h:
            lvl = len(m_h.group(1))
            htxt = m_h.group(2).strip()
            if re.search(r"参\s*考\s*文\s*献", htxt):
                in_refs = True
            if re.search(r"English|Abstract", htxt, re.I):
                in_abstract_en = True
            elif lvl <= 2 and not re.search(r"Abstract|English", htxt, re.I):
                in_abstract_en = False
            style = f"Heading{lvl}"
            blocks.append(make_paragraph(htxt, style=style, bold=True))
            i += 1
            continue

        # Display equation block (single-line $$...$$ or multi-line $$ ... $$)
        if s.startswith("$$"):
            if s.endswith("$$") and len(s) > 4:
                eq_body = s[2:-2].strip()
                i += 1
            else:
                eq_lines = []
                first_part = s[2:].strip()
                if first_part:
                    eq_lines.append(first_part)
                i += 1
                while i < n:
                    cur = lines[i].strip()
                    if cur.endswith("$$"):
                        tail = cur[:-2].strip()
                        if tail:
                            eq_lines.append(tail)
                        i += 1
                        break
                    eq_lines.append(cur)
                    i += 1
                eq_body = " ".join(x for x in eq_lines if x)
            blocks.append(make_paragraph(eq_body, align="center", font="Times New Roman", space_before=80, space_after=80))
            continue

        # Centered caption lines: "图 1 ..." or "表 1 ..." (not body prose like "图 1 展示了...")
        if re.match(r"^(?:图|表)\s*\d+(?:[\.\-]\d+)?\s+[^\n]+$", s) and not re.match(r"^(?:图|表)\s*\d+\s*(?:展示|显示|给出|表明)", s):
            blocks.append(make_paragraph(s, align="center", bold=True, font=title_font, size_hp=19))
            i += 1
            continue

        # References lines (no first-line indent, no superscript)
        if in_refs or re.match(r"^[\[\［]\s*\d{1,3}\s*[\]\］]", s):
            blocks.append(make_paragraph(s, indent_chars=0, superscript_cites=False, size_hp=19))
            i += 1
            continue

        # Unordered or ordered lists
        m_ul = re.match(r"^[-*•]\s+(.+)$", s)
        m_ol = re.match(r"^(\d{1,2}[\.\)])\s+(.+)$", s)
        if m_ul or m_ol:
            list_txt = f"• {m_ul.group(1).strip()}" if m_ul else f"{m_ol.group(1)} {m_ol.group(2).strip()}"
            blocks.append(make_paragraph(list_txt, left_twips=420, hanging_twips=220, superscript_cites=(not in_refs)))
            i += 1
            continue

        # Keywords or metadata line
        if re.match(r"^(?:\*\*)?(?:关键词|Key\s*words|Title|Abstract)(?:\*\*)?\s*[：:]", s, re.I):
            blocks.append(make_paragraph(s, indent_chars=0, superscript_cites=False))
            i += 1
            continue

        # Body paragraph (2-char indent + superscript citations, except English abstract)
        indent = 0 if in_abstract_en else 2
        blocks.append(make_paragraph(s, indent_chars=indent, superscript_cites=(not in_refs)))
        i += 1

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<w:body>{"".join(blocks)}'
        '<w:sectPr>'
        '<w:footerReference w:type="default" r:id="rId2"/>'
        '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>'
        '</w:sectPr>'
        '</w:body></w:document>'
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        z.writestr("_rels/.rels", RELS_XML)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS_XML)
        z.writestr("word/styles.xml", build_styles_xml(title_font, body_font))
        z.writestr("word/footer1.xml", FOOTER_XML)
        z.writestr("word/document.xml", doc_xml)


def main():
    ap = argparse.ArgumentParser(description="Convert Chinese academic Markdown to Word (.docx) with three-line tables and superscript citations.")
    ap.add_argument("input_md", help="Input Markdown (.md) path")
    ap.add_argument("output_docx", help="Output Word (.docx) path")
    ap.add_argument("--title-font", default="黑体")
    ap.add_argument("--body-font", default="宋体")
    args = ap.parse_args()

    in_p = Path(args.input_md)
    if not in_p.exists():
        raise SystemExit(f"Input file not found: {in_p}")
    out_p = Path(args.output_docx)
    convert_md_to_docx(in_p, out_p, title_font=args.title_font, body_font=args.body_font)
    print(f"Exported: {out_p}")


if __name__ == "__main__":
    main()
