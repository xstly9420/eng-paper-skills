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

---

## 5. Language-Editing AI Disclosure Templates

Verify current journal/university policy before submission. AI tools never qualify for authorship, and confidential unpublished manuscripts or peer-review reports must not be sent to unauthorized external services. When AI assistance was used strictly for grammar or language polishing under full human author verification, keep disclosures factual and concise:

- **Elsevier (Mandatory statement placement per journal guide — e.g., before References)**:
  > *"Declaration of generative AI and AI-assisted technologies in the writing process: During the preparation of this work the authors used [Tool Name] in order to refine English grammar and readability. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article."*
- **IEEE / Springer Nature / MDPI**:
  > Acknowledge language/editing assistance in Acknowledgments or Methods only where required by current IEEE Publication Services / Springer Nature editorial policy; keep all technical analysis, equations, figures, and citations human-verified.
- **中文期刊与学位论文**：
  > 遵循目标期刊或研究生院最新学术诚信细则；仅作文字语法润色且经作者逐句核对实验数值、推导与参考文献后，按规定格式如实说明，严禁由 AI 生成未经核实的文献或实验结果。
