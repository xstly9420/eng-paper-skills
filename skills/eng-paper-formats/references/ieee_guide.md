# IEEE Formatting & LaTeX Engineering Guide

Grounded in **27 real robotics `.tex` source trees** (`ieeeconf`: 13/27, `IEEEtran`: 10/27; `IEEEtran.bst`: 18/27; `booktabs`: 15/27) and current IEEE RAS / IEEEtran preparation instructions.

---

## 1. Document Class Selection (`IEEEtran` vs. `ieeeconf`)

| Submission Target | Class & Options | Keyword & Package Notes |
| :--- | :--- | :--- |
| **IEEE RA-L Review / ICRA / IROS** | RAS `ieeeconf.cls`: `\documentclass[letterpaper, 10pt, conference]{ieeeconf}` + `\IEEEoverridecommandlockouts` + `\overrideIEEEmargins` | Official RAS class differs from CTAN `IEEEconf`. Check CFP whether `IEEEkeywords` should be omitted for review drafts; use `\usepackage{cite}` cleanly. |
| **IEEE T-RO / T-MECH / RA-L Final** | `\documentclass[journal]{IEEEtran}` | `\begin{IEEEkeywords} ... \end{IEEEkeywords}` mandatory; final PDF includes author photos/biographies (`IEEEbiography`) at end. |
| **Generic IEEE Conference Draft** | `\documentclass[conference]{IEEEtran}` | Compiles out-of-the-box on TeX Live without external class distribution. |

---

## 2. Empirical IEEE Package & Layout Conventions

1. **Core Preamble**: `amsmath`, `amssymb`, `graphicx`, `booktabs`, `siunitx` (`\unit`, `\qty`, `\SI`), `cite`, `hyperref`, and `algorithm` / `algpseudocode`.
2. **Figures & Sub-Panels**:
   - Prefer `subcaption` (when class permits) or draw embedded `(a)` / `(b)` panels inside one PDF/PGFPlots graphic and reference `Fig.~\ref{fig:x}(b)`.
   - Never load obsolete `subfigure` together with `subcaption` (compilation clash).
   - IEEE table captions go **above** the tabular body (`\caption{...}` before `\begin{tabular}`), ALL-CAPS / small-caps formatting handled by class, and **never** use vertical rules (`|c|c|`). Use `\toprule`, `\midrule`, `\bottomrule`.
3. **Bibliography (`IEEEtran.bst`)**:
   - Wrap `\bibliography{refs}` with `\bibliographystyle{IEEEtran}`.
   - Check that every `\cite{key}` resolves cleanly (no `[?]`), page numbers use double hyphens `--`, and proper nouns / acronyms in BibTeX titles preserve case with braces (`{MPC}`, `{MuJoCo}`, `{Unitree Go2}`).
4. **R1 Revision Diff Hygiene**:
   - Generate clean diff PDFs using `latexdiff old.tex new.tex > diff.tex`, or mark revised prose with a scoped macro (`\newcommand{\rev}[1]{\textcolor{blue}{#1}}`) and remove highlight styling cleanly before camera-ready export.
