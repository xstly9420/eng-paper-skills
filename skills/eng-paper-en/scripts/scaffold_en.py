"""Generate an evidence-first modular LaTeX draft for engineering manuscripts."""

import argparse
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
VENUE_CLASSES = {
    "EN-Robotics": ("IEEEtran", "ieeeconf"),
    "EN-Mechanics": ("elsarticle",),
}

TITLE_ESCAPES = str.maketrans({
    "\\": r"\textbackslash{}",
    "{": r"\{", "}": r"\}", "#": r"\#", "$": r"\$", "%": r"\%",
    "&": r"\&", "_": r"\_", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
})


def build_main_tex(venue: str, title: str, latex_class: str | None = None) -> str:
    classes = VENUE_CLASSES[venue]
    latex_class = latex_class or classes[0]
    if latex_class not in classes:
        raise ValueError(f"{venue} supports these starter classes: {', '.join(classes)}")

    title = title.translate(TITLE_ESCAPES)
    if latex_class == "elsarticle":
        preamble = r"\documentclass[preprint,12pt,authoryear]{elsarticle}"
        front = rf"""
\begin{{document}}
\begin{{frontmatter}}
\title{{{title}}}
% Supply verified author details according to the venue's review policy.
\author{{Author details pending}}
\input{{sections/0_abstract}}
\begin{{keyword}}
[VERIFY] % Replace with the target venue's approved keywords.
\end{{keyword}}
\end{{frontmatter}}
"""
        back = r"""
% Add only venue-required, author-confirmed funding, CRediT, conflict, and data statements.
% Add citations to verified entries in refs.bib before enabling these lines:
% \bibliographystyle{elsarticle-harv}
% \bibliography{refs}
"""
    else:
        if latex_class == "ieeeconf":
            preamble = r"""\documentclass[letterpaper,10pt,conference]{ieeeconf}
% Obtain ieeeconf.cls from IEEE RAS/PaperCept and place it beside main.tex.
\ifdefined\overrideIEEEmargins
  \overrideIEEEmargins
\else
  \PackageError{eng-paper-en}{IEEE RAS ieeeconf.cls required}{Use the official IEEE RAS/PaperCept class, not the similarly named CTAN class.}
\fi"""
            keywords = "% IEEE RA-L review keywords are entered in PaperCept; no IEEEkeywords environment here.\n"
        else:
            preamble = r"\documentclass[conference,letterpaper]{IEEEtran}"
            keywords = "\\begin{IEEEkeywords}\n[VERIFY] % Replace with venue-approved keywords.\n\\end{IEEEkeywords}\n"
        front = rf"""
\begin{{document}}
\title{{{title}}}
% Keep the author block blank for double-anonymous review when required.
\author{{}}
\maketitle
\input{{sections/0_abstract}}
""" + keywords
        back = r"""
% Add acknowledgments and author information only when allowed for this submission stage.
% Add citations to verified entries in refs.bib before enabling these lines:
% \bibliographystyle{IEEEtran}
% \bibliography{refs}
"""

    packages = r"""
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{siunitx}
"""
    inputs = "\n".join(
        rf"\input{{sections/{section[:-4]}}}"
        for section in build_sections(venue)
        if section != "0_abstract.tex"
    )
    return f"{preamble}\n{packages}\n{front}\n{inputs}\n{back}\\end{{document}}\n"


def build_sections(venue: str) -> dict[str, str]:
    results_heading = "Results" if venue == "EN-Mechanics" else "Results and Discussion"
    result = rf"""\section{{{results_heading}}}
[DATA-PENDING]
% Write one comparison per paragraph. Identify condition, metric, baseline and panel.
% Explain exceptions and trade-offs. State whether an explanation is measured or inferred.
"""
    if venue == "EN-Mechanics":
        result += r"""
\section{Discussion}
[DATA-PENDING]
% Explain the supported mechanism, material or scale limitations, and any disagreement.
"""
    return {
        "0_abstract.tex": r"""\begin{abstract}
[DATA-PENDING]
% State the bottleneck, intervention, evaluation setting, and verified principal result.
\end{abstract}
""",
        "1_introduction.tex": r"""\section{Introduction}
[VERIFY]
% Link the physical problem, representative approaches, and remaining constraint.
% Connect each contribution to the evidence that addresses it.
""",
        "2_formulation.tex": r"""\section{Modeling and Formulation}
[VERIFY]
% Define the physical system, input/output, frames, signs, units and assumptions.
% Introduce the equation through the physical role of its terms.
""",
        "3_setup.tex": r"""\section{Evaluation Setup}
[DATA-PENDING]
% Specify comparisons, common settings, inputs, metrics and sample counts.
% Mark fitted vs. held-out runs and simulation vs. physical tests.
""",
        "4_results.tex": result,
        "5_conclusion.tex": r"""\section{Conclusion}
[DATA-PENDING]
% Summarize supported findings and their scope using the final results.
""",
    }


def scaffold_en_project(
    out_dir: Path,
    venue: str = "EN-Robotics",
    title: str | None = None,
    force: bool = False,
    latex_class: str | None = None,
) -> None:
    title = title or "[VERIFY]"
    sections_dir = out_dir / "sections"
    if sections_dir.is_symlink() or (sections_dir.exists() and not sections_dir.is_dir()):
        raise FileExistsError(f"Expected a regular directory: {sections_dir}")
    files = {
        out_dir / "main.tex": build_main_tex(venue, title, latex_class),
        out_dir / "refs.bib": "% Add verified references here.\n",
        out_dir / "claim_evidence_matrix.md": (TEMPLATES_DIR / "claim_evidence_matrix.md").read_text(encoding="utf-8"),
    }
    files.update({
        sections_dir / name: content
        for name, content in build_sections(venue).items()
    })
    blocked = [
        path for path in files
        if path.is_symlink() or (path.exists() and not (force and path.is_file()))
    ]
    if blocked:
        names = ", ".join(str(path) for path in blocked)
        raise FileExistsError(f"Output paths already exist: {names}. Choose a new directory or pass --force to overwrite files.")
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w" if force else "x", encoding="utf-8") as stream:
            stream.write(content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out_dir", type=Path, help="Target directory")
    parser.add_argument("--venue", choices=list(VENUE_CLASSES), default="EN-Robotics")
    parser.add_argument("--latex-class", choices=["IEEEtran", "ieeeconf", "elsarticle"])
    parser.add_argument("--title", help="Plain-text manuscript title")
    parser.add_argument("--force", action="store_true", help="Overwrite every generated file if present")
    args = parser.parse_args()
    try:
        scaffold_en_project(args.out_dir, args.venue, args.title, args.force, args.latex_class)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Scaffolded {args.venue} project at: {args.out_dir}")


if __name__ == "__main__":
    main()
