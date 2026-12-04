# Empirical Rhetoric Phrasebook & LaTeX Stack (v5 Corpus Calibration)

Empirically derived from **283 English abstracts**, **130 full-text engineering papers**, and **27 real arXiv `.tex` source trees** (from the 310-paper domain corpus across quadruped robotics, wheel-legged active suspension, and snow/deformable terramechanics).

---

## 1. Corpus Rhetoric Statistics

- **Abstract Opening Move Distribution (n=283)**:
  - **Domain Phenomenon / Task Setting (60.8%)**: Opens directly on physical mechanics, terrain challenge, or vehicle/robot dynamics.
  - **Direct Method / Task Statement (20.1%)**: Opens immediately with *"This paper presents..."* / *"We propose..."*.
  - **Context / Engineering Demand (16.6%)**: Concise operational motivation (avoid empty *"With the rapid development..."* throat-clearing).
  - **Limitation / Contrast First (2.5%)**: Opens on failure mode of classical theory.
- **Top Gap-Pivot & Contrast Connectors Across 130 Full Texts**:
  `However,` (**4.58**/paper) · `While` (**1.79**/paper) · `Although` (**1.11**/paper) · `In contrast,` (**1.09**/paper) · `To address / bridge / mitigate` (**1.04**/paper) · `Despite` (**0.67**/paper) · `Nevertheless,` (**0.32**/paper).

---

## 2. Reusable Templates Across Six Rhetorical Moves

### Move 1: Abstract Opening & Method Compression (No Generic Fluff)
- *Phenomenon-led (60.8% pattern)*:
  `"Legged robots traversing <compliant medium/slope> suffer <specific instability/slip> because rigid-contact solvers neglect <physical coupling>."`
- *Method-led (20.1% pattern)*:
  `"We propose <ACRONYM>, a <coupled physical/control framework> that <mechanism> under <constraint>."`
- *Validation closing (aim >=1 metric)*:
  `"Hardware and simulation trials across <fitted> and unseen <holdout> regimes confirm a <X%> reduction in <metric> at <Y> Hz."`

### Move 2: Literature Taxonomy & Gap-Pivot (Introduction)
- *Cluster by physical mechanism (not author-by-author chronology)*:
  `"Existing approaches broadly fall into <School A>~\\cite{...} and <School B>~\\cite{...}."`
- *Contrastive pivot*:
  `"While <School A> achieves <strength> under <ideal condition>, it assumes <simplifying assumption>~\\cite{...}."`
  `"However, <field/deformable condition> violates <assumption>, inducing <quantified failure mode>."`
  `"To bridge this gap, this study formulates <method> without relying on <uncalibrated proxy>."`

### Move 3: Modeling Setup (Physical Meaning -> I-P-O Chain -> Equations)
- *Frame & assumption lock*:
  `"All vectors are expressed in the world inertial frame $\\{W\\}$ and robot base frame $\\{B\\}$, assuming <quasi-static/rigid-link> motion unless stated otherwise."`
- *Input-Processing-Output transition*:
  `"As illustrated in Fig.~\\ref{fig:arch}, the pipeline maps <measured inputs> through <constitutive/state estimator> to output <torque/reaction bounds>, governed by:"`

### Move 4: Setup & Parameter Governance (Single Consolidated Location)
- *Platform declaration (state versions ONCE)*:
  `"All dynamic rollouts were integrated in <Simulator vX / Hardware Rig> using <Solver> at $\\Delta t = \\SI{1}{\\milli\\second}$ while sampling <sensors> at \\SI{200}{\\hertz}."`
- *Train/Fit vs. Holdout isolation*:
  `"Constitutive parameters were identified exclusively on <Group A1/A3/A5> and frozen prior to evaluation on unseen <Group A2/A4/A6>."`

### Move 5: Results Reporting (Conclusion-First + Multi-Channel Proof)
- *Result paragraph opener (finding first, `(Fig. X)` at end)*:
  `"On holdout <slope/speed> runs, <Method> lowers lateral drift by \\SI{34.2}{\\percent} compared with <Baseline> (Fig.~\\ref{fig:drift})."`
- *Table pointer (avoid cell-by-cell narration)*:
  `"Table~\\ref{tab:summary} compiles aggregate means and dispersions across all six regimes; notably, <Controller A> bounds peak roll below \\SI{4.1}{\\degree}."`
- *Cross-channel anomaly corroboration*:
  `"The transient torque spike at $t = \\SI{2.4}{\\second}$ coincides with swing-leg touchdown slip observed independently in foot-velocity residuals (Fig.~\\ref{fig:slip})."`

### Move 6: Limitations, Scope Boundaries & Rebuttal Framing
- *Bounded claim statement (neutral engineering facts, no apologies)*:
  `"Current experimental validation remains bounded to hard flat baselines and brief static snow stance; sloped tests rely on simulation with literature-informed parameters pending single-sample calibration."`
- *Onboard proxy qualification*:
  `"Reported contact forces derive from joint-current observers and are interpreted as uncalibrated internal signals rather than triaxial force-plate ground truth."`
- *Reviewer response formula*:
  `"We thank the reviewer for noting <issue>. We have <exact code/model/text change> on <Location> and verified the updated metrics in <Table/Fig.>."`

---

## 3. Empirical LaTeX Stack (27 Real Robotics & Mechanics `.tex` Trees)

- **Document classes**: `ieeeconf` (13/27), `IEEEtran` (10/27), `elsarticle` (2/27), `article`/`sagej` (4/27).
- **Recommended preamble core** (usage frequencies across 27 projects):
  - Math: `amsmath` (27/27), `amssymb` (21/27), `bm` (12/27), `siunitx` (9/27; where compatible, format units via `\SI{...}{...}` or `\qty{...}{...}` and wrap citations cleanly).
  - Figures & Tables: `graphicx` (22/27), `booktabs` (19/27 — never vertical borders), `multirow` (18/27), `array` (15/27), `subcaption` (11/27 — avoid mixing legacy `subfigure`+`subcaption`), `tikz` (8/27).
  - Navigation & Algorithms: `hyperref` (18/27), `xcolor` (16/27), `algorithm` + `algpseudocode` (12/27), `cite` (8/27 IEEE `[1]`) or `natbib` (5/27 Elsevier Author-Year).
