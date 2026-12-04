# -*- coding: utf-8 -*-
r"""
Generate a ready-to-draft modular LaTeX project for eng-paper-en.
Supports EN-Robotics (ieeeconf two-column style) and EN-Mechanics (elsarticle manuscript style).
"""
import argparse
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def build_main_tex(venue: str, title: str) -> str:
    if venue == "EN-Mechanics":
        return rf"""\documentclass[preprint,12pt,authoryear]{{elsarticle}}

\usepackage{{amsmath,amssymb}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{siunitx}}
\usepackage{{subcaption}}
\usepackage{{lineno}}
\usepackage{{hyperref}}

\journal{{Cold Regions Science and Technology}}

\begin{{document}}
\begin{{frontmatter}}

\title{{{title}}}

\author[inst1]{{First Author\corref{{cor1}}}}
\ead{{author@example.edu}}
\affiliation[inst1]{{organization={{Department, University}}, country={{Country}}}}
\cortext[cor1]{{Corresponding author.}}

\input{{sections/0_abstract}}

\begin{{highlights}}
\item Quantifies terrain/system sensitivity under controlled loading conditions.
\item Separates parameter fitting runs strictly from holdout validation runs.
\item Defines calibrated applicability bounds in slope, speed, and density.
\end{{highlights}}

\begin{{keyword}}
terramechanics \sep pressure-sinkage \sep constitutive modeling \sep parameter inversion
\end{{keyword}}

\end{{frontmatter}}
\linenumbers

\input{{sections/1_introduction}}
\input{{sections/2_formulation}}
\input{{sections/3_setup}}
\input{{sections/4_results}}
\input{{sections/5_conclusion}}

\section*{{CRediT authorship contribution statement}}
First Author: Conceptualization, Methodology, Investigation, Writing -- original draft.

\section*{{Declaration of competing interest}}
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

\section*{{Data availability}}
Simulation configurations and processed summary datasets will be made available upon publication.

\bibliographystyle{{elsarticle-harv}}
\bibliography{{refs}}
\end{{document}}
"""
    return rf"""\documentclass[letterpaper, 10pt, conference]{{ieeeconf}}
\IEEEoverridecommandlockouts
\overrideIEEEmargins

\usepackage{{amsmath,amssymb,amsfonts}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{siunitx}}
\usepackage{{subcaption}}
\usepackage{{cite}}
\usepackage{{hyperref}}

\title{{\LARGE \bf
{title}
}}

\author{{First Author$^{{1}}$ and Second Author$^{{2}}$%
\thanks{{$^{{1}}$Affiliation and email.}}%
}}

\begin{{document}}
\maketitle
\thispagestyle{{empty}}
\pagestyle{{empty}}

\input{{sections/0_abstract}}

\begin{{IEEEkeywords}}
quadruped robot; model predictive control; deformable terrain; state estimation
\end{{IEEEkeywords}}

\input{{sections/1_introduction}}
\input{{sections/2_formulation}}
\input{{sections/3_setup}}
\input{{sections/4_results}}
\input{{sections/5_conclusion}}

\section*{{Acknowledgment}}
This work was supported by relevant research grants.

\bibliographystyle{{IEEEtran}}
\bibliography{{refs}}
\end{{document}}
"""


