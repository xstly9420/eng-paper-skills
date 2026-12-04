# Figures, Tables & Equations Craft Guide (`eng-paper-en`)

Empirical micro-craft rules derived from **111 English domain-matched papers** (`EN-Robotics` n=73, `EN-Mechanics` n=38).

---

## 1. Figures & Multi-Panel Design

- **Empirical Baselines**:
  - Multi-panel `(a)/(b)/(c)` figures appear in **80.6%** of `EN-Robotics` papers and **71.1%** of `EN-Mechanics` papers.
  - Median caption length is **19 words** in `EN-Robotics` and **24 words** (IQR 18–33.5) in `EN-Mechanics`.
- **Self-Contained Caption Formula**:
  `[What is shown] + [Operating condition / terrain / sample] + [Curve/marker legend or statistical window (mean ± std, n)]`
  - **Too terse (avoid)**: `Fig. 4. Tracking error results.`
  - **Self-contained**: `Fig. 4. Lateral velocity tracking error on 12 deg compacted snow (mean ± std over 5 trials, 200 Hz control loop) comparing rigid MPC, w/o slip compensation, and RK-MPC.`
- **Cross-Reference Discipline**:
  - Every figure and table with a caption must be cited at least once in body prose—and every `(Fig. X)` or `Table Y` callout must match a real caption.
  - Cite the overall figure on the first claim, then refer to sub-panels precisely (`Fig. 4b`).

---

## 2. Tables: Parameters vs. Comparisons

- **Median Count**: **3 tables** (`EN-Robotics`) and **2.5 tables** (`EN-Mechanics`).
- **Two Standard Table Roles**:
  1. **Setup / Parameter Matrix**: Robot mass/inertia, snow density ($\mathrm{kg/m^3}$), temperature ($^\circ\mathrm{C}$), fitted vs. holdout trial IDs.
  2. **Multi-Baseline Metrics Table**: Columns = metrics with units (`RMSE [m/s]`, `Solve Time [ms]`, `CoT [-]`); rows = baselines + ablations + proposed method. Bold the best result per column and include `mean ± std`.
- **Formatting**: Booktabs style (`\toprule`, `\midrule`, `\bottomrule`); no vertical grid lines; keep numbers aligned and rounded consistently.

---

## 3. Equations & Solver Reporting

- **Empirical Density**: `EN-Robotics` uses a median of **28 numbered equations** (IQR 15–48) vs. **11 numbered equations** (IQR 5.8–22.8) in `EN-Mechanics`.
- **Notation Hygiene**:
  - Only number equations that are referenced in prose or represent primary laws/QP objectives.
  - If symbol count exceeds ~25, include a compact Nomenclature table (`6.9%–7.9%` of papers do so) or group frame conventions upfront.
  - Immediately after any optimization or contact law, report physical units and solver settings (QP solver, time step $\Delta t$, convergence tolerance).

---

## 4. Code & Video Availability

- **44.4%** of recent `EN-Robotics` papers (and **23.7%** of `EN-Mechanics` papers) provide a repository or supplementary video link (`github.com` / project page). Place the link cleanly at the end of the Abstract or Introduction rather than burying it in Conclusion.
