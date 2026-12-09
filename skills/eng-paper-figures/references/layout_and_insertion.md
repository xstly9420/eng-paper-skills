# Layout, Sizing & LaTeX/Word Insertion Standards

Grounded in an empirical audit of **27 real robotics and mechanics arXiv `.tex` source trees** (`256` total figures) and IEEE / Elsevier / Chinese Tier-1 production requirements.

---

## 1. Empirical LaTeX Insertion Benchmarks (27 Real `.tex` Trees)

- **Column Span Choice**:
  - Single-column `\begin{figure}` accounts for **66.8%** (`171/256`) of figures—default for single curves, 1-by-2 compact panels, or simple hardware frames (`3.5 in` / `88 mm` column width in IEEE double-column).
  - Double-column spanning `\begin{figure*}` accounts for **33.2%** (`85/256`), used by **77.8%** (`21/27`) of papers for system architecture (`Fig. 1`/`2`), multi-panel simulation contour suites, and wide gait filmstrips (`7.16 in` / `180 mm` text width).
- **Float Specifier Discipline**:
  - Top-of-page placement (`[t]` / `[!t]` / `[t!]`) is the dominant Q1/Q2 norm (single top specifiers represent `69` explicit float placements vs. `84` `<default>`). Avoid overusing `[H]` (`float` package hard-pinning) unless strictly required near short subsections, as `[H]` creates large half-empty page gaps.
  - Note: in two-column LaTeX, `\begin{figure*}[t]` always places at the top of the *next* page—plan figure placement 1–2 paragraphs earlier in `.tex` source if needed.
- **Image File Formats**:
  - Measured across 27 real `.tex` trees: `.png` (`141`), `.pdf` (`131`), `.jpg` (`31`), `<no_ext>` (`18`), `.eps` (`14`).
  - **Best-Practice Rule**: Export all line plots, architecture block diagrams, and Matplotlib/TikZ graphics as **vector `.pdf`** (or `.eps` if legacy publisher requires); export 3D Abaqus/MuJoCo renders and hardware photos as **lossless high-res `.png`** (`>= 1600 px` wide for `figure*`, `>= 1050 px` for `figure`), reserving `.jpg` only for multi-photo filmstrips when `.png` exceeds publisher file-size caps.
- **Multi-Panel Method (`subcaption` vs. Pre-Composed Grid)**:
  - **12/27** real papers pre-compose `(a)(b)(c)` directly inside one Matplotlib/vector `.pdf` or high-DPI grid (eliminates alignment drift and subcaption spacing bugs); **9/27** use `\usepackage{subcaption}` + `\begin{subfigure}`; **4/27** legacy papers use `\usepackage{subfigure}` (NEVER mix `subfigure` and `subcaption` in the same preamble—hard compile clash).

---

## 2. Print-Width PPI, Typography & Colorblind Standards

| Parameter | Target Floor | Why / Verification |
| :--- | :--- | :--- |
| **Effective Print PPI** | `>= 300 PPI` (`>= 600 PPI` for line-art raster) | Compute `pixel_width / print_width_inches`. A `1600 px` Abaqus/MuJoCo render spans `7.16 in` at `223 PPI` (acceptable `WARN` for photo/3D render; `100% PASS` at single-column `3.5 in = 457 PPI` or `2400 px` for `figure*`). Anything `< 200 PPI` blurs in print (`FAIL`). |
| **Post-Reduction Font Size** | `>= 7–8 pt` (`~9–10 pt` axis titles, `>= 7 pt` ticks/legend) | Match final rendered figure text size closely to `8–9 pt` caption font. Test by compiling PDF and viewing at `100%` zoom. |
| **Color & Line Redundancy** | Colorblind-safe palette + distinct dash/marker | Use Okabe–Ito (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`) or Wong palette, and always pair line colors with distinct line styles (`-`, `--`, `-.`, `:`) and markers for grayscale print readability. |
| **Whitespace & Margins** | Zero outer scanner whitespace (`bbox_inches='tight', pad_inches=0.03`) | Keep uniform inner panel spacing and flush-aligned axis spines across multi-panel columns. |

---

## 3. Clean Copy-Ready LaTeX Insertion Patterns

### A. Single-Column Two-Row Plot (`\begin{figure}[t]`)
```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{figures/fig5_slip_and_torque.pdf}
  \caption{Lateral velocity tracking residual and rear-foot torque saturation on the 12 deg holdout snow slope (mean $\pm$ std, $n = 5$ runs, 200 Hz control loop).}
  \label{fig:slip_torque}
\end{figure}
```

### B. Double-Column A/B Simulation Pair (`\begin{figure*}[t]` + `subcaption`)
```latex
\begin{figure*}[t]
  \centering
  \begin{subfigure}[t]{0.485\textwidth}
    \centering
    \includegraphics[width=\linewidth]{figures/mj_02_go2_8deg_soft_capOFF.png}
    \caption{Shin capsules disabled (`capOFF`, $t = \SI{1.50}{\second}$, pitch $\SI{9.70}{\degree}$).}
    \label{fig:ab_capoff}
  \end{subfigure}\hfill
  \begin{subfigure}[t]{0.485\textwidth}
    \centering
    \includegraphics[width=\linewidth]{figures/mj_03_go2_8deg_soft_capON.png}
    \caption{Continuous shin projection enabled (`capON`, $t = \SI{1.50}{\second}$, pitch $\SI{1.73}{\degree}$).}
    \label{fig:ab_capon}
  \end{subfigure}
  \caption{Locked-camera offscreen renders on 8 deg soft snow (`PRESET_ZHU2025_V2`, $dx = \SI{4}{\milli\meter}$ solver grid, visualization-only $3\times$ bilinear surface smoothing).}
  \label{fig:shin_ablation}
\end{figure*}
```

> **Critical LaTeX Guardrail**: Never type `Figure~\ref{fig:1}.` inside `\caption{...}`—LaTeX already prepends `Fig. 1:` or `Figure 1.` automatically, and manual prefixing prints `Figure 1. Figure 1.`.

---

## 4. Word (`.docx`) Insertion & PDF Export Guardrails

1. **Insert Clean High-Res Assets & Lock Aspect Ratio**: Insert `>= 300 DPI` PNG (or high-res EMF/PDF-rendered PNG at `600–720 DPI`) scaled cleanly to printable page width (`~15.5–16.5 cm` full-width or `~7.8 cm` side-by-side via borderless two-column table); check `Lock Aspect Ratio` in XML/properties.
2. **Prevent Word Default `200 PPI` PDF Export Downsampling**: Office Word often compresses embedded images down to `200 PPI` on `Save As PDF` unless high-fidelity export (`Never compress images`) or post-export lossless image restoration in PDF is verified. Always inspect exported PDF effective image PPI before submission!
3. **Table-Free vs. Caption-Binding Pagination**: Keep image paragraph marked `keep_with_next = True` so an image never splits onto the preceding page while its caption floats alone onto the next page.
4. **Chinese Tier-1 Bilingual Captions**: For 《机械工程学报》《机器人》《自动化学报》《农业机械学报》, place centered bold/regular caption **below** the figure followed immediately by its parallel English caption (`图 X ...` / `Fig. X ...`).
