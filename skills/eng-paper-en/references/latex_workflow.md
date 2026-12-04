# English LaTeX drafting and revision

## Pick the parent project before writing source

| Situation | Action |
| --- | --- |
| Editing an existing manuscript | Identify the root file, engine, active class, bibliography backend, and included files. Extend the project's macros and label conventions. Keep unrelated preamble and metadata intact. |
| Generic engineering or IEEE conference draft | The scaffold's default EN-Robotics class is CTAN IEEEtran with the conference option. For submission, use the venue's own current instructions and template. |
| IEEE RA-L first submission or revision | Use the RAS/PaperCept ieeeconf class beside main.tex and follow anonymous-review instructions. The registry's similarly named IEEEconf class is a different implementation. For this review template, omit the IEEEkeywords environment. |
| IEEE RA-L accepted final version | Start from the final journal instructions and IEEEtran template. Restore verified authors, affiliations, acknowledgments, and required keywords only at the appropriate stage. |
| EN-Mechanics draft | Default to elsarticle for an Elsevier-style working draft. For a Copernicus journal such as The Cryosphere, use its official project and adapt only section source. Follow the venue's bibliography, caption, layout and line-number requirements. |

References: [IEEE RA-L preparation instructions](https://www.ieee-ras.org/publications/ra-l/ra-l-information-for-authors/) · [CTAN IEEEconf class](https://ctan.org/pkg/ieeeconf) · [Copernicus guidelines for authors](https://publications.copernicus.org/for_authors/manuscript_preparation.html).

The optional scaffold switch is `--latex-class ieeeconf`. Use the relevant official package from the first link. The standalone `templates/ieee_ral_skeleton.tex` also expects that official class. `--title` takes plain text. For specialty math in a title, edit the resulting LaTeX source. Scaffolds contain unresolved evidence markers on purpose. Add verified entries to `refs.bib` and enable the bibliography commands when the first citations are inserted.

## Build the prose and source together

1. Translate the evidence into a paragraph plan before writing markup. Introduce axes, conditions, control signals and important symbols where first used. Use blank lines for paragraphs. Give headings an engineering purpose instead of dumping one subsection per file or figure.
2. Introduce a governing equation in prose, punctuate it as part of the sentence, then interpret its terms. Use `equation` for a single referenced identity, `align` for related lines, and `\eqref{eq:...}` where the project uses amsmath. Use `\mathrm{rms}`-style labels for descriptive subscripts and preserve existing vector conventions. Use `siunitx` when compatible, or reuse the house unit macros. Do not infer the sign or the coordinate frame from a variable name.
3. Use stable labels such as `fig:bump` and `tab:conditions`. Place float labels after captions and equation labels inside the numbered environment. Refer with `Fig.~\ref{fig:bump}` or the project's established reference macro. Locate a panel using the existing package or the approved venue convention. For a single graphics file with embedded (a)/(b) marks, `Fig.~\ref{fig:bump}(b)` needs no subfigure package.
4. Give the caption a descriptive first phrase and state case and panel meanings. Define bars or shading and the number of independent runs when shown. Figures reveal patterns and transient events. Tables preserve the complete numeric comparison. Prose interprets a subset with a clear condition, baseline, metric and qualifier. Keep units consistent between axes, caption, text and table headings. Adopt the class or official instructions before loading `caption`, `subcaption`, `subfig` or any package that changes captions.
5. Keep citations tied to claims and preserve their keys. Use the template's existing BibTeX or Biber pipeline. For an author–year project, use textual and parenthetical macros as appropriate. Retain the standard style for a numbered venue. Do not paste a generated bibliography with unverified entries into the source.

## Compilable miniature

This teaching example uses seven synthetic samples per series. The table is computed from the acceleration samples shown in panel (a). Panel (b) supplies the trade-off. The standalone example uses PGFPlots to draw the curves directly. In an existing manuscript, use its figure workflow and replace these curves with verified graphics.

~~~latex
\documentclass{article}
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{siunitx}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}

\begin{document}
\section{Illustrative analysis}
For \(N\) equally spaced samples in the comparison window, the root mean
square (RMS) vertical body acceleration is
\begin{equation}
  a_{\mathrm{rms}} =
  \sqrt{\frac{1}{N}\sum_{k=1}^{N} a_z[k]^2},
  \label{eq:acc-rms}
