# Figures, Tables & Equations Craft Guide (`eng-paper-en`)

Empirical micro-craft rules derived from **295 English domain-matched papers** (`EN-Robotics` n=237, `EN-Mechanics` n=58).

---

## 1. Figures & Multi-Panel Design

- **Empirical Baselines**:
  - Multi-panel `(a)/(b)/(c)` figures appear in **78.0%** of `EN-Robotics` papers and **77.6%** of `EN-Mechanics` papers.
  - Median caption length is **25.8 words** in `EN-Robotics` and **26.0 words** (IQR 19.5–55) in `EN-Mechanics`.
- **Self-Contained Caption Formula**:
  `[What is shown] + [Operating condition / terrain / sample] + [Curve/marker legend or statistical window (mean ± std, n)]`
  - **Too terse (avoid)**: `Fig. 4. Tracking error results.`
  - **Self-contained**: `Fig. 4. Lateral velocity tracking error on 12 deg compacted snow (mean ± std over 5 trials, 200 Hz control loop) comparing rigid MPC, w/o slip compensation, and RK-MPC.`
- **Cross-Reference Discipline**:
  - Every figure and table with a caption must be cited at least once in body prose—and every `(Fig. X)` or `Table Y` callout must match a real caption.
  - State the figure's purpose when introducing it, then refer to the supporting sub-panels precisely (`Fig. 4b`).

---

## 2. Tables: Parameters vs. Comparisons

- **Median Count**: **3 tables** (`EN-Robotics`) and **2 tables** (`EN-Mechanics`).
- **Two Standard Table Roles**:
  1. **Setup / Parameter Matrix**: Robot mass/inertia, snow density ($\mathrm{kg/m^3}$), temperature ($^\circ\mathrm{C}$), fitted vs. holdout trial IDs.
  2. **Multi-Baseline Metrics Table**: Put metrics and units in columns, and baselines and variants in rows. State whether higher or lower values are desirable. Include the available spread measures with their definition and sample count. Emphasize a best result only when the venue allows and the metrics are comparable.
- **Formatting**: Booktabs style (`\toprule`, `\midrule`, `\bottomrule`); no vertical grid lines; keep numbers aligned and rounded consistently.

---

## 3. Equations & Solver Reporting

- **Empirical Density**: `EN-Robotics` uses a median of **24.5 numbered equations** (IQR 12–39) vs. **14 numbered equations** (IQR 7.5–28) in `EN-Mechanics`.
- **Notation Hygiene**:
  - Only number equations that are referenced in prose or represent primary laws/QP objectives.
  - If symbol count exceeds ~25, include a compact Nomenclature table (`6.9%–7.9%` of papers do so) or group frame conventions upfront.
  - Immediately after any optimization or contact law, report physical units and solver settings (QP solver, time step $\Delta t$, convergence tolerance).

---

## 4. Code & Video Availability

- In the historical sample, **46.6%** of robotics papers and **22.4%** of mechanics papers supply a code or video link. Use the target venue's permitted location and preserve anonymity where required. A video can illustrate a motion sequence. Claims about frequency, accuracy or success rates need their own evidence.