def build_sections(venue: str) -> dict[str, str]:
    intro_body = (
        "\\section{Introduction}\n"
        "% Paragraph 1: Motivation & engineering pain point.\n"
        "Legged robots navigating compliant or sloped surfaces experience unmodeled foot sinkage and tangential slip.\n\n"
        "% Paragraph 2: Taxonomy of prior literature grouped by physical/algorithmic school.\n"
        "Prior rigid-contact controllers rely on Coulomb friction cones calibrated on hard ground~\\cite{bekker1969}.\n\n"
        "% Paragraph 3: Structural gap & proposed framework.\n"
        "However, lumped contact approximations neglect pressure-sinkage hysteresis across loose strata.\n"
        "To bridge this gap, this paper formulates a coupled terrain-aware dynamics and control pipeline.\n\n"
    )
    if venue == "EN-Robotics":
        intro_body += (
            "% Paragraph 4: Concise contributions list + roadmap.\n"
            "The primary contributions are summarized as follows:\n"
            "\\begin{itemize}\n"
            "  \\item Analytical formulation of the state-dependent contact constraint.\n"
            "  \\item Real-time convex solver achieving sub-millisecond tracking bounds.\n"
            "  \\item Cross-validated benchmark trials isolating fitted and holdout sets.\n"
            "\\end{itemize}\n"
        )
    else:
        intro_body += (
            "% Closing paragraph (continuous prose, no bullets for mechanics journals).\n"
            "Consequently, the remainder of this study establishes the governing constitutive model, "
            "documents the test apparatus, compares fitted versus holdout regimes, and bounds the validity domain.\n"
        )

    abstract_tex = (
        "\\begin{abstract}\n"
        "% Target: EN-Robotics 150-200 words (7-9 sents) | EN-Mechanics 190-260 words (8-12 sents).\n"
        "% Include concrete conditions and >=1 quantitative gain; avoid citations and Fig. references.\n"
        "Legged locomotion and suspension systems operating over deformable media suffer stability degradation "
        "when nominal rigid-ground assumptions fail to capture sinkage and slip hysteresis. "
        "To resolve this limitation, this study develops a coupled terrain-aware modeling and control formulation "
        "integrated into a unified validation workflow. "
        "By locking coordinate conventions and inverting constitutive parameters exclusively on dedicated fitting trials, "
        "the proposed method predicts normal reaction forces and tangential drag across independent holdout runs. "
        "Comparative evaluation demonstrates a 24.5\\% reduction in tracking error at 200~Hz control update rates.\n"
        "\\end{abstract}\n"
    )

    formulation_tex = (
        "\\section{Problem Formulation and Modeling}\n"
        "% Declare coordinate frames {W}, {B}, {C}, state vector ordering, and physical assumptions first.\n"
        "All translational vectors follow the world frame $\\{W\\}$ and robot base frame $\\{B\\}$.\n"
        "Figure~\\ref{fig:arch} illustrates the input-processing-output signal flow before deriving Eq.~(1).\n\n"
        "\\begin{figure}[t]\n"
        "  \\centering\n"
        "  \\fbox{\\parbox{0.85\\linewidth}{\\centering Placeholder for System Architecture Diagram}}\n"
        "  \\caption{Overall architecture mapping state measurements through contact estimation to joint torque commands.}\n"
        "  \\label{fig:arch}\n"
        "\\end{figure}\n\n"
        "\\begin{equation}\n"
        "  \\mathbf{M}(\\mathbf{q})\\ddot{\\mathbf{q}} + \\mathbf{h}(\\mathbf{q},\\dot{\\mathbf{q}}) = \\mathbf{S}^\\top \\boldsymbol{\\tau} + \\mathbf{J}_c^\\top \\mathbf{f}_c\n"
        "\\end{equation}\n"
    )

    setup_tex = (
        "\\section{Simulation and Experimental Setup}\n"
        "% State hardware/software versions, solver step, and sensor rates ONCE here.\n"
        "Table~\\ref{tab:matrix} partitions all trials into frozen fitting runs and unseen holdout verification runs.\n\n"
        "\\begin{table}[t]\n"
        "  \\centering\n"
        "  \\caption{Test matrix separating frozen parameter-fitting conditions from independent holdout validation sets.}\n"
        "  \\label{tab:matrix}\n"
        "  \\begin{tabular}{llll}\n"
        "    \\toprule\n"
        "    Run Group & Condition & Sampling (Hz) & Role \\\\\n"
        "    \\midrule\n"
        "    A1/A3/A5 & Nominal speed & 200 & Parameter fitting \\\\\n"
        "    A2/A4/A6 & Elevated load & 200 & Holdout validation \\\\\n"
        "    \\bottomrule\n"
        "  \\end{tabular}\n"
        "\\end{table}\n"
    )

    results_heading = "\\section{Results}\n" if venue == "EN-Mechanics" else "\\section{Results and Discussion}\n"
    results_tex = (
        f"{results_heading}"
        "% Open every paragraph with the primary quantitative finding; place (Fig.~\\ref{fig:arch}) at sentence end.\n"
        "On holdout trials, the proposed formulation reduces vertical tracking RMSE by 24.5\\% relative to rigid baselines (Fig.~\\ref{fig:arch}).\n\n"
    )
    if venue == "EN-Mechanics":
        results_tex += (
            "\\section{Discussion}\n"
            "% Standalone Discussion: 1) physical mechanism, 2) scale/rate sensitivity, 3) literature dialogue, 4) limitations.\n"
            "These gains arise because pressure-sinkage coupling bounds excessive foot penetration prior to swing transition.\n"
            "Current findings remain bounded to quasi-steady dry snow densities tested in simulation.\n"
        )
    else:
        results_tex += (
            "\\subsection*{Limitations}\n"
            "Physical validation remains constrained to level hard-ground baselines and brief flat-surface stance.\n"
        )

    conc_heading = "\\section{Conclusions}\n" if venue == "EN-Mechanics" else "\\section{Conclusion}\n"
    conc_tex = (
        f"{conc_heading}"
        "% Recap scope, 2-3 verified quantitative takeaways, and 1 bounded future step.\n"
        "This paper presented a physically grounded terrain-aware formulation for legged and suspension dynamics. "
        "Holdout experiments confirmed a 24.5\\% tracking error reduction under 200~Hz closed-loop execution. "
        "Future work will extend independent field calibration across varied moisture and temperature regimes.\n"
    )

    return {
        "0_abstract.tex": abstract_tex,
        "1_introduction.tex": intro_body,
        "2_formulation.tex": formulation_tex,
        "3_setup.tex": setup_tex,
        "4_results.tex": results_tex,
        "5_conclusion.tex": conc_tex,
    }


