# Pre-Submission Checklist & R1 Revision Protocol (`eng-paper-en`)

Derived from empirical peer-review diagnostics (where figure/table clarity and axis/unit hygiene accounted for the majority of reviewer edits, followed by modeling assumptions, scope/limitations, and baseline fairness).

---

## 1. Robotics & Control (`EN-Robotics`)

| Likely Reviewer Objection | Preemptive Fix in Manuscript |
| :--- | :--- |
| **"Figures/legends/units are hard to read or inconsistent."** | Verify every axis has physical symbol + SI unit, readable font size at column width, self-contained caption, and 100% prose-caption match. |
| **"Is the MPC / WBC real-time feasible on onboard compute?"** | Report mean, p95, and max solver wall-clock time (ms) alongside CPU specs and control loop frequency (e.g., 200–500 Hz) in Setup/Results. |
| **"Baseline comparison looks unfair or untuned."** | State explicitly how baseline gains/weights were tuned, and include an ablation removing only your novel module (`28.0%` baseline in robotics). |
| **"Simulation pass does not prove hardware deployability."** | Bound conclusions honestly: separate simulated slope/disturbance trials from hardware flat-ground trials; include explicit Limitations (`70.3%` baseline). |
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

## 3. R1 Revision & Point-by-Point Rebuttal Protocol

When revising a manuscript after peer review, enforce this four-step response discipline:
1. **Quote Verbatim & Classify**: Copy each reviewer comment verbatim and tag as `Major (Method/Experiment)`, `Minor (Clarity/Figure)`, or `Out-of-Scope`.
2. **Action-First Reply**: Open every reply with the exact decision (`We agree and have revised...` or `We appreciate this suggestion; within the scope of this study...`) before explaining details.
3. **Traceable Anchor**: Bind every modification to an exact manuscript location (`Section III-B, p. 5, Fig. 4b, Table II`) and quote the revised excerpt.
4. **Never Overclaim in Rebuttal**: Do not promise new hardware experiments you cannot run; instead, bound the claim cleanly in Limitations and offer sensitivity analysis on existing data.

---

## 4. Automated Integrity Gate

- [ ] Every claim in `templates/claim_evidence_matrix.md` maps to a concrete Figure, Table, or Equation.
- [ ] `python scripts/audit_en.py <main.tex> --venue <track>` passes with **0 `FAIL`** items (multi-file `\input{}` and external `.bib` are resolved automatically).
