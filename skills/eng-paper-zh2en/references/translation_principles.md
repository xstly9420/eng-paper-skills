# Academic ZH->EN Translation Principles

Empirical comparison of bilingual Chinese engineering journals (`ZH-Core` /《机械工程学报》《机器人》《农业机械学报》《中国机械工程》) against English robotics and mechanics papers shows four systematic structural differences.

---

## 1. Clause Unpacking & Sentence-Count Scaling

Chinese engineering abstracts pack problem, modeling assumption, method, and platform into 2–6 long topic-comment sentences (~319 chars median), whereas English abstracts use single-function sentences (~175–197 words in ~8 sentences).

- **Empirical ZH->EN length ratio** (verified across 9 local bilingual engineering abstracts): roughly **0.55–0.70 English words per Chinese character** (e.g., 270–376 ZH chars -> 155–270 EN words).
- **Mandatory Sentence Split Rule**:
  - Whenever a Chinese sentence chains `针对……问题，基于……建立……，设计……实现……，最后通过……验证` (more than 2 sequential clauses), split it into **2–3 short English sentences**:
    1. Sentence A: Problem + bottleneck (`Traversing X degrades Y because Z.`).
    2. Sentence B: Core formulation (`We propose ..., coupling A with B at 200 Hz.`).
    3. Sentence C: Validation + quantified gain (`Simulation and flat-snow tests reduce RMSE by 34.2% vs. rigid MPC.`).
- **Pre-Modifier Unpacking (`的`-chain rule)**:
  - Chinese places long modifiers *before* the head noun (`考虑压实滞后与方向滑移的球形足端黏塑性雪地接触力学模型`).
  - English places short qualifiers before the noun and heavy mechanisms *after* it (`a viscoplastic foot-snow contact model accounting for compaction hysteresis and directional slip`).

---

## 2. Subject & Voice Restructuring

| Chinese Pattern | Direct Calque (Avoid) | Idiomatic English Reconstruction |
| :--- | :--- | :--- |
| `为了解决……问题，本文提出了一种……` | `In order to solve the problem of..., this paper puts forward a kind of...` | `To resolve..., we formulate...` / `This paper presents...` |
| `由图 4 可以看出，……曲线……` | `It can be seen from Fig. 4 that the curve...` | `State the physical trend directly, placing (Fig. 4) at sentence end.` |
| `仿真与实验结果表明……` | `The simulation and experimental results show that...` | `Holdout trials cut pitch drift by 34% (Fig. 5).` |
| `通过……实现了……显著提高` | `Through..., a significant improvement of... is achieved.` | `Incorporating ... reduces tracking error by 24.5%.` |
| 无主语祈使句（`建立坐标系……`） | `Establish the coordinate system...` | `Let {B} denote the body frame...` / `We define {B} fixed at the COM...` |

---

## 3. Section Tense Discipline

| Paper Section | Standard English Tense | Example Opening |
| :--- | :--- | :--- |
| **Abstract (Objective / Method)** | Present (`presents`, `formulates`) | `This study formulates a slip-aware MPC controller...` |
| **Abstract (Specific Experiments / Results)** | Past or Present (`conducted`, `reduces`) | `Across 24 simulated runs, the controller reduced lateral RMSE by 34.2%.` |
| **Introduction (Established Laws & Paper Scope)** | Present (`assume`, `address`) | `Rigid-contact planners assume fixed ground support...` |
| **Introduction (Prior Specific Studies)** | Present Perfect or Past (`proposed`, `have explored`) | `Bekker [1] derived pressure-sinkage relations for rigid plates.` |
| **Methods / Formulation** | Present (`governs`, `maps`) | `Equation (3) maps foot velocity to tangential shear stress.` |
| **Setup & Apparatus** | Past (`sampled`, `mounted`, `calibrated`) | `Force data were logged at 200 Hz on a flat compacted bed.` |
| **Results (Direct Observations)** | Present for figures/tables; Past for runs (`shows`, `dropped`) | `Lateral drift drops by 31% under 15 deg slopes (Fig. 6).` |
| **Discussion & Limitations** | Present for mechanisms & scope (`arises`, `remains`) | `This sensitivity arises from rate-dependent snow stiffening; validation remains bounded to level stance.` |

---

## 4. Scope, Evidence & Reference Parity Rules

1. **Preserve Boundary Qualifiers**: Never drop words like `仅` (`only`), `限于` (`bounded to` / `restricted to`), `仿真` (`simulated`), `准静态` (`quasi-static`), `未标定` (`uncalibrated`), or `估算` (`estimated`).
2. **Never Convert Correlated Signals into Causal Proof**: Keep `同步出现` (`coincides with` / `corresponds temporally to`) separate from proved physical causality unless controlled perturbation tests confirm causality.
3. **Table & Caption Symmetry**: Ensure English bilingual captions cover the identical variable name, unit (`[m/s]`, `kPa`), sample count (`n`), and fitted/holdout group label as the Chinese caption.

---

## 5. Title & Heading Translation Parity

1. **Strip ZH Framing Inflation (`基于……的研究`)**: Do not translate `基于……的方法研究` word-for-word as `Research on a Method Based on...` or `A Study on...`. Compress into a `10–14 word` English nominal title leading with the architecture, physical mechanism, or task (`Slip-Compensated MPC for Quadruped Locomotion on Compacted Snow`).
2. **Respect Publisher Case & Colon Rules**:
   - **IEEE venues**: Use Title Case; reserve colon subtitles (`Acronym: Subtitle`) primarily for named controllers or robot systems.
   - **Elsevier / Copernicus venues**: Use Sentence Case and plain nominal titles without colons.
3. **Parallel Noun-Phrase Headings**: Translate Chinese `2.1 ……建模` / `2.2 ……设计` / `2.3 ……验证` siblings into strictly parallel English noun phrases (`2.1 Foot–Snow Contact Modeling`, `2.2 Convex QP Torque Allocation`, `2.3 Holdout Slope Verification`), never mixing infinitives (`To Verify...`) or bare labels (`Method`, `Results`).
   - Full EN/ZH title benchmarks & worked section trees: see [titles_and_headings.md](../../eng-paper-en/references/titles_and_headings.md) and [中文题名与大小标题指南](../../eng-paper-zh/references/titles_and_headings.md).
