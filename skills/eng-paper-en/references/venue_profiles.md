# English Venue Profiles (`EN-Robotics` vs. `EN-Mechanics`)

Empirical baselines calibrated on **63 English domain-matched papers** (2010–2026):
- **`EN-Robotics` (n=47)**: Quadruped locomotion, state estimation, MPC/RL control, wheel-legged platforms, and active suspension.
- **`EN-Mechanics` (n=16)**: Snow compaction, bevameter/cone penetration, shear/friction testing, and deformable terramechanics.

---

## 1. Quantitative Baselines (Median & IQR)

| Metric | `EN-Robotics` (n=47) | `EN-Mechanics` (n=16) |
| :--- | :--- | :--- |
| **Title Length** | **11 words** (IQR 10–13; range 6–18) | **10 words** (IQR 8–11.8; range 5–16) |
| **Colon Subtitle Rate** | **27.7%** (popular for named controllers) | **12.5%** (causal noun phrases dominate) |
| **Abstract Length** | **177.5 words** (IQR 153–200) | **218 words** (IQR 192–288) |
| **Abstract Sentences** | **8 sentences** (IQR 7–8) | **10 sentences** (IQR 8–13) |
| **Numeric Metrics in Abstract** | 33.3% (aim >=50% for top venues) | **53.8%** (sample size + error upfront) |
| **Keywords Present / Count** | 57.4% (journal required; **5 terms**) | 62.5% (journal required; **5 terms**) |
| **Standalone `Related Work`** | **25.5%** (used when bridging multiple fields) | **0.0%** (integrated into Introduction) |
| **Bulleted Contributions in Intro** | **17.0%** (common in ICRA/IROS/arXiv) | **0.0%** (continuous closing paragraph) |
| **Standalone `Discussion`** | **27.7%** (system analysis & limits) | **50.0%** (standard for physical mechanisms) |
| **Page Count** | **14 pages** (IQR 11–19; conf 6–8p) | **14.5 pages** (IQR 10.5–19) |
| **Figures / Tables (Median)** | **10 figs / 3 tables** | **12 figs / 3 tables** |
| **References Count** | **31.5 refs** (IQR 24.8–41.2) | **37.0 refs** (IQR 30.2–92.0) |
| **Recent 5-Year Share (2021–2026)** | **39.9%** (IQR 25.4–56.0%) | **24.7%** (foundational Bekker/snow recall) |

---

## 2. Formatting & Template Conventions

### `EN-Robotics` (IEEE T-RO / RA-L / ICRA / IROS / MDPI)
- **LaTeX Class**: `\documentclass[journal]{IEEEtran}` or `ieeeconf` (`letterpaper, 10pt, conference`).
- **Bibliography**: `\usepackage{cite}` with `IEEEtran.bst` (`[1]` sequential numbering). Do **not** mix `natbib` into standard `IEEEtran` unless explicitly configured.
- **Page Budget Warning**: IEEE RA-L (6+2 pages) and most IEEE conferences count the bibliography inside the strict page limit.
- **Typical Section Skeleton**:
  - `I. Introduction` -> (`II. Related Work` optional) -> `II/III. Modeling & Control` -> `Experimental Validation` -> (`Discussion` optional) -> `Conclusion` -> `References`.

### `EN-Mechanics` (Cold Regions Sci. Technol. / J. Terramechanics / The Cryosphere)
- **LaTeX Class**: `elsarticle.cls` (Elsevier) or `copernicus.cls` (The Cryosphere).
- **Bibliography**: Primarily **Author-Year** (`natbib` `\citep{Bekker1969}`, `\citet{Mahonen2024}`); MDPI/Springer mechanics journals use numbered `[1]`. Always check the target journal's `Guide for Authors`.
- **Mandatory Front/Back Matter**:
  - **Highlights** (Elsevier): 3–5 bullet points, max 85 characters each.
  - **Back Matter**: `CRediT authorship contribution statement`, `Declaration of competing interest`, `Data availability`.
