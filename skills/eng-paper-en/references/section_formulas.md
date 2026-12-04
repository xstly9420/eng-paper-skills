# Section-by-Section Writing Formulas (01 Title -> 11 References)

Grounded in 63 English domain papers across quadruped robotics, wheel-legged active suspension, and snow/deformable terramechanics.

---

## 01 Title

- **`EN-Robotics` (median 11 words; IQR 10–13)**:
  - **Acronym + Colon + Scope** (27.7%): `<Acronym>: <Method> for <Robot> in/on <Condition>`
    - *Example*: `RK-MPC: Residual Koopman Model Predictive Control for Quadruped Locomotion in Offroad Environments`
    - *Example*: `LocoSusp: Learning Virtual Suspension for Stable Wheeled-Legged Mobile Platforms`
  - **Task + `via` + Method**: `Racing a Wheeled Quadruped: Active Load Transfer Mitigation via Model Predictive Control`
  - **Method + `for` + Target**: `Model Predictive Impedance Control and Gait Optimization for High-Speed Quadrupedal Locomotion`
- **`EN-Mechanics` (median 10 words; 87.5% no colon)**:
  - **Causal / Experimental Noun Phrase**: `The influence of <Microstructure/Param> on <Property> of <Material>` / `<Test Method> on <Medium>`
    - *Example*: `Bevameter pressure-sinkage testing on snow`
    - *Example*: `The influence of snow microstructure on the compressive mechanical properties of weak snowpack layers`

---

## 02 Abstract

- **Structure (`EN-Robotics`: ~178 words / 8 sents; `EN-Mechanics`: ~218 words / 10 sents)**:
  1. **Context (1–2 sents)**: Pinpoint the operational terrain or dynamic instability bottleneck.
  2. **Gap (1 sent)**: Explain why rigid-contact assumptions or conventional test procedures fail.
  3. **Approach (2–3 sents)**: Introduce the named framework and core mathematical/physical mechanism.
  4. **Quantitative Validation (1–2 sents)**: Report simulator/testbed/sample counts and concrete metric gains (`39%–54%` of domain abstracts include explicit numbers).
  5. **Significance (0–1 sent)**: State the resulting capability or generalizability boundary.
- **Forbidden inside Abstract**: Citation tags (`[1]`, `(Smith, 2022)`), figure/table callouts (`Fig. 1`), or undefined acronyms.

---

## 03 Keywords

- Include **5 terms** (4–6 range) covering:
  1. Platform or medium (`quadruped robot`, `compacted snow`)
  2. Core methodology (`model predictive control`, `coupled Eulerian-Lagrangian`)
  3. Coupling physics (`load-sinkage`, `slip mitigation`, `active suspension`)
  4. Validation or objective (`parameter inversion`, `whole-body control`)
- Ensure at least 2 keywords add retrieval terms not verbatim in the title (e.g., constitutive model abbreviations).

---

## 04 Introduction

- **4-Paragraph Inverted Pyramid**:
  1. **Motivation**: Engineering demand on deformable, slippery, or off-road terrains.
  2. **Taxonomy of Prior Work**: Group literature by methodology (e.g., rigid-contact optimization vs. data-driven RL vs. Bekker/DEM terramechanics), ending each group with its structural limitation.
  3. **Gap & Proposed Solution**: Sharp pivot (`However, existing frameworks fail to... To address this gap, we propose...`).
  4. **Contributions & Roadmap**:
     - `EN-Robotics` (17% use bulleted lists): 2–3 verifiable contributions + 1-sentence paper organization (often omitted in 6-page conferences).
     - `EN-Mechanics` (0% bulleted lists): Continuous closing paragraph stating objectives and experimental scope.
- **Standalone `II. Related Work`?**: Use only when bridging two distinct technical literatures (25.5% in `EN-Robotics`, 0% in `EN-Mechanics`).

---

## 05 Modeling, Control & Methodology

- **Modular Decomposition**: Split long methods into 2–4 clean sections:
  - *Control/Robotics*: `Preliminaries` (frames, rigid-body dynamics) -> `Contact/Residual Modeling` -> `Convex MPC / WBC Formulation`.
  - *Mechanics/Testing*: `Theory & Constitutive Model` -> `Area Descriptions, Apparatus & Material Properties`.
- **Mandatory Lead-In**: Place an overall **System Architecture / Signal-Flow Block Diagram** before heavy equations, walk through the Input-Processing-Output chain in one paragraph, and declare coordinate frames and assumptions upfront.

---

## 06 Simulation & Experimental Setup

1. **Single-Pass Platform Disclosure**: Simulator version, solver tolerances, hardware model, and sensor sampling rates appear here (and in table notes) only.
2. **Test Matrix Table**: Explicitly separate calibration/fitting sets from holdout validation sets across parameter gradients (slope, snow density, velocity, friction).
3. **Baselines & Ablations**: Pair at least 1 classical baseline (e.g., rigid-contact MPC), 1 recent SOTA method, and 1–2 ablations removing core modules (`w/o Slip Comp.`).
4. **Defined Metrics**: Write exact definitions for RMSE, CoT, relative sinkage error, and solve time (ms).

---

## 07 Results

- Lead every paragraph with the quantitative outcome; append `(Fig. X)` at sentence end.
- Use figures for trajectories, transient responses, and error distributions; use tables for full multi-baseline metrics with bolded winners and dispersion (`mean ± std`).
- Address anomalies directly via cross-channel corroboration (e.g., foot slip surge paired with IMU pitch drift).

---

## 08 Discussion

- **Standalone Rate**: 50.0% in `EN-Mechanics`, 27.7% in `EN-Robotics`. Include a dedicated `Discussion` whenever physical constitutive assumptions, scale effects, or cross-study discrepancies matter.
- **Four Analytical Moves**:
  1. **Physical Mechanism**: Explain *why* (grain rearrangement, strain-rate hardening, residual linearization bounds), not *what* the curve showed.
  2. **Sensitivity & Scale Effects**: Plate aspect ratio, spherical foot radius, temperature, loading rate.
  3. **Literature Dialogue**: Reconcile agreements and divergences with prior studies.
  4. **Bounded Limitations**: Uncalibrated sensors, unmodeled wet snow, compute-frequency ceilings, sim-only slopes.

---

## 09 Conclusion

- Keep concise (**150–250 words**). Do not copy background or method mechanics from the Abstract.
- **3-Step Closure**: (1) One-sentence scope recap -> (2) 2–3 verified physical rules and headline numbers -> (3) 1-sentence future work strictly tied to stated Limitations.

---

## 10 Acknowledgments, Declarations & Appendix

- Place funding grant numbers, `CRediT` roles, competing interests, and `Data/Code availability` between Conclusion and References.
- Move lengthy Jacobian derivations or Lyapunov proofs to `Appendix` so narrative flow stays crisp.

---

## 11 References

- **Target Counts**: `EN-Robotics` **25–42 refs** (median 31.5); `EN-Mechanics` **30–92 refs** (median 37).
- **Recency Mix**: **35%–55% from the last 5 years** (robotics leans higher ~40%; mechanics recalls ~75% older foundational works such as Bekker 1969, Bowden 1939).
- **Format Discipline**: IEEE `[1]` (verify conference page limits) vs. Elsevier/Copernicus Author-Year (`natbib`).
