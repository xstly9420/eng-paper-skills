# Paper Titles, Major Sections & Subsection Craft (`eng-paper-en`)

Empirical standards distilled from **229 verified CAS Q1/Q2 engineering papers** across legged/wheeled-legged robotics, active suspension, and snow/deformable terramechanics.

---

## 1. Empirical Q1/Q2 Title Benchmarks (`n = 229`)

| Metric | Empirical Distribution | Practical Rule |
| :--- | :--- | :--- |
| **Word Count** | Median **12.0 words** (`IQR 10.0–14.0`, range `3–23`) | Target **9–14 words**; every extra word must specify the terrain, constraint, or coupling mechanism. |
| **Colon Subtitle (`:`)** | **17.0%** (`39/229`), with **3.9%** (`9/229`) `Acronym: Subtitle` | Use colons chiefly for named robotics frameworks/platforms (*Science Robotics*, *T-RO*, *RA-L*); Elsevier/Copernicus mechanics papers keep plain nominal titles (`>80%`). |
| **Weak Openers** | Only **3.9%** (`9/229`) begin with `A Study/Research/Investigation/Analysis on/of` | Lead directly with the physical problem, mechanism, or control architecture. |
| **Title Fluff** | Only **0.4%** (`1/229`) use `Novel`, `Comprehensive`, or `Effective` | Delete empty adjectives (`Novel`, `Comprehensive`, `Effective`, `Smart`) and delete trailing periods. |

### Domain-Specific Title Formulas & Rewrites

| Domain | Formula | Weak Draft (Avoid) | Q1/Q2 Rewrite |
| :--- | :--- | :--- | :--- |
| **Legged / Wheel-Legged Robotics** | `<Acronym>: <Capability/Method> for <Platform> on <Terrain>` or `<Method> for <Task> in <Platform>` | *A Novel Study on Quadruped Walking on Snow.* | *Slip-Compensated Whole-Body MPC for Quadruped Locomotion on Sloped Compacted Snow* |
| **Active Suspension & Vehicle Dynamics** | `<Control Architecture> for <Suspension Topology> Under <Disturbance/Constraint>` | *Research on Comprehensive Active Suspension Control of Wheel-Legged Robot.* | *Skyhook-Coupled Preview MPC for Wheel-Legged Active Suspension Under Hard-Stop and Tire-Load Bounds* |
| **Snow & Deformable Terramechanics** | `<Physical Mechanism/Property> of <Snow/Terrain> Under <Loading Mode>` | *Investigation on the Effective Mechanical Properties of Snow.* | *Eulerian–Lagrangian Inversion of Compacted Snow Resistance Under Spherical Foot Indentation and Drag* |

---

## 2. Major Section Blueprints by Publisher

| Publisher / Venue | Standard Level-1 Sequence | Key Structural Rule |
| :--- | :--- | :--- |
| **IEEE (`T-RO`, `RA-L`, `TMECH`, `TVT`, `T-IE`, `T-CST`)** | `I. Introduction` -> (`II. Related Work` when bridging two domains) -> `III. System Modeling & Formulation` -> `IV. Controller / Estimator Design` -> `V. Experimental Setup & Results` -> `VI. Discussion` -> `VII. Conclusion` | Number level-1 in Roman numerals (`I.`, `II.`); keep Discussion concise (`VI.`) or fold into `V.` when validation focuses on quantitative controller benchmarks. |
| **Science Robotics** | `Introduction` -> `Results` -> `Discussion` -> `Materials and Methods` | Put `Results` directly after `Introduction` with punchy capability-led subheadings; move hardware specs and equations into `Materials and Methods`. |
| **Elsevier (`Cold Regions`, `J. Terramechanics`, `MSSP`) & Copernicus (`The Cryosphere`)** | `1. Introduction` -> `2. Materials and Methods` (or `2. Apparatus & Numerical Model`) -> `3. Results` -> `4. Discussion` -> `5. Conclusions` | Use Arabic numerals (`1.`, `2.`); separate `3. Results` (observed trends and error bounds) cleanly from `4. Discussion` (mechanisms, scale caveats, prior literature). |

