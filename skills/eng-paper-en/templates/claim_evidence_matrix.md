# Claim-Evidence Matrix (Gate 2 Template)

Fill this table before drafting Section III–V. Every scientific claim in the Abstract, Introduction, and Conclusion must trace to at least one concrete Figure, Table, or Equation.

| Claim ID | Scientific / Engineering Claim | Supporting Fig / Table / Eq | Data Source (`Sim` / `Hardware` / `Analytical`) | Validation Scope (`Fitted` / `Holdout` / `Sim-Only`) |
| :--- | :--- | :--- | :--- | :--- |
| `C1` | *(Example)* Proposed contact-aware MPC reduces lateral velocity RMSE on 12 deg compacted snow by 34% vs. rigid MPC. | `Fig. 6`, `Table II`, `Eq. (14)` | `Sim` (MuJoCo deformable bed) | `Holdout` (`B2/B4/B6`, params frozen on `B1/B3/B5`) |
| `C2` | | | | |
| `C3` | | | | |
| `C4` | | | | |

## Boundary Self-Check
- [ ] Are fitted parameter sets frozen before holdout evaluation?
- [ ] Are uncalibrated onboard sensor readings labeled as estimates rather than 3D ground truth?
- [ ] Do Abstract and Conclusion claims stay strictly inside the Validation Scope column?
