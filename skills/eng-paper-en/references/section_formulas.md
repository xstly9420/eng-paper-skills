# Section-by-Section Formulas, Phrase Banks & Rewrites (`eng-paper-en`)

Grounded in 63 English domain papers across quadruped robotics, wheel-legged active suspension, and snow/deformable terramechanics.

---

## 1. Title & Abstract (01–02)

- **Title Formulas**:
  - `EN-Robotics` (median 11 words): `<Acronym>: <Method> for <Robot> on <Terrain>` or `<Task> via <Method>`.
  - `EN-Mechanics` (median 10 words, 87.5% no colon): `The influence of <Microstructure/Param> on <Property> of <Material>`.
- **Abstract 5-Move Flow** (`EN-Robotics` ~178 words / 8 sents; `EN-Mechanics` ~218 words / 10 sents):
  1. **Context**: Operational terrain or dynamic bottleneck (1–2 sents).
  2. **Gap**: Why rigid-contact or standard testing fails (1 sent).
  3. **Method**: Named framework + core mathematical/physical mechanism (2–3 sents).
  4. **Quantified Validation**: Platform/sample size + concrete gain (1–2 sents; no `[1]` or `Fig. 1`).
  5. **Scope/Value**: Generalizability boundary (0–1 sent).

### Before vs. After Abstract Rewrite
- **Weak (AI fluff + vague)**: *"In recent years, quadruped robots have gained significant attention. However, walking on snow is very challenging. In this paper, we delve into a novel MPC method and conduct simulations. The results show that our method achieves better performance."*
- **Strong (Top-journal precision)**: *"Legged locomotion on sloped compacted snow suffers from unmodeled plastic sinkage and directional slip. Existing rigid-contact model predictive controllers overestimate tangential traction on deformable snowpacks. We formulate a spherical-foot viscoplastic contact law integrated into a convex whole-body MPC framework. Across 24 simulated trials up to 15 deg, the controller reduces lateral velocity tracking RMSE by 34.2% relative to nominal rigid MPC, while flat-snow hardware tests confirm stable static load sharing."*

---

## 2. Keywords & Introduction (03–04)

- **Keywords**: 5 terms spanning `(1) platform/medium`, `(2) core method`, `(3) coupling physics`, `(4) objective`—include >=2 terms absent verbatim from the title.
- **Introduction (4 Paragraphs)**:
  1. Motivation on off-road/deformable terrain.
  2. Taxonomy of prior methods grouped by approach (not author-by-author), ending each group with its structural failure mode.
  3. Gap pivot + proposed framework.
  4. Contributions (`EN-Robotics` 17% bulleted; `EN-Mechanics` 0% bulleted, continuous closing paragraph).
- **Standalone `Related Work`**: 25.5% in `EN-Robotics` (when bridging two large fields), 0% in `EN-Mechanics`.

### High-Frequency Introduction & Gap Phrases
- **Taxonomy**: *"Existing strategies fall broadly into three categories: rigid-contact optimization [1–4], discrete-element micromechanics [5–7], and data-driven policy adaptation [8–10]."*
- **Limitation Pivot**: *"However, rigid-contact formulations neglect irreversible compaction sinkage, whereas DEM models incur prohibitive online compute costs for real-time control."*
- **Gap Framing**: *"To bridge the gap between offline terramechanical fidelity and real-time whole-body control, this work integrates..."*

---

## 3. Modeling, Setup & Results (05–07)

- **Modeling (05)**: Place a **System Architecture / Signal-Flow Diagram** first, walk through the Input-Processing-Output (I-P-O) chain, lock coordinate frames `{W}`, `{B}`, `{C}` and simplifications, then write equations and solver parameters.
- **Setup (06)**: State simulator versions, CPU/GPU, and sensor rates **once**. Separate fitting/calibration trials from holdout test trials in a Test Matrix table. Pair 1 classical baseline + 1 SOTA + 1–2 ablations (`w/o Slip Comp.`).
- **Results (07)**: Open every paragraph with the finding, put `(Fig. X)` at the end, split multi-condition results into 4–6-sentence mechanism-driven paragraphs, and point to `Table X` for full numbers instead of narrating cells.

### Results & Modeling Phrase Bank
- **I-P-O Chain**: *"At each 200 Hz control tick, state estimation fuses IMU kinematics and leg odometry into body twist $\hat{v}_B$, which feeds the convex QP to yield desired ground reaction forces $f_i^*$ mapped to joint torques via Jacobian transpose."*
- **Conclusion-First Opener**: *"Incorporating slip-bias preintegration cuts pitch drift by 41% across 30 m loose-snow traverses (Fig. 6)."*
- **Cross-Corroborated Anomaly**: *"At 14 deg slope, tracking RMSE rises from 0.04 m/s to 0.11 m/s (Table II), coinciding with rear-foot slip ratios exceeding 0.35 and instantaneous sinkage spikes (Fig. 9b)."*

---

## 4. Discussion, Conclusion & References (08–11)

- **Discussion (08)** (standalone in 50% `EN-Mechanics`, 27.7% `EN-Robotics`): (1) Physical mechanism (*why* curves diverge), (2) Parameter sensitivity & scale effects, (3) Comparison with prior studies, (4) Bounded limitations.
- **Conclusion (09)** (150–250 words): Never copy Abstract text. Recap problem (1 sent) -> 2–3 verified physical rules & headline metrics -> 1-sent future work tied to Limitations.
- **Declarations (10)**: Funding, `CRediT`, competing interests, `Data/Code availability`, Appendix for long proofs.
- **References (11)**: `EN-Robotics` **25–42 refs** (~40% last 5 yrs); `EN-Mechanics` **30–92 refs** (~25% last 5 yrs, recalling foundational Bekker/Bowden classics).

### Discussion & Limitation Phrase Bank
- **Scale Caveat**: *"Because bevameter plates impose quasi-static planar compression whereas a quadruped foot applies cyclic spherical indentation, the inverted stiffness parameters serve as initial bounds pending foot-specific calibration."*
- **Bounded Limitation**: *"Two scope boundaries remain: slope locomotion is validated in simulation while hardware trials are restricted to flat snow static stance, and onboard foot-force readings are uncalibrated estimates rather than 3D ground truth."*
