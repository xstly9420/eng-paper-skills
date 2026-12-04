# -*- coding: utf-8 -*-
r"""
Generate a ready-to-draft Chinese academic Markdown project for eng-paper-zh.
Supports ZH-Core (中文核心/一级学报) and ZH-Thesis (工学硕士学位论文).
"""
import argparse
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def scaffold_zh_project(out_dir: Path, venue: str = "ZH-Core", title: str | None = None, force: bool = False) -> None:
    tpl_name = "zh_thesis_skeleton.md" if venue == "ZH-Thesis" else "zh_core_skeleton.md"
    tpl_path = TEMPLATES_DIR / tpl_name
    text = tpl_path.read_text(encoding="utf-8")

    if title:
        lines = text.splitlines()
        for idx, ln in enumerate(lines):
            if ln.startswith("# "):
                lines[idx] = f"# {title.strip()}"
                break
        text = "\n".join(lines) + "\n"

    matrix_src = TEMPLATES_DIR / "claim_evidence_matrix_zh.md"
    files = {
        out_dir / "manuscript.md": text,
        out_dir / matrix_src.name: matrix_src.read_text(encoding="utf-8"),
    }
    blocked = [
        path for path in files
        if path.is_symlink() or (path.exists() and not (force and path.is_file()))
    ]
    if blocked:
        names = ", ".join(str(path) for path in blocked)
        raise FileExistsError(f"Output paths already exist: {names}. Choose a new directory or pass --force to overwrite files.")
    out_dir.mkdir(parents=True, exist_ok=True)
    for path, content in files.items():
        with path.open("w" if force else "x", encoding="utf-8") as stream:
            stream.write(content)


def main():
    ap = argparse.ArgumentParser(description="Scaffold a Chinese academic manuscript project (ZH-Core or ZH-Thesis).")
    ap.add_argument("out_dir", help="Target directory for the generated Chinese manuscript project")
    ap.add_argument("--venue", choices=["ZH-Core", "ZH-Thesis"], default="ZH-Core")
    ap.add_argument("--title", default=None, help="Manuscript title in Chinese")
    ap.add_argument("--force", action="store_true", help="Overwrite the generated manuscript and evidence matrix if present")
    args = ap.parse_args()

    out = Path(args.out_dir)
    try:
        scaffold_zh_project(out, venue=args.venue, title=args.title, force=args.force)
    except OSError as error:
        ap.error(str(error))
    print(f"Scaffolded {args.venue} project at: {out}")


if __name__ == "__main__":
    main()
