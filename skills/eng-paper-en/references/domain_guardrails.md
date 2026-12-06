# Physical & Experimental Guardrails (`eng-paper-en`)

Domain-specific rules to prevent reviewer rejections in legged robotics, active suspension, and snow/deformable terramechanics.

---

## 1. Mandatory Engineering Explanation Order

Whenever presenting a controller, estimator, dynamic model, or test rig, follow this exact order:
1. **Physical Meaning**: What mechanical coupling or instability bottleneck is addressed?
2. **Input-Processing-Output (I-P-O) Chain**: Sensor inputs -> core estimator/constitutive law -> actuator torques or state outputs.
3. **Coordinate Frames & Symbols**: Declare world `{W}`, body `{B}`, and contact `{C}` frames and sign conventions upfront.
4. **Assumptions & Units**: State rigid-body, homogeneity, or quasi-static simplifications plus explicit SI units.
5. **Discrete Implementation**: Integration step, QP/MPC solver, mesh resolution, and convergence criteria.

---

## 2. Snow & Deformable Terramechanics Guardrails

1. **Scale Isolation (Plates / Tires / Skis != Spherical Robot Feet)**:
   - Parameters inverted from bevameter plates, cone penetrometers, automotive snow tires, or skis cannot be claimed as exact ground-truth calibration for a small spherical robot foot. State explicitly when prior values serve only as initial guesses or order-of-magnitude bounds pending spherical-foot calibration.
2. **Distinguish Three Contact Quantities**:
   - **Residual footprint depth** $\neq$ **instantaneous dynamic sinkage** $\neq$ **foot contact force**. Elastic/viscoelastic rebound and grain compaction separate peak sinkage from post-pass footprint depth.
3. **No Arbitrary Drag Decomposition**:
   - Total horizontal drag measured in tow/shear tests couples basal shear friction with frontal/lateral bulldozing resistance. Do not split total drag into absolute component shares without independent sidewall stress or sub-surface imaging measurements.
4. **Uncalibrated Onboard Force Estimates**:
   - Joint-current torque estimates or uncalibrated onboard foot-force sensors suffer from drivetrain friction and inertial coupling bias. Report them strictly as uncalibrated onboard estimates rather than 3D ground-truth contact forces.
5. **Fitted vs. Holdout Isolation**:
   - Freeze all calibrated model parameters on designated fitting trials (`A1/A3/A5`) before evaluating generalization error on holdout trials (`A2/A4/A6`). Never report "unseen test accuracy" using parameters tuned across the full dataset.
6. **Simulation vs. Hardware Boundary**:
   - If hardware trials cover only rigid reference surfaces and flat-snow static stance while sloped locomotion is evaluated in simulation, bound the Abstract, Results, and Conclusion explicitly to those respective scopes.

---

## 3. Wheel-Legged, Suspension & Dynamics Guardrails

1. **Reduced-Order Scope**:
   - Vertical quarter-car or single-leg reduced-order models validate heave ride comfort and vertical load-transfer suppression only; do not extrapolate them as full 6-DOF roll-pitch-yaw chassis dynamics.
2. **Numerical Consistency != Control Performance**:
   - Passing kinematic closure checks, interface connectivity, or Newton-Euler vs. multibody residual checks verifies implementation correctness—not suspension ride quality or slip rejection. Performance claims require disturbance-rejection metrics against baselines.
3. **Fixed State Ordering**:
   - Lock state vector ordering (e.g., $[x, \dot{x}, \theta, \dot{\theta}]^\top$) and positive directions at the start of Modeling so Jacobian signs and plots stay consistent.

---

## 4. Six-Question Pre-Submission Defense Checklist

Audit the manuscript against these six reviewer traps distilled from real submission revisions before freezing a draft:

| Reviewer Trap | Why Reviewers Challenge It | Mandatory Manuscript Fix |
| :--- | :--- | :--- |
| **1. Discrete pole near unit circle** (`\|z\| = 0.999788`) | Without sampling-period context, reviewers mistake slow integral decay for marginal stability. | Convert to continuous decay rate explicitly (e.g., $\operatorname{Re}(\lambda) \approx -0.21\text{ s}^{-1}$ at $\Delta t = 1\text{ ms}$, $\exp(-0.212 \times 10^{-3}) \approx 0.999788$). |
| **2. Weight touching optimizer bound** (e.g., `-2.0`) | Appears like arbitrary clipping unless the physical trade-off is named. | State what was relaxed (e.g., heave RMS `0.27 -> 0.92 mm < 1 mm`), what improved (`14.5%` lower control effort, `15/15` pass), and what instability the bound prevents. |
| **3. Band-limited excitation / single-bed variance** | Full-spectrum ISO road RMS or single DEM bed variance can contradict simplified runs. | Compute truncated-band elevation RMS (e.g., `~4.9 mm` on `[0.10, 2.00] m^-1`) or verify paired delta exceeds bed-to-bed scatter by >=1 order of magnitude. |
| **4. Tiny sim deltas under real sensor noise** | Reporting `0.0029 m/s^2` or `0.027 N` as practical superiority invites noise-floor criticism. | Acknowledge the small absolute magnitude candidly and anchor engineering separation to dominant channels (e.g., `14%–21%` copper-loss proxy & pass-rate stability). |
| **5. Cross-platform CPU timing comparison** | Mixing Windows vs. Ubuntu runtimes in one speedup column invalidates solver benchmarks. | Re-run all compared baselines and ablations on one locked OS/CPU/solver build before publishing speedup ratios. |
| **6. Script-generated clutter & overloaded tables** | Automated builders leak `.csv` filenames, `Diff.` tags, duplicate `Figure 1. Figure 1.`, or subjective caption asides (`<<100%`). | Split accuracy vs. timing tables cleanly, strip `.csv`/`Diff.`/subjective parentheticals, and run `audit_en.py` + `check_format.py` after every build. |
