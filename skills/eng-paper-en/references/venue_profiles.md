# English Venue Profiles (`EN-Robotics` vs. `EN-Mechanics`)

Empirical baselines calibrated on **192 English domain-matched papers** (2010–2026):
- **`EN-Robotics` (n=138)**: Quadruped locomotion, state estimation, MPC/RL control, wheel-legged platforms, and active suspension.
- **`EN-Mechanics` (n=54)**: Snow compaction, bevameter/cone penetration, shear/friction testing, and deformable terramechanics.

---

## 1. Quantitative Baselines (Median & IQR)

| Metric | `EN-Robotics` (n=138) | `EN-Mechanics` (n=54) |
| :--- | :--- | :--- |
| **Title Length** | **11 words** (IQR 9–12; range 5–18) | **11 words** (IQR 8–13; range 5–21) |
| **Colon Subtitle Rate** | **31.9%** (popular for named controllers) | **14.8%** (causal noun phrases dominate) |
| **Abstract Length** | **176 words** (IQR 152–200) | **202 words** (IQR 169–249) |
| **Abstract Sentences** | **8 sentences** (IQR 6–9) | **8.5 sentences** (IQR 7–11) |
| **Numeric Metrics in Abstract** | 28.6% (aim >=50% for top venues) | 25.0% (experimental papers lead higher) |
| **Standalone `Related Work`** | **42.8%** (common in robotics/control) | **11.1%** (integrated into Introduction) |
| **Standalone `Discussion`** | **20.3%** (often folded into Results/Limits) | **37.0%** (standard for physical mechanisms) |
| **Explicit `Limitations` Section/Para** | **69.3%** | **61.1%** |
| **Explicit `Ablation` / `Hardware` Rate** | **26.3%** ablation / **70.8%** hardware | **3.7%** ablation / **33.3%** physical rig |
| **Page Count** | **12 pages** (IQR 10–17; conf 6–8p) | **14 pages** (IQR 10–19) |
| **Figures / Tables (Median)** | **9 figs / 3 tables** | **11 figs / 2 tables** |
| **Multi-Panel `(a)(b)` Figures** | **77.4%** | **79.6%** |
| **Figure Caption Length** | **21.5 words** (IQR 13.5–36.5) | **27.5 words** (IQR 20–58.5) |
| **Numbered Equations** | **27 eqs** (IQR 16–49) | **13.5 eqs** (IQR 6.8–28) |
| **Intro Citation Share** | **56.1%** of all body citations | **48.3%** of all body citations |
| **Code / Video Link Rate** | **44.5%** | **20.4%** |
| **References Count** | **31 refs** (IQR 23.5–40.5) | **38 refs** (IQR 29.5–57.2) |
| **Recent 5-Year Share (2021–2026)** | **44.4%** (IQR 25.1–60.5%) | **27.3%** (foundational Bekker/snow recall) |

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
