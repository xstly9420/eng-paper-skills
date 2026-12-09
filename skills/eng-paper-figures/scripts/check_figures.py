# -*- coding: utf-8 -*-
r"""
Zero-dependency engineering figure & manuscript visual-synergy checker (eng-paper-figures).
Inspects raster pixel dimensions (PNG/JPEG), effective print PPI at single/double column width,
vector asset detection (PDF/EPS), aspect ratios, missing manuscript image paths, [H] float spam,
duplicate caption prefixes, terse captions, and subpanel-to-prose coverage.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

COLUMN_WIDTHS_IN = {
    "single": 3.5,   # IEEE double-column single column (~88 mm)
    "double": 7.16,  # IEEE/Elsevier full text width (~180 mm)
}


def _png_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()[:32]
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return int(w), int(h)


def _jpeg_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i + 3 < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            continue
        if i + 1 >= n:
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        if seg_len < 2 or i + seg_len > n:
            break
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            if i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return int(w), int(h)
        i += seg_len
    return None


def inspect_image(path: Path, col_width_in: float) -> dict:
    ext = path.suffix.lower()
    if ext in (".pdf", ".eps"):
        head = path.read_bytes()[:64]
        is_vec = (ext == ".pdf" and head.startswith(b"%PDF-")) or (ext == ".eps" and (b"%!PS" in head or head[:4] == b"\xc5\xd0\xd3\xc6"))
        return {
            "file": path.name,
            "kind": f"vector ({ext})",
            "dims": "vector",
            "ppi": "Inf",
            "status": "PASS" if is_vec else "WARN",
            "note": "Vector asset scales cleanly" if is_vec else "Unrecognized vector header",
        }
    dims = _png_size(path) if ext == ".png" else (_jpeg_size(path) if ext in (".jpg", ".jpeg") else None)
    if not dims:
        return {
            "file": path.name,
            "kind": ext or "unknown",
            "dims": "unknown",
            "ppi": 0,
            "status": "WARN",
            "note": "Could not parse raster dimensions",
        }
    w, h = dims
    eff_ppi = round(w / col_width_in, 1)
    ar = round(w / max(h, 1), 2)
    notes = []
    if eff_ppi < 200.0:
        status = "FAIL"
        notes.append(f"{eff_ppi} PPI < 200 PPI floor at {col_width_in} in width")
    elif eff_ppi < 300.0:
        status = "WARN"
        notes.append(f"{eff_ppi} PPI (200-299 acceptable for 3D renders; >=300 PPI preferred)")
    else:
        status = "PASS"
        notes.append(f"Crisp print resolution ({eff_ppi} PPI)")
    if ar > 4.5 or (h / max(w, 1)) > 2.5:
        if status == "PASS":
            status = "WARN"
        notes.append(f"Extreme aspect ratio {ar}:1")
    return {
        "file": path.name,
        "kind": ext.lstrip(".").upper(),
        "dims": f"{w}x{h}",
        "ppi": eff_ppi,
        "status": status,
        "note": "; ".join(notes),
    }


def _extract_tex_captions(raw: str) -> list[str]:
    caps = []
    for m in re.finditer(r"\\caption\s*\{", raw):
        idx = m.end()
        depth = 1
        out = []
        while idx < len(raw) and depth > 0:
            ch = raw[idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            out.append(ch)
            idx += 1
        caps.append("".join(out).strip())
    return caps


def check_target(target: Path, column: str = "single", images_dir: Path | None = None) -> dict:
    col_w = COLUMN_WIDTHS_IN[column]
    img_results = []
    doc_findings = []

    def add_doc(item: str, status: str, val, exp, note: str = ""):
        doc_findings.append({"item": item, "status": status, "value": val, "target": exp, "note": note})

    scan_dirs: list[Path] = []
    explicit_imgs: list[Path] = []
    if target.is_dir():
        scan_dirs.append(target)
    elif target.is_file():
        ext = target.suffix.lower()
        raw = target.read_text(encoding="utf-8", errors="ignore")
        if ext == ".tex":
            raw_nc = re.sub(r"(?<!\\)(?<!\d)%.*", "", raw)
            # 1) Included image resolution and existence
            missing_imgs = []
            for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", raw_nc):
                rel = m.group(1).strip()
                cand = target.parent / rel
                if not cand.exists() and not cand.suffix:
                    for sfx in (".pdf", ".png", ".jpg", ".jpeg", ".eps"):
                        if (target.parent / (rel + sfx)).exists():
                            cand = target.parent / (rel + sfx)
                            break
                if cand.exists() and cand.is_file():
                    explicit_imgs.append(cand)
                else:
                    missing_imgs.append(rel)
            add_doc("Referenced Image Paths", "FAIL" if missing_imgs else "PASS", len(missing_imgs), "0 missing", ", ".join(missing_imgs[:5]) or "All referenced images found")

            # 2) [H] float spam
            h_floats = len(re.findall(r"\\begin\{figure\*?\}\[H\]", raw_nc))
            add_doc("Float Placement ([H] Overuse)", "WARN" if h_floats >= 2 else "PASS", h_floats, "<2 [H] hard-pins", "Prefer [t]/[!t] top floats in double-column manuscripts")

            # 3) Captions: length, duplicate prefix, subpanel synergy
            caps = _extract_tex_captions(raw_nc)
            dup_caps = sum(1 for c in caps if re.search(r"\b(?:Figure|Fig\.|Table)\s*(?:~?\\ref\{[^}]+\}|\d+)\s*[\.:]", c, re.I))
            add_doc("Caption Duplicate Prefix", "WARN" if dup_caps else "PASS", dup_caps, "0", "Remove manual 'Figure N.' inside \\caption{}")
            terse_caps = [c[:35] for c in caps if len(re.findall(r"[A-Za-z]+", re.sub(r"\\[a-zA-Z]+\{[^}]*\}", " ", c))) < 6]
            add_doc("Self-Contained Captions (>=6w)", "WARN" if terse_caps else "PASS", len(terse_caps), "0 terse", "; ".join(terse_caps[:3]))

            subpanel_caps = sum(1 for c in caps if "(a)" in c and "(b)" in c)
            if subpanel_caps:
                body_nc = re.sub(r"\\caption\s*\{[^}]*\}", " ", raw_nc)
                has_sub_call = bool(re.search(r"(?:\\ref\{fig:[^}]+\}\([a-z]\)|Fig\.?\s*~?\\ref\{[^}]+\}[a-z]|\([a-z]\)\s*[-–]\s*\([a-z]\)|\\subref)", body_nc))
                add_doc("Subpanel-to-Prose Citation", "PASS" if has_sub_call else "WARN", has_sub_call, "True", "Cite exact subpanels like Fig.~\\ref{fig:1}(a) in prose")

        elif ext == ".md":
            missing_imgs = []
            for m in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", raw):
                rel = m.group(2).strip().split()[0]
                if rel.startswith(("http://", "https://")):
                    continue
                cand = (target.parent / rel).resolve()
                if cand.exists() and cand.is_file():
                    explicit_imgs.append(cand)
                else:
                    missing_imgs.append(rel)
            add_doc("Referenced Image Paths", "FAIL" if missing_imgs else "PASS", len(missing_imgs), "0 missing", ", ".join(missing_imgs[:5]) or "All referenced images found")

    if images_dir and images_dir.is_dir():
        scan_dirs.append(images_dir)

    seen_imgs: set[Path] = set()
    for p in explicit_imgs:
        rp = p.resolve()
        if rp not in seen_imgs:
            seen_imgs.add(rp)
            img_results.append(inspect_image(p, col_w))
    for d in scan_dirs:
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".pdf", ".eps"):
                rp = p.resolve()
                if rp not in seen_imgs:
                    seen_imgs.add(rp)
                    img_results.append(inspect_image(p, col_w))

    all_statuses = [x["status"] for x in img_results] + [x["status"] for x in doc_findings]
    return {
        "target": str(target),
        "column": column,
        "column_width_in": col_w,
        "images_checked": len(img_results),
        "pass": sum(1 for s in all_statuses if s == "PASS"),
        "warn": sum(1 for s in all_statuses if s == "WARN"),
        "fail": sum(1 for s in all_statuses if s == "FAIL"),
        "images": img_results,
        "manuscript_checks": doc_findings,
    }


def format_md(res: dict) -> str:
    lines = [
        f"## Figure & Visual-Synergy Pre-Flight (`{res['column']}` col = {res['column_width_in']} in)",
        f"- Target: `{res['target']}` | Images checked: `{res['images_checked']}`",
        f"- Summary: **PASS {res['pass']}** | **WARN {res['warn']}** | **FAIL {res['fail']}**\n",
    ]
    if res["images"]:
        lines += [
            "### Image Assets",
            "| File | Format | Dims | Eff. PPI | Status | Notes |",
            "| :--- | :---: | :---: | :---: | :---: | :--- |",
        ]
        for im in res["images"]:
            lines.append(f"| {im['file']} | {im['kind']} | {im['dims']} | {im['ppi']} | **{im['status']}** | {im['note']} |")
        lines.append("")
    if res["manuscript_checks"]:
        lines += [
            "### Manuscript Figure-Text Synergy",
            "| Check | Status | Measured | Target | Notes |",
            "| :--- | :---: | :--- | :--- | :--- |",
        ]
        for f in res["manuscript_checks"]:
            lines.append(f"| {f['item']} | **{f['status']}** | {f['value']} | {f['target']} | {str(f['note']).replace('|', '/')} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Check image print-width PPI and figure-text synergy in .tex/.md drafts.")
    ap.add_argument("target", nargs="?", help="Path to figures directory, .tex, or .md manuscript")
    ap.add_argument("--images", help="Optional explicit directory of figure files (.png/.jpg/.pdf/.eps)")
    ap.add_argument("--column", choices=["single", "double"], default="single", help="Target print width (single=3.5 in, double=7.16 in)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    tgt_arg = args.target or args.images
    if not tgt_arg:
        ap.error("Supply a manuscript/directory positional path or --images <dir>.")
    tgt = Path(tgt_arg)
    img_dir = Path(args.images) if args.images else None
    if not tgt.exists():
        print(f"Target not found: {tgt}", file=sys.stderr)
        sys.exit(2)

    res = check_target(tgt, column=args.column, images_dir=img_dir)
    print(json.dumps(res, indent=2) if args.json else format_md(res))
    sys.exit(1 if res["fail"] > 0 else 0)


if __name__ == "__main__":
    main()