---

## 3. Subsection (`A. / 2.1`) & Level-3 (`1) / 2.1.1`) Rules

1. **Ban Bare Generic Headings**: Never leave subsections as `A. Method`, `B. Results`, `C. Analysis`, `D. Experiment`, or `E. Discussion`. Name the concrete subsystem, variable, or test condition (e.g., `B. Lateral Slip Drift Across 8–15 deg Compacted Snow`).
2. **Enforce Parallel Grammar Across Siblings**: Match parts of speech within the same parent section (all noun phrases such as `A. Kinematic Frames`, `B. Contact Constitutive Law`, `C. Convex QP Allocation`—never mixing noun phrases with `To Validate the Model`).
3. **Cap Depth at `<= 3` Levels & Length at `3–10` Words (`<= 14` max)**: Strip trailing periods from every heading (`I. Introduction`, no `.` at the end); follow IEEE Title Case or Elsevier/Copernicus Sentence Case consistently.
4. **Apply the Heading Skim Test**: Reading only Section + Subsection titles must reconstruct the complete **problem -> physical model -> solver/controller -> fitted vs. holdout validation -> scope limit** chain.

### Worked Domain Outline Trees

- **Quadruped Snow Slope Locomotion (IEEE `T-RO` / `RA-L`)**:
  - `I. Introduction` -> `II. Foot–Snow Contact & Quadruped Dynamics` (`A. Coordinate Frames & Kinematics`, `B. Spherical-Foot Viscoplastic Sinkage & Shear Law`) -> `III. Slip-Compensated Whole-Body MPC` (`A. Slip-Bias Preintegration & State Estimation`, `B. Friction-Cone & Torque-Bounded Convex QP`) -> `IV. Simulation & Flat-Snow Validation` (`A. Solver Platform & Fitted-vs.-Holdout Protocol`, `B. Sloped Snow Tracking & Ablation Comparisons`, `C. Flat-Snow Static Load-Sharing Verification`) -> `V. Discussion & Scope Boundaries` -> `VI. Conclusion`
- **Wheel-Legged Active Suspension (IEEE `TVT` / `T-IE` / `MSSP`)**:
  - `1. Introduction` -> `2. Quarter Wheel-Legged Suspension Modeling` (`2.1 Coupled Sprung–Unsprung Vertical Equations`, `2.2 Actuator Saturation & Hard-Stop Constraints`) -> `3. Skyhook-Coupled Preview Control Design` (`3.1 Frequency-Separated Skyhook Reference`, `3.2 Linearized-Constraint Preview MPC`) -> `4. Bench, HIL & Road-Excitation Evaluation` (`4.1 Weight-Scheduling Pareto Analysis`, `4.2 Harmonic & ISO Class-B Frequency Attenuation`, `4.3 Speed-Bump Transients & Rattle-Space Margins`) -> `5. Conclusions`
- **CEL Snow Indentation & Drag (*Cold Regions Sci. Technol.* / *J. Terramechanics*)**:
  - `1. Introduction` -> `2. Experimental Apparatus & Eulerian–Lagrangian Model` (`2.1 Field Plate-Sinkage & Spherical Indenter Setup`, `2.2 Drucker–Prager Cap Constitutive Formulation`, `2.3 Mesh Refinement, EVF Tracking & Friction Boundary`) -> `3. Parameter Inversion & Holdout Verification` (`3.1 Stage-1 Indentation Curve Fitting`, `3.2 Frozen-Parameter Holdout Prediction Across Density Bands`) -> `4. Subsurface Stress Field & Wake Mechanics` (`4.1 Hardening Pressure Bulb Evolution`, `4.2 Frontal Bow-Wave & Lateral Berm Formation`) -> `5. Discussion` (`5.1 Plate-to-Foot Scale Effects`, `5.2 Unmodeled Thermal Sintering & Calibration Bounds`) -> `6. Conclusions`
