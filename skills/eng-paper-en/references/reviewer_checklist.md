# Pre-Submission Reviewer Objection Checklist (`eng-paper-en`)

Common reviewer critiques in robotics, control, active suspension, and snow/terramechanics—and preemptive fixes to build in before submission.

---

## 1. Robotics & Control (`EN-Robotics`)

| Likely Reviewer Objection | Preemptive Fix in Manuscript |
| :--- | :--- |
| **"Is the MPC / WBC real-time feasible on onboard compute?"** | Report mean, p95, and max solver wall-clock time (ms) alongside CPU specs and control loop frequency (e.g., 200–500 Hz) in Setup/Results. |
| **"Baseline comparison looks unfair or untuned."** | State explicitly how baseline gains/weights were tuned (grid search or author defaults), and include an ablation removing only your novel term. |
| **"Simulation pass does not prove hardware deployability."** | Bound conclusions honestly: separate simulated slope/disturbance trials from hardware flat-ground trials; disclose sim-to-real assumptions (actuator delay, friction mismatch). |
| **"State estimator relies on rigid contact; how does slip affect it?"** | Cross-corroborate drift against measured slip ratio or contact-event residuals; state failure thresholds transparently. |
| **"Reduced-order quarter-car / single-leg model ignores roll-pitch coupling."** | Explicitly restrict claims to vertical heave / load-transfer dynamics and note 3D full-body coupling in Discussion/Limitations. |

---

## 2. Snow & Terramechanics (`EN-Mechanics`)

| Likely Reviewer Objection | Preemptive Fix in Manuscript |
| :--- | :--- |
| **"Bevameter / cone / tire parameters don't transfer directly to robot feet."** | Explicitly separate plate/cone/tire calibration scales from spherical robot foot geometry; treat literature values strictly as order-of-magnitude priors. |
| **"Did you confuse residual footprint depth with peak dynamic sinkage?"** | Define and measure both separately; explain elastic/viscoelastic recovery between peak loading and post-pass imprint depth. |
| **"How can you separate basal shear from bulldozing resistance from total drag?"** | Do not split total drag into absolute shares unless independent sidewall/subsurface measurements exist; report coupled net resistance honestly. |
| **"Overfitting: same dataset used to tune and evaluate the constitutive law."** | Freeze constitutive parameters on fitting runs (`A1/A3/A5`) and evaluate prediction RMSE strictly on holdout runs (`A2/A4/A6`). |
| **"Snow temperature, density, and age strongly alter strength—what is your validity window?"** | Tabulate snow density ($\mathrm{kg/m^3}$), temperature ($^\circ\mathrm{C}$), grain type, and strain rate in Methods, and state thermal/moisture boundaries in Discussion. |

---

## 3. Formatting & Integrity Gate

- [ ] Every claim in `templates/claim_evidence_matrix.md` maps to a concrete Figure, Table, or Equation.
- [ ] `python scripts/audit_en.py <file> --venue <track>` passes with **0 `FAIL`** items.
- [ ] External `.bib` entries verified against actual DOIs/titles (no fabricated citations).
