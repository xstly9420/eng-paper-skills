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
import struct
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


_LATEX_SYMBOLS = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ",
    r"\epsilon": "ε", r"\varepsilon": "ε", r"\zeta": "ζ", r"\eta": "η",
    r"\theta": "θ", r"\vartheta": "ϑ", r"\kappa": "κ", r"\lambda": "λ",
    r"\mu": "μ", r"\nu": "ν", r"\xi": "ξ", r"\pi": "π",
    r"\rho": "ρ", r"\sigma": "σ", r"\tau": "τ", r"\phi": "φ",
    r"\varphi": "φ", r"\chi": "χ", r"\psi": "ψ", r"\omega": "ω",
    r"\Gamma": "Γ", r"\Delta": "Δ", r"\Theta": "Θ", r"\Lambda": "Λ",
    r"\Sigma": "Σ", r"\Phi": "Φ", r"\Psi": "Ψ", r"\Omega": "Ω",
    r"\times": "×", r"\cdot": "·", r"\pm": "±", r"\mp": "∓",
    r"\leq": "≤", r"\geq": "≥", r"\le": "≤", r"\ge": "≥",
    r"\neq": "≠", r"\approx": "≈", r"\equiv": "≡", r"\sim": "∼",
    r"\rightarrow": "→", r"\to": "→", r"\leftarrow": "←", r"\Rightarrow": "⇒",
    r"\infty": "∞", r"\partial": "∂", r"\nabla": "∇", r"\in": "∈",
    r"\sum": "∑", r"\int": "∫", r"\sqrt": "√", r"\top": "⊤", r"\circ": "°",
    r"\quad": "    ", r"\qquad": "        ",
}


def _normalize_latex_math(expr: str) -> str:
    """Convert common inline/display LaTeX math macros into clean Unicode equivalents."""
    s = expr.strip()
    s = s.replace(r"\{", "{").replace(r"\}", "}").replace(r"\,", " ").replace(r"\;", " ").replace(r"\:", " ")
    for cmd, comb in [(r"\ddot", "\u0308"), (r"\dot", "\u0307"), (r"\hat", "\u0302"), (r"\bar", "\u0304"), (r"\tilde", "\u0303")]:
        s = re.sub(rf"{re.escape(cmd)}\{{([^{{}}]+)\}}", lambda m, c=comb: f"{m.group(1)}{c}", s)
    for _ in range(2):
        s = re.sub(r"\\(?:text|mathrm|mathbf|boldsymbol|mathit|mathbb|mathcal)\{([^{}]*)\}", r"\1", s)
    for k in sorted(_LATEX_SYMBOLS, key=len, reverse=True):
        s = re.sub(rf"{re.escape(k)}(?![A-Za-z])", _LATEX_SYMBOLS[k], s)
    s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    return re.sub(r" {2,}(?!  )", " ", s)


