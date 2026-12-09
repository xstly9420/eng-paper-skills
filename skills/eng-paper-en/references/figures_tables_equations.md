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
- **Selection, Capture & Layout Synergy**: For figure curation, Abaqus/MuJoCo/hardware capture, print-width PPI checks, and the 57-paper bilingual visual casebook, invoke `eng-paper-figures` ([SKILL.md](../../eng-paper-figures/SKILL.md)).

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

---

## 5. Figure-to-Prose Four-Step Interpretation

Never stop at *"Fig. X shows..."*. For every plot, diagram, or test image, construct the immediately following prose across four explicit moves:
1. **Primary Finding & Panel Locator**: Open with what changed or what the architecture connects, placing `(Fig. Xa)` or `(Fig. X)` cleanly.
2. **Curve Regime & Feature Anchoring**: Pinpoint exact thresholds—peak amplitude, settling time, inflection depth, transition band, or failure regime—rather than waving at "overall better curves."
3. **Companion-Channel Corroboration**: Link observations across synchronized panels on the same time/depth axis before asserting mechanisms.
4. **Mechanism or Validity Boundary**: State the physical cause when controlled evidence confirms it, or keep it as an explicit boundary/hypothesis when internal micro-states were not measured.

| Visual Type | Worked Post-Figure Prose Blueprint |
| :--- | :--- |
| **Quadruped Slip / Gait Traces** | *"Slip-compensated MPC reduces peak lateral drift from 0.28 m/s to 0.16 m/s over the 12 deg holdout traverse (Fig. 6a). Between $t = 2.1$ s and $2.6$ s, rear-foot slip climbs past 0.32 just as actuator torque reaches saturation (Fig. 6b–c), limiting further yaw recovery above 15 deg."* |
| **Suspension Time / Frequency** | *"Active skyhook damping attenuates sprung-mass heave resonance at 1.8 Hz by 6.4 dB relative to passive springs (Fig. 5a), while dynamic rattle space peaks at 21.5 mm within the 25 mm hard stop (Fig. 5b)."* |
| **Snow Load–Penetration / Shear** | *"Normal contact stress rises nearly linearly with dynamic sinkage up to 18 mm before entering a hardening plateau (Fig. 4a). With fitted parameters frozen, predicted shear underestimates peak drag at high densities on holdout runs (Fig. 4b), bounding applicability below 450 kg/m$^3$."* |
| **Control / Signal Architecture** | *"As traced in Fig. 2, body IMU velocity and leg kinematics feed the slip observer (200 Hz) to update friction-cone bounds before QP torque allocation maps optimal contact forces via Jacobian transpose (Eq. 8)."* |