STARTER_BIB = """@book{bekker1969,
  author    = {Bekker, M. G.},
  title     = {Introduction to Terrain-Vehicle Systems},
  publisher = {University of Michigan Press},
  year      = {1969}
}
"""


def scaffold_en_project(out_dir: Path, venue: str = "EN-Robotics", title: str | None = None, force: bool = False) -> None:
    if not title:
        title = "Terrain-Aware Whole-Body Modeling and Control for Compliant Locomotion"
    out_dir.mkdir(parents=True, exist_ok=True)
    sec_dir = out_dir / "sections"
    sec_dir.mkdir(parents=True, exist_ok=True)

    main_path = out_dir / "main.tex"
    if main_path.exists() and not force:
        raise FileExistsError(f"{main_path} already exists; pass --force to overwrite.")

    main_path.write_text(build_main_tex(venue, title), encoding="utf-8")
    (out_dir / "refs.bib").write_text(STARTER_BIB, encoding="utf-8")

    for fname, content in build_sections(venue).items():
        (sec_dir / fname).write_text(content, encoding="utf-8")

    matrix_src = TEMPLATES_DIR / "claim_evidence_matrix.md"
    if matrix_src.exists():
        (out_dir / "claim_evidence_matrix.md").write_text(matrix_src.read_text(encoding="utf-8"), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Scaffold a modular LaTeX paper project calibrated for EN-Robotics or EN-Mechanics.")
    ap.add_argument("out_dir", help="Target directory for the generated LaTeX project")
    ap.add_argument("--venue", choices=["EN-Robotics", "EN-Mechanics"], default="EN-Robotics")
    ap.add_argument("--title", default=None, help="Manuscript title")
    ap.add_argument("--force", action="store_true", help="Overwrite existing main.tex if present")
    args = ap.parse_args()

    out = Path(args.out_dir)
    scaffold_en_project(out, venue=args.venue, title=args.title, force=args.force)
    print(f"Scaffolded {args.venue} project at: {out}")


if __name__ == "__main__":
    main()
