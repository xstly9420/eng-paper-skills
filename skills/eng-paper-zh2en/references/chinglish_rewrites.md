# Chinglish-to-Idiomatic Engineering Rewrites

Concrete before/after transformations correcting direct Chinese calques across titles, abstracts, introductions, modeling, results, limitations, and figure captions.

---

## 1. Title & Abstract Openers

- **Chinglish Calque (Literal `基于……的研究`)**:
  - *Bad*: `Research on Slip Control Algorithm of Quadruped Robot on Snow Slope Based on Contact Modeling`
  - *Idomatic IEEE (`EN-Robotics`)*: `Contact-Aware Model Predictive Control for Quadruped Anti-Slip Locomotion on Compacted Snow`
  - *Idiomatic Mechanics (`EN-Mechanics`)*: `Viscoplastic Spherical-Foot Contact Modeling and Slip Mitigation on Sloped Compacted Snow`
- **Throat-Clearing Filler (`随着科技的飞速发展……本文……`)**:
  - *Bad*: `With the rapid development of robotics, quadruped robots play a more and more important role. In order to solve the snow sliding problem, this paper proposes a novel method.`
  - *Idiomatic*: `Quadruped traversal over sloped snow induces plastic sinkage and directional slip that destabilize rigid-contact planners. We formulate a viscoplastic contact-aware convex MPC framework to track body velocity at 200 Hz.`

---

## 2. Clause Unpacking (Long `的` Modifiers & `首先/其次/最后`)

- **Nested `首先…其次…最后…` Run-on**:
  - *Bad*: `Firstly, based on Newton-Euler method, we establish a dynamics model considering wheel-leg active suspension, secondly, a skyhook-MPC controller is designed to achieve vibration reduction, and finally, simulation experiments show that vertical acceleration decreases by 28.4%.`
  - *Idiomatic (split into 3 crisp sentences)*: `First, we derive a reduced-order Newton–Euler model coupling wheel-leg heave and active suspension forces. Next, a skyhook-weighted MPC regulator allocates actuator forces under stroke and torque bounds at 200 Hz. In bump simulations, the controller lowers sprung-mass RMS vertical acceleration by 28.4% relative to passive damping.`

---

## 3. Results, Captions & Limitations (Scope Fidelity)

- **`图 X 展示了……` Opener**:
  - *Bad*: `Fig. 5 shows the comparison curves of lateral velocity RMSE under 12 deg snow slope.`
  - *Idiomatic*: `On the 12 deg holdout slope, incorporating slip-rate feedback reduces lateral velocity RMSE by 34.2% compared with nominal rigid MPC (Fig. 5).`
- **Multi-Metric Table Summary (`通过表 2 可以发现……`)**:
  - *Bad*: `From Table 2 we can find that Method A is 0.24, Method B is 0.19, and our method is 0.14.`
  - *Idiomatic*: `Table II compiles aggregate tracking errors and solver runtimes across all six test conditions, where the proposed formulation maintains lateral RMSE within 0.14 m/s.`
- **Scope Qualifier Preservation (`仅限 / 仿真 / 未标定`)**:
  - *Overclaimed translation (WRONG)*: `Physical experiments prove that the proposed controller handles steep snow slopes and accurately measures 3D foot reaction forces.`
  - *Faithful translation (RIGHT)*: `Sloped locomotion is evaluated in simulation using literature-informed snow priors, while physical trials are bounded to flat hard-ground baselines and brief level-snow static stance; onboard joint-current force estimates remain uncalibrated internal signals rather than triaxial ground truth.`

---

## 4. Anti-AI Translation Guard (Stop LLM Prose Inflation)

When translating concise Chinese technical prose into English, LLMs routinely inject synthetic padding absent from the original Chinese. Strip these translation-time habits immediately:

| Chinese Source | Over-Padded LLM Translation (Reject) | Natural IEEE / Elsevier English |
| :--- | :--- | :--- |
| `采用……方法降低误差 24.5%` | `By utilizing the proposed approach, tracking error is effectively mitigated by 24.5%, thereby facilitating superior stability.` | `The proposed formulation lowers tracking error by 24.5%.` |
| `在 200 Hz 下实时求解` | `To ensure seamless operation, it leverages a tailored solver executing at 200 Hz.` | `The convex QP runs at 200 Hz.` |
| `验证了模型的准确性` | `Overall, extensive results robustly confirm the effectiveness and superiority of the proposed model.` | `Holdout residuals remain within 0.14 m/s across all test slopes.` |
| `不仅减小了超调，而且缩短了调节时间` | `This not only reduces overshoot, but also facilitates faster settling time.` | `The controller cuts overshoot by 18% and shortens settling time by 0.25 s (Table II).` |

**Maintain Formal Academic Register**: Removing LLM inflation (`utilizes`, `thereby ensuring`) never means translating into casual prose (`works well`, `a lot of`, `pretty fast`, `gets better`). Calibrate formal verb selection directly against matched readings in `eng-paper-en/references/paper_examples.md` (`lowers`, `bounds`, `reduces from X to Y`, `coincides with`).

**Minimal-Diff Revision Mode**: When polishing an existing user translation (`.tex`/`.md`), output targeted replacements (`Original -> Revised -> Reason`) preserving all existing LaTeX `\label`, `\cite`, units, and equation symbols untouched.

---

## 5. Defensive Hedging Guard in ZH->EN Translation

Even when the Chinese source states a sharp experimental limit, LLM translators frequently inject defensive padding (*"It should be noted that..."*, *"to some extent"*, *"may potentially"*, *"further investigation is needed"*). Keep real scope qualifiers verbatim while stripping empty CYA disclaimers:

| Chinese Source (Factual Scope) | Over-Hedged LLM Translation (Reject) | Disciplined IEEE / Elsevier Translation |
| :--- | :--- | :--- |
| `实机测试仅限水平雪面静站，斜坡来自仿真` | `It should be noted that hardware tests are to some extent limited to flat snow, while further research is needed for slopes.` | `Hardware trials cover static stance on level snow; sloped traversal is evaluated in simulation.` |
| `该补偿降低了高速工况的横滚偏移` | `This compensation may potentially improve roll behavior to some extent under high speeds.` | `Slip compensation lowers roll deviation by 28.4% at 1.5 m/s (Fig. 5).` |
| `误差受后足滑移及关节力矩饱和影响` | `Tracking error rises due to unavoidable external disturbances and uncertain factors.` | `Tracking residuals grow when rear-foot slip exceeds 0.35 and knee torque saturates (Fig. 7b–c).` |
| `目前尚未在同一雪样上开展原位标定` | `One must acknowledge that calibration has limitations, and more work is required in future studies.` | `Snow constitutive parameters use literature priors pending triaxial calibration on field samples.` |
