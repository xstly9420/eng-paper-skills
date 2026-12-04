# English Venue Profiles (`EN-Robotics` vs. `EN-Mechanics`)

Empirical baselines calibrated on **111 English domain-matched papers** (2010–2026):
- **`EN-Robotics` (n=73)**: Quadruped locomotion, state estimation, MPC/RL control, wheel-legged platforms, and active suspension.
- **`EN-Mechanics` (n=38)**: Snow compaction, bevameter/cone penetration, shear/friction testing, and deformable terramechanics.

---

## 1. Quantitative Baselines (Median & IQR)

| Metric | `EN-Robotics` (n=73) | `EN-Mechanics` (n=38) |
| :--- | :--- | :--- |
| **Title Length** | **11 words** (IQR 9–13; range 6–18) | **11 words** (IQR 7.8–12; range 5–21) |
| **Colon Subtitle Rate** | **28.8%** (popular for named controllers) | **7.9%** (causal noun phrases dominate) |
| **Abstract Length** | **175 words** (IQR 154–200) | **213.5 words** (IQR 188–264) |
| **Abstract Sentences** | **8 sentences** (IQR 7–8) | **9 sentences** (IQR 8–11.8) |
| **Numeric Metrics in Abstract** | 25.0% (aim >=50% for top venues) | **37.5%** (sample size + error upfront) |
| **Standalone `Related Work`** | **34.2%** (used when bridging fields) | **13.2%** (usually integrated into Intro) |
| **Bulleted Contributions in Intro** | **12.3%** (common in ICRA/IROS/arXiv) | **0.0%** (continuous closing paragraph) |
| **Standalone `Discussion`** | **26.0%** (system analysis & limits) | **39.5%** (standard for physical mechanisms) |
| **Page Count** | **13 pages** (IQR 10–19; conf 6–8p) | **14 pages** (IQR 10–19) |
| **Figures / Tables (Median)** | **10 figs / 3 tables** | **12 figs / 2.5 tables** |
| **Multi-Panel `(a)(b)` Figures** | **80.6%** | **71.1%** |
| **Figure Caption Length** | **19 words** (IQR 12–33) | **24 words** (IQR 18–33.5) |
| **Numbered Equations** | **28 eqs** (IQR 15–48) | **11 eqs** (IQR 5.8–22.8) |
| **Intro Citation Share** | **56.1%** of all body citations | **48.3%** of all body citations |
| **Code / Video Link Rate** | **44.4%** | **23.7%** |
| **References Count** | **31 refs** (IQR 24–40.8) | **38 refs** (IQR 21.2–65.8) |
| **Recent 5-Year Share (2021–2026)** | **39.7%** (IQR 25.5–51.6%) | **27.3%** (foundational Bekker/snow recall) |

---

## 2. Formatting & Template Conventions

### `EN-Robotics` (IEEE T-RO / RA-L / ICRA / IROS / MDPI)
- **LaTeX Class**: `\documentclass[journal]{IEEEtran}` or `ieeeconf` (`letterpaper, 10pt, conference`).
- **Bibliography**: `\usepackage{cite}` with `IEEEtran.bst` (`[1]` sequential numbering). Do **not** mix `natbib` into standard `IEEEtran` unless explicitly configured.
- **Page Budget Warning**: IEEE RA-L (6+2 pages) and most IEEE conferences count the bibliography inside the strict page limit.

### `EN-Mechanics` (Cold Regions Sci. Technol. / J. Terramechanics / The Cryosphere)
- **LaTeX Class**: `elsarticle.cls` (Elsevier) or `copernicus.cls` (The Cryosphere).
- **Bibliography**: Primarily **Author-Year** (`natbib` `\citep{Bekker1969}`, `\citet{Mahonen2024}`); MDPI/Springer mechanics journals use numbered `[1]`. Always check the target journal's `Guide for Authors`.
- **Mandatory Front/Back Matter**: **Highlights** (3–5 bullets, max 85 chars each), `CRediT authorship contribution statement`, `Declaration of competing interest`, `Data availability`.