\end{equation}
where \(a_z[k]\) is sample \(k\) of the vertical body acceleration.

\begin{figure}[!htbp]
  \centering
  \begin{minipage}{.47\linewidth}
  \begin{tikzpicture}
    \begin{axis}[
      width=\linewidth, height=42mm, title={(a)},
      xlabel={Time (\unit{\second})},
      ylabel={Acceleration (\unit{\metre\per\second\squared})},
      xmin=0, xmax=.6, ymin=-3, ymax=5,
      legend style={font=\scriptsize, at={(.99,.99)}, anchor=north east},
      tick label style={font=\scriptsize}, label style={font=\small}]
    \addplot[black, dashed, mark=o] coordinates
      {(0,0) (.1,1.8) (.2,4) (.3,-2.5) (.4,-1.5) (.5,.6) (.6,0)};
    \addlegendentry{Baseline}
    \addplot[blue!70!black, thick, mark=*] coordinates
      {(0,0) (.1,1) (.2,3) (.3,-1.6) (.4,-.8) (.5,.4) (.6,0)};
    \addlegendentry{Active}
    \end{axis}
  \end{tikzpicture}
  \end{minipage}\hfill
  \begin{minipage}{.47\linewidth}
  \begin{tikzpicture}
    \begin{axis}[
      width=\linewidth, height=42mm, title={(b)},
      xlabel={Time (\unit{\second})}, ylabel={Travel (\unit{\milli\metre})},
      xmin=0, xmax=.6, ymin=-8, ymax=17,
      tick label style={font=\scriptsize}, label style={font=\small}]
    \addplot[black, dashed, mark=o] coordinates
      {(0,0) (.1,4) (.2,10) (.3,8) (.4,-5) (.5,-1) (.6,0)};
    \addplot[blue!70!black, thick, mark=*] coordinates
      {(0,0) (.1,5) (.2,13.5) (.3,12) (.4,-6) (.5,-2) (.6,0)};
    \addplot[gray, dotted] coordinates {(0,15) (.6,15)};
    \end{axis}
  \end{tikzpicture}
  \end{minipage}
  \caption{Synthetic bump response. (a) Vertical body acceleration.
  (b) Suspension travel. Both panels share the same sample times.
  The dotted line in (b) marks the positive travel limit.}
  \label{fig:bump}
\end{figure}

\begin{table}[!htbp]
  \centering
  \caption{Fictional RMS acceleration over the common bump window.}
  \label{tab:bump}
  \begin{tabular}{lc}
    \toprule
    Controller & RMS acceleration (\unit{\metre\per\second\squared}) \\
    \midrule
    Baseline & 2.00 \\
    Active & 1.38 \\
    \bottomrule
  \end{tabular}
\end{table}

In the synthetic bump case, the active response reduces the acceleration
peak from \qty{4.0}{\metre\per\second\squared} to
\qty{3.0}{\metre\per\second\squared} at \qty{0.2}{\second}
(Fig.~\ref{fig:bump}(a)). At that instant, travel reaches
\qty{13.5}{\milli\metre}, approaching the \qty{15}{\milli\metre}
positive limit (Fig.~\ref{fig:bump}(b)). Table~\ref{tab:bump}
reports the RMS from \eqref{eq:acc-rms} over all seven samples.
\end{document}
~~~

## Verify in the real project

- Use the project's build recipe. With a compatible pdfLaTeX project, run `latexmk -pdf -no-shell-escape -halt-on-error main.tex` from the root. If the project needs XeLaTeX or LuaLaTeX, use `latexmk -xelatex` or `latexmk -lualatex` and the applicable options.
- For an unresolved label, inspect the exact key in the source and compare the final compilation log. `\ref{bump}` and `\ref{fig:bump}` refer to different keys. Check subpanel labels separately. For external references or macro-generated keys, the compiled manuscript determines whether the reference resolves.
- Check for undefined citations or references, missing assets, unsupported commands, and warnings affecting layout. Check captions, readable axes and legends, column width, float order, equations and bibliography in the rendered PDF.
- Compare changed prose against the underlying data and visuals. A successful compile checks source integration. Validate submission rules, numbers and evidence separately.
