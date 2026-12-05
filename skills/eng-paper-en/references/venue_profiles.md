# English Venue Profiles (`EN-Robotics` vs. `EN-Mechanics`)

Empirical baselines calibrated on **295 English domain-matched papers** (within the 310-paper domain corpus, 2010–2026):
- **`EN-Robotics` (n=237)**: Quadruped locomotion, state estimation, MPC/RL control, wheel-legged platforms, and active suspension.
- **`EN-Mechanics` (n=58)**: Snow compaction, bevameter/cone penetration, shear/friction testing, and deformable terramechanics.

---

## 1. Quantitative Baselines (Median & IQR)

| Metric | `EN-Robotics` (n=237) | `EN-Mechanics` (n=58) |
| :--- | :--- | :--- |
| **Title Length** | **10 words** (IQR 9–12; range 5–18) | **11 words** (IQR 8–13; range 5–21) |
| **Colon Subtitle Rate** | **35.4%** (popular for named controllers) | **15.5%** (causal noun phrases dominate) |
| **Abstract Length** | **175.5 words** (IQR 152–200) | **196.5 words** (IQR 160.8–245.2) |
| **Abstract Sentences** | **8 sentences** (IQR 7–9) | **8 sentences** (IQR 7–11) |
| **Numeric Metrics in Abstract** | 28.0% (aim >=50% for top venues) | 23.1% (experimental papers lead higher) |
| **Standalone `Related Work`** | **47.3%** (common in robotics/control) | **13.8%** (integrated into Introduction) |
| **Standalone `Discussion`** | **21.9%** (often folded into Results/Limits) | **34.5%** (standard for physical mechanisms) |
| **Explicit `Limitations` Section/Para** | **70.3%** | **58.6%** |
| **Explicit `Ablation` / `Hardware` Rate** | **28.0%** ablation / **75.0%** hardware | **6.9%** ablation / **36.2%** physical rig |
| **Page Count** | **11 pages** (IQR 9–14; conf 6–8p) | **14 pages** (IQR 10–18.2) |
| **Figures / Tables (Median)** | **8 figs / 3 tables** | **10.5 figs / 2 tables** |
| **Multi-Panel `(a)(b)` Figures** | **78.0%** | **77.6%** |
| **Figure Caption Length** | **25.8 words** (IQR 14.6–41) | **26.0 words** (IQR 19.5–55) |
| **Numbered Equations** | **24.5 eqs** (IQR 12–39) | **14 eqs** (IQR 7.5–28) |
| **Intro Citation Share** | **56.1%** of all body citations | **48.3%** of all body citations |
| **Code / Video Link Rate** | **46.6%** | **22.4%** |
| **References Count** | **31 refs** (IQR 24–42.8) | **38 refs** (IQR 27.8–56.2) |
| **Historical Recency Baseline (2021–2026)** | **47.1%** (IQR 27.3–66.3%) | **27.6%** (foundational Bekker/snow recall) |

---

## 2. Formatting & Template Conventions

Use the current venue template and submission stage. See [LaTeX workflow](latex_workflow.md) for class selection, and invoke companion skill **`eng-paper-formats`** (`publisher_matrix.md`, `ieee_guide.md`, `elsevier_copernicus_springer_mdpi.md`, `check_format.py --log --pdf`) for authoritative publisher declarations, abstract limits, blind anonymization, and compiled PDF/log verification.

### `EN-Robotics` (IEEE T-RO / RA-L / ICRA / IROS / MDPI)
- **LaTeX Class**: `\documentclass[journal]{IEEEtran}` or `ieeeconf` (`letterpaper, 10pt, conference`).
- **Bibliography**: `\usepackage{cite}` with `IEEEtran.bst` (`[1]` sequential numbering). Do **not** mix `natbib` into standard `IEEEtran` unless explicitly configured.
- **Page Budget Warning**: IEEE RA-L (6+2 pages) and most IEEE conferences count the bibliography inside the strict page limit.

### `EN-Mechanics` (Cold Regions Sci. Technol. / J. Terramechanics / The Cryosphere)
- **LaTeX Class**: `elsarticle.cls` (Elsevier) or `copernicus.cls` (The Cryosphere).
- **Bibliography**: Primarily **Author-Year** (`natbib` `\citep{Bekker1969}`, `\citet{Mahonen2024}`); MDPI/Springer mechanics journals use numbered `[1]`. Always check the target journal's `Guide for Authors`.
- **Possible Front/Back Matter (verify by venue):** **Highlights** (3–5 bullets, max 85 chars each), `CRediT authorship contribution statement`, `Declaration of competing interest`, `Data availability`.