def make_runs(text: str, bold: bool = False, superscript_cites: bool = False, font: str | None = None, size_hp: int | None = None) -> str:
    """Convert **bold**, inline $math$ (with ^sup / _sub), and [1]/[1-3] citations into <w:r> XML runs."""
    def run_xml(seg: str, is_b: bool = False, vert: str | None = None, italic: bool = False, fnt: str | None = None) -> str:
        if not seg:
            return ""
        rpr = []
        eff_font = fnt or font
        if eff_font:
            rpr.append(f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="{escape(eff_font)}"/>')
        if is_b or bold:
            rpr.append("<w:b/>")
        if italic:
            rpr.append("<w:i/>")
        if vert in ("superscript", "subscript"):
            rpr.append(f'<w:vertAlign w:val="{vert}"/>')
        if size_hp:
            rpr.append(f'<w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/>')
        rpr_s = f"<w:rPr>{''.join(rpr)}</w:rPr>" if rpr else ""
        return f'<w:r>{rpr_s}<w:t xml:space="preserve">{escape(seg)}</w:t></w:r>'

    def emit_math(raw_math: str, is_b: bool) -> list[str]:
        norm = _normalize_latex_math(raw_math)
        tok_pat = re.compile(r"(\^\{[^{}]+\}|\^[A-Za-z0-9\+\-⊤]|_\{[^{}]+\}|_[A-Za-z0-9]+)")
        chunks = []
        for tk in tok_pat.split(norm):
            if not tk:
                continue
            if tk.startswith("^"):
                val = tk[2:-1] if tk.startswith("^{") else tk[1:]
                chunks.append(run_xml(val, is_b=is_b, vert="superscript", fnt="Times New Roman"))
            elif tk.startswith("_"):
                val = tk[2:-1] if tk.startswith("_{") else tk[1:]
                chunks.append(run_xml(val, is_b=is_b, vert="subscript", fnt="Times New Roman"))
            else:
                chunks.append(run_xml(tk, is_b=is_b, fnt="Times New Roman"))
        return chunks

    out = []
    # Split by inline $...$ first (avoid escaping inside math expressions)
    math_parts = re.split(r"(\$[^$\n]+\$)", text)
    for mpart in math_parts:
        if not mpart:
            continue
        if mpart.startswith("$") and mpart.endswith("$") and len(mpart) >= 3:
            out.extend(emit_math(mpart[1:-1], is_b=False))
            continue

        # Split non-math prose by **bold** tokens
        parts = re.split(r"(\*\*[^*]+\*\*)", mpart)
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
                    out.append(run_xml(sp, is_b=is_b, vert=("superscript" if is_cite else None)))
            else:
                out.append(run_xml(inner, is_b=is_b))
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


def _read_image_size(path: Path) -> tuple[int, int, str]:
    """Read pixel dimensions (width, height, ext) from PNG or JPEG headers without external libraries."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return max(w, 1), max(h, 1), "png"
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return max(w, 1), max(h, 1), "jpg"
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                i += 2
                continue
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + seg_len
    return 800, 500, path.suffix.lower().lstrip(".") or "png"


def make_image_paragraph(rid: str, doc_pr_id: int, w_px: int, h_px: int, name: str) -> str:
    """Build centered OOXML <w:drawing> paragraph scaled proportionally inside A4 width."""
    max_cx = 5200000  # ~14.4 cm inside 2.54 cm margins
    raw_cx = w_px * 9525
    cx = min(raw_cx, max_cx) if raw_cx >= 1800000 else min(max_cx, raw_cx * 2)
    cy = max(100000, int(cx * h_px / max(w_px, 1)))
    return (
        "<w:p><w:pPr><w:jc w:val=\"center\"/></w:pPr><w:r><w:drawing>"
        "<wp:inline distT=\"0\" distB=\"0\" distL=\"0\" distR=\"0\">"
        f"<wp:extent cx=\"{cx}\" cy=\"{cy}\"/>"
        f"<wp:docPr id=\"{doc_pr_id}\" name=\"{escape(name)}\"/>"
        "<a:graphic><a:graphicData uri=\"http://schemas.openxmlformats.org/drawingml/2006/picture\">"
        "<pic:pic>"
        "<pic:nvPicPr><pic:cNvPr id=\"0\" name=\"Picture\"/><pic:cNvPicPr/></pic:nvPicPr>"
        f"<pic:blipFill><a:blip r:embed=\"{rid}\"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>"
        f"<pic:spPr><a:xfrm><a:off x=\"0\" y=\"0\"/><a:ext cx=\"{cx}\" cy=\"{cy}\"/></a:xfrm>"
        "<a:prstGeom prst=\"rect\"><a:avLst/></a:prstGeom></pic:spPr>"
        "</pic:pic></a:graphicData></a:graphic>"
        "</wp:inline></w:drawing></w:r></w:p>"
    )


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
    embedded_images = []  # list of (rid, media_filename, ext, raw_bytes)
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
            blocks.append(make_paragraph(f"${eq_body}$", align="center", font="Times New Roman", space_before=80, space_after=80))
            continue

        # Markdown figure ![caption](path): embed existing PNG/JPEG cleanly, else centered placeholder
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if m_img:
            cap = m_img.group(1).strip() or "插图位置"
            raw_ref = m_img.group(2).strip()
            img_p = Path(raw_ref)
            if not img_p.is_absolute():
                img_p = md_path.parent / img_p
            if img_p.exists() and img_p.suffix.lower() in (".png", ".jpg", ".jpeg"):
                w_px, h_px, norm_ext = _read_image_size(img_p)
                img_idx = len(embedded_images) + 1
                rid = f"rId{img_idx + 2}"
                media_name = f"image{img_idx}.{norm_ext}"
                embedded_images.append((rid, media_name, norm_ext, img_p.read_bytes()))
                blocks.append(make_image_paragraph(rid, img_idx, w_px, h_px, media_name))
                if m_img.group(1).strip():
                    blocks.append(make_paragraph(cap, align="center", bold=True, font=title_font, size_hp=19))
            else:
                blocks.append(make_paragraph(f"[插图占位：{cap}]", align="center", font=title_font, size_hp=19))
            i += 1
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
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<w:body>{"".join(blocks)}'
        '<w:sectPr>'
        '<w:footerReference w:type="default" r:id="rId2"/>'
        '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>'
        '</w:sectPr>'
        '</w:body></w:document>'
    )

    extra_ct = ""
    img_exts = {ext for _, _, ext, _ in embedded_images}
    if "png" in img_exts:
        extra_ct += '  <Default Extension="png" ContentType="image/png"/>\n'
    if "jpg" in img_exts:
        extra_ct += '  <Default Extension="jpg" ContentType="image/jpeg"/>\n'
    ct_xml = CONTENT_TYPES_XML.replace("</Types>", f"{extra_ct}</Types>") if extra_ct else CONTENT_TYPES_XML

    extra_rels = "".join(
        f'  <Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{mname}"/>\n'
        for rid, mname, _, _ in embedded_images
    )
    doc_rels_xml = DOC_RELS_XML.replace("</Relationships>", f"{extra_rels}</Relationships>") if extra_rels else DOC_RELS_XML

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct_xml)
        z.writestr("_rels/.rels", RELS_XML)
        z.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        z.writestr("word/styles.xml", build_styles_xml(title_font, body_font))
        z.writestr("word/footer1.xml", FOOTER_XML)
        z.writestr("word/document.xml", doc_xml)
        for _, mname, _, raw_b in embedded_images:
            z.writestr(f"word/media/{mname}", raw_b)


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
