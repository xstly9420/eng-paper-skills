# Figure Selection & Visual Budget Strategy

Empirical baseline across **27 real arXiv robotics/mechanics papers**: median **9 figures/paper** (`IQR 7–10.5`, range `4–23`; `66.8%` single-column, `33.2%` two-column `figure*`); Chinese Tier-1 engineering journals: median **13 figures/paper** (`21.4%` multi-panel). Every slot in this budget must earn its page space.

---

## 1. Decide: Standalone Figure vs. Subpanel vs. Table vs. Supplement

| What You Want to Communicate | Best Carrier | Why / Rule |
| :--- | :--- | :--- |
| Physical pipeline, closed-loop I-P-O chain, or key visual hook | **Standalone `figure*` (Fig. 1 or Fig. 2)** | Orients readers before equations or simulation runs; `77.8%` (21/27) of papers span two columns for architecture/hero figures. |
| Causal evolution across 2–4 phases or baseline vs. proposed pairs | **Multi-panel figure `(a)(b)(c)`** | Keeps shared time axis, shared colorbar, or identical camera view side-by-side so differences jump out without flipping pages. |
| Exact multi-metric numbers across >= 4 test conditions (mean ± std, solve time) | **Table (Booktabs 3-line)** | Bar charts waste space for dense numeric comparisons; keep exact values in tables and put regime trends in plots. |
| Single non-significant scalar run or 12+ repetitive sensitivity curves | **Supplement / omit** | Keep at most 1–2 representative waveforms in main text; move exhaustive per-trial plots to supplementary material. |

---

## 2. Five Core Engineering Figure Archetypes (Ordered by Manuscript Flow)

1. **Archetype A — Problem Hook / Field Rig / Model Architecture (`Fig. 1`–`Fig. 2`)**:
   - Combine physical setup + free-body coordinate frames + I-P-O signal loop.
   - Example: Left panel `(a)` shows wheel/spherical-foot geometry, `{W}/{B}/{C}` frames, permanent groove behind, height sample `delta` & frontal bulldozing `F_p` ahead; right panel `(b)` maps state inputs -> constitutive/observer block -> actuator torque outputs cleanly along a central axis.
2. **Archetype B — Mesh, Boundary Conditions & Calibration Proof (`Fig. 2`–`Fig. 3`)**:
   - For FEA/CEL/DEM: show the initial unloaded mesh frame (`Frame 0`, highlighting local refinement zone e.g. `4 mm` Eulerian core) beside calibration vs. holdout curve fit.
   - **Constitutive Scatter-vs.-Curve Discipline**: Plot raw experimental measurements as discrete markers (with dispersion/error bars) and constitutive/FEM/CEL predictions as continuous lines, keeping fitted vs. holdout splits visually distinct.
3. **Archetype C — Subsurface Mechanics & Spatial Simulation Visuals (`Fig. 4`–`Fig. 5`)**:
   - Pair orthogonal views (`Y=0` longitudinal/vertical cross-section showing subsurface hardening pressure bulb `PEEQ`) with a 3D oblique surface view revealing lateral extruded berm and bow wave—filtering out empty ambient air cells (`EVF >= 0.50`).
4. **Archetype D — Multi-Channel Quantitative Comparison & Trade-Off Plots (`Fig. 5`–`Fig. 8`)**:
   - Synchronized time-series sharing identical `t` axis (e.g., `(a)` pitch/roll or body acceleration vs. `(b)` foot slip/suspension rattle space vs. `(c)` torque saturation), Pareto/sweep trade-offs, or bar/box summaries (`n`, mean ± SD).
   - **Three-Stage Active Suspension Visual Progression** (from *Machines*, *IEEE TVT*, *VSD*, *IEEE T-IE* Q1/Q2 studies): `(1) Pareto trade-off front or 3D weight-scheduling surface with numbered markers` -> `(2) Frequency-domain PSD/Bode by excitation band` -> `(3) Synchronized time-domain bump response pairing comfort acceleration with rattle-space / dynamic tire-load limits` (plus real-time solver latency histogram when claiming preview MPC).
   - **Constraint-Envelope & Feasibility Overlays**: Whenever claiming constrained RL, RMPC, or anti-roll/delay-compensated suspension, overlay physical limits (torque saturation, bump-stop, tire lift-off, actuator dead-zone, or time-delay stability boundary) as shaded bands or dashed thresholds on companion subplots.
   - See the **57-source bilingual visual casebook (43 EN Q1/Q2 + 14 ZH Tier-1)** in [figure_text_synergy_and_examples.md](figure_text_synergy_and_examples.md) for domain-specific examples.
5. **Archetype E — Hardware Filmstrips, A/B Contact Ablations & Failure Cases (`Fig. 7`–`Fig. 10`)**:
   - Pair A/B failure-vs-recovery snapshots at the *exact same timestamp* (e.g., `capOFF` shin interpenetration & pitch collapse at `t = 1.50 s` vs. `capON` continuous shin-rut stabilization at `t = 1.50 s`) or a chronological horizontal filmstrip (`Δt` stamped) paired with logged tracking curves.

---

## 3. Selecting Key Frames & States (What Frame Counts as Evidence)

Never pick an arbitrary "nice-looking" screenshot. Select frames anchored to physical events logged in the companion plot:

| Stage / Phenomenon | Exact Frame to Capture | Companion Curve Anchor |
| :--- | :--- | :--- |
| **Mesh & contact setup** | `Frame 0` (`t = 0 s`, unloaded) | Document grid size `dx`, refined core dimensions, and Eulerian/rigid-body contact boundaries. |
| **Stage 1 peak indentation / impact** | Peak normal load or max penetration (`z = z_max`) | Captures the subsurface `PEEQ` / hydrostatic pressure bulb at peak reaction before unloading. |
| **Stage 2 steady drag / steady gait** | Steady-state drag stroke (`x = x_ss`) or mid-stance contact | Reveals steady-state bow-wave pileup, lateral berm, and trailing permanent rut behind the foot/wheel. |
| **Ablation A/B failure vs. fix** | Identical time `t*` where baseline diverges | Example: `t = 1.50 s` when `capOFF` sinks into knee-tunnel interpenetration while `capON` maintains posture. |
| **Dynamic traversal sequence** | 4–6 frames spanning entry -> peak obstacle -> recovery | Stamp exact elapsed time (`t = 0.0, 0.4, 0.8, 1.2 s`) or cycle phase (`touch-down`, `mid-stance`, `lift-off`). |

---

## 4. Figure Selection Pre-Check (Cut or Merge Before Plotting)

- Does removing this figure break an argument link? If no -> merge into another figure or cut.
- Are two subpanels showing essentially the same monotonic rank ordering without adding a new channel/viewpoint? If yes -> keep one plot and summarize secondary condition numbers in a table.
- Does an A/B qualitative snapshot stand alone without a logged trace? Always anchor qualitative captures to quantitative numbers (`z`, `pitch`, `F_x`, `slip`) in the paired curve/table and caption.
