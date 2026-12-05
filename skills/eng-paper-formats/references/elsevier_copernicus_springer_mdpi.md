# Elsevier, Copernicus, Springer Nature & MDPI Guide

---

## 1. Elsevier (`elsarticle.cls` — *Cold Regions Sci. Technol.*, *J. Terramechanics*)

- **Class Options**: `\documentclass[preprint,12pt,authoryear]{elsarticle}` (or numbered `number` if required by journal). Load `lineno` (`\linenumbers` after `\end{frontmatter}`) for peer review.
- **Mandatory Frontmatter**:
  - `title`, `author`, `ead`, `affiliation`, `abstract`, **`highlights`** (3–5 `\item` bullets, each **<= 85 characters including spaces** summarizing verified core findings — no generic fluff), and **`keyword`** (`\sep` separated).
- **Mandatory Backmatter Sections** (before `\bibliography{...}`):
  - `\section*{CRediT authorship contribution statement}`
  - `\section*{Declaration of competing interest}`
  - `\section*{Data availability}`
- **Bibliography**: `\bibliographystyle{elsarticle-harv}` with `\citep{...}` / `\citet{...}` for Author–Year journals.

---

## 2. Copernicus Publications (`copernicus.cls` — *The Cryosphere*)

- **Use Official Project Files**: Copernicus imposes strict class hooks (`\RunningAuthor`, `\RunningTitle`, `\correspondence`, `\authorcontributions`, `\competinginterests`). Adapt section source inside the official manuscript template rather than hand-coding the preamble.
- **Mandatory Statements**: `Code and data availability` (persistent repository/DOI upon publication — do not fabricate DOIs while drafting), `Author contributions`, `Competing interests`.
- **Units & Symbols**: SI units spaced or rendered with `siunitx`; multi-panel labels `(a)`, `(b)` referenced uniformly (`Fig. 3a`).

---

## 3. Springer Nature (`sn-jnl.cls`)

- **Class**: `\documentclass[sn-mathphys-num]{sn-jnl}` (numbered `[1]`) or `[sn-basic]` (Author–Year).
- **Abstract**: Unstructured 150–250 words summarizing purpose, methods, main metrics, and conclusions; `4–6` `\keywords`.
- **Required Backmatter**: `Declarations` covering `Funding`, `Conflict of interest / Competing interests`, `Data availability`, and `Author contribution`.

---

## 4. MDPI (`mdpi.cls` — *Machines*, *Sensors*, *Actuators*)

- **Abstract Hard Rule**: Single unstructured paragraph **<= 200 words** (no `[1]` citations inside Abstract).
- **Numbering & Citations**: Sequential `[1]` via MDPI's custom `.bst`; `\isPreprints{\vspace*{-\baselineskip}}{}` templates handle line numbers automatically.
- **Required End Sections**: `\authorcontributions{...}`, `\funding{...}`, `\dataavailability{...}`, `\conflictsofinterest{...}`.
- **Figures & Tables**: Centered `booktabs` tables (`\toprule`/`\midrule`/`\bottomrule`, no vertical rules); SI units consistently formatted across text, axes, and table headers.
