# English Academic Prose Standards & Anti-AI Guide (`eng-paper-en`)

Apply these rules across Gate 3 drafting and Gate 4 polishing so manuscripts read like disciplined IEEE T-RO/RA-L or Elsevier engineering papers rather than LLM-generated summaries.

---

## 1. Six Structural AI Tells & How to Eliminate Them

Even when obvious clichés (`delve`, `groundbreaking`) are removed, LLM drafts still read synthetic when they repeat these six structural templates:

| Structural AI Tell | Why Reviewers Flag It | Mechanical Fix |
| :--- | :--- | :--- |
| **1. Trailing `, thereby / thus + V-ing` overload** | Every other sentence ends with `, thereby improving stability`, `, thus achieving...`, turning causes into lazy participial tags. | Replace with a finite verb in the same clause or state the exact physical consequence in the next sentence. |
| **2. Hollow wrap-up sentences** | Ending paragraphs with *"Overall, these results confirm the effectiveness and superiority of our method."* adds zero information. | Delete completely, or end on the actual operating boundary / trade-off (e.g., travel limit, peak torque). |
| **3. Rule-of-three (`First, ... Second, ... Finally, ...`) across body paragraphs** | Chaining multiple body paragraphs with numbered signposts mimics summary essays. | Connect paragraphs through shared variables, unresolved questions, or contrast transitions (`However,`, `When slope exceeds 10 deg,`). |
| **4. False-contrast cadence (`not only A, but also B` / `not merely A, but rather B`)** | Staged rhetorical binaries inflate simple mechanisms into dramatic turns. | State the technical fact directly without binary contrast theater. |
| **5. Monotonous sentence rhythm & `—` em-dash chains** | Five consecutive 20-word sentences or repeated `—...—` parenthetical asides feel algorithmic. | Alternate crisp 9–12-word claim openers with 22–28-word mechanistic sentences carrying exact numbers and units. |
| **6. Hedge & adverb padding** | Stacking `effectively`, `significantly`, `somewhat`, `promising`, `seamlessly`, `it is worth noting that` blurs quantitative rigor. | Strip the adverb and write the measured delta, denominator, or validity window. |

---

## 2. Expanded Anti-AI Lexical Blacklist (25+ Replacements)

| Flagged AI Word / Phrase | Direct Engineering Replacement |
| :--- | :--- |
| `delve into`, `shed light on`, `pave the way for` | `investigate`, `quantify`, `formulate`, `enable` |
| `groundbreaking`, `revolutionary`, `game-changing`, `remarkable` | Exact quantitative gain (`34.2% lower RMSE`, `2.1 ms solve time`) |
| `utilize`, `leverage`, `employ` (as pompous synonyms for `use`) | `use`, `apply`, `solve via` |
| `facilitate`, `foster`, `empower` | `enable`, `allow`, `maintain`, `produce` |
| `paramount`, `pivotal`, `indispensable`, `crucial role` | `primary`, `limiting`, `governing` (name the physical role) |
| `realm`, `landscape`, `paradigm`, `tapestry` | `domain`, `regime`, `class of controllers`, `formulation` |
| `intricate`, `multifaceted`, `comprehensive`, `holistic` | `coupled`, `nonlinear`, `full-order`, or list the exact factors |
| `tailored`, `meticulously`, `seamlessly`, `robustly` | `calibrated for`, `constrained to`, `coupled`, or delete |
| `it is worth noting that`, `notably`, `importantly` | Delete opener; begin directly with the physical subject |
| `a plethora of`, `a myriad of`, `various` | `several`, exact count (`four`), or enumerate |
| `Moreover, ... Furthermore, ... Additionally, ...` clusters | Max 1 additive transition per subsection; use causal links instead |
| `In recent years, X has attracted significant attention...` | Open directly with the physical bottleneck or deployment failure mode |

---

## 3. Worked De-AI Rewrites (Before -> Diagnosis -> After)

### Case A: Abstract
- **AI-Styled**: *"Legged robots have attracted considerable attention in recent years. However, snowy terrain poses multifaceted challenges, thereby degrading stability. To bridge this gap, we leverage a holistic MPC framework utilizing viscoplastic modeling, effectively reducing slip. Overall, extensive experiments confirm the superiority of our tailored approach."*
- **Diagnosis**: Generic throat-clearing (`attracted attention`), filler adjective (`multifaceted`, `holistic`, `tailored`), lazy participle (`, thereby degrading`), empty adverb (`effectively`), hollow closer (`confirm the superiority`).
- **De-AI Engineered**: *"Compact snow yields under spherical robot feet, causing unmodeled sinkage and lateral slip that destabilize rigid-contact quadruped planners. We embed a viscoplastic pressure-sinkage and anisotropic shear law directly into a convex whole-body MPC running at 200 Hz. Across 15 deg holdout snow slopes in simulation, the controller lowers lateral velocity tracking RMSE by 34.2% relative to nominal rigid MPC while hardware tests confirm static load sharing on level compacted snow."*

### Case B: Results Opening & Anomaly Reporting
- **AI-Styled**: *"Fig. 7 vividly illustrates the trajectory tracking curves under different methods. Notably, our method utilizes slip compensation to seamlessly outperform baselines, while a slight error fluctuation occurs due to random noise."*
- **Diagnosis**: `Fig. X illustrates` passive legend echo, empty `vividly`/`Notably`/`utilizes`/`seamlessly`, vague excuse (`due to random noise`).
- **De-AI Engineered**: *"Slip-rate compensation cuts lateral velocity RMSE from 0.24 m/s to 0.16 m/s on the 12 deg holdout slope (Fig. 7a). A transient roll spike at t = 2.4 s coincides with rear-foot slip exceeding 0.35 and instantaneous actuator torque saturation (Fig. 7b–c)."*

---

## 4. Code-Identifier Hygiene & Final 4-Step De-AI Pass

- **Never leak code tokens or lab shorthand**: Translate `bottom_hit`, `slip_flag`, `max_excess`, `diff`, `sim_v7`, `data_raw` into `end-stop impact`, `slip state`, `peak overshoot`, `tracking residual`.
- **Prevent domain conflation**: Never write `snow saturation` for dry snow compaction density; use `compaction ratio` or `relative density`. Never write `brand-new unseen blind test`; use `holdout validation`.
- **4-Step De-AI Final Pass**:
  1. **Cut hollow openers & closers**: Delete every `In recent years...`, `Notably,`, and `Overall, these results demonstrate the effectiveness...`.
  2. **Audit participle chains & transitions**: Keep `, thereby ...ing` to <=1 across the entire section and avoid back-to-back `Moreover`/`Furthermore`.
  3. **Verify subject ownership**: Confirm every sentence starts with a concrete physical object, estimator, specimen, or metric rather than `It is observed that` or `This confirms`.
  4. **Vary sentence length**: Mix short assertion sentences (10–14 words) with dense mechanistic derivations (20–30 words).

---

## 5. Preserve Scholarly Density: Avoid Colloquial Dilution

Removing LLM padding never means slipping into casual blog prose (`works great`, `a lot of`, `pretty fast`, `gets better`). Top-journal engineering prose sits strictly in the formal middle register—terse, domain-precise, and quantitative, calibrated directly against the **131 annotated English paper readings** in [`paper_examples.md`](paper_examples.md) and [`paper_examples_extended.md`](paper_examples_extended.md).

| Register | Typical Flaw | Engineering Academic Standard (IEEE / Elsevier) |
| :--- | :--- | :--- |
| **AI-Inflated** | *"We utilize a novel holistic framework, thereby seamlessly enhancing stability."* | *"We formulate a slip-aware convex MPC that lowers lateral RMSE by 34.2%."* |
| **Watery / Casual (Reject)** | *"Our controller works pretty well on snow and gets a lot better tracking."* | *"On 12 deg holdout snow slopes, lateral velocity RMSE drops from 0.24 m/s to 0.16 m/s (Fig. 7a)."* |
| **Vague Causal Guess** | *"Things go wrong near high speeds because the ground messes up the leg."* | *"Above 1.5 m/s, rear-foot slip ratios exceed 0.35 as tangential traction approaches the yield envelope (Fig. 7b)."* |

**Transfer Rule**: When revising stiff LLM prose, study how matched papers in `paper_examples.md` state physical couplings cleanly without pompous verbs (`utilize`, `facilitate`) or casual conversation (`a lot`, `works well`, `pretty`, `basically`).

---

## 6. Four-Pass Editing & Minimal-Diff Revision Protocol

Do not attempt to fix evidence, tone, rhythm, and LaTeX syntax in one chaotic sweep. Run four distinct passes—and when editing a user's existing `.tex` or draft, output minimal targeted diffs (`Original -> Revised -> Reason`) without mutating `\label`, `\cite`, or custom preamble macros:

1. **Pass 1 (Evidence & Boundary Lock)**: Check fitted vs. holdout separation, simulation vs. hardware bounds, denominators, and SI units.
2. **Pass 2 (Strip AI Skeletons)**: Delete hollow wrap-ups, transition clusters, `, thereby + -ing` tags, false-contrast binaries (`not only... but also`), and blacklisted buzzwords.
3. **Pass 3 (Formal Register & Sentence Burstiness)**: Replace casual phrasing using `paper_examples.md`, convert passive placeholder descriptions into active engineering claims, and vary sentence length (mix 10–14-word assertions with 20–30-word explanations).
4. **Pass 4 (Cross-Ref & Audit Verification)**: Reconcile numbers between Abstract, tables, captions, and text, then run `scripts/audit_en.py`.

---

## 7. Eliminate Defensive AI Hedging Without Dropping Real Boundaries

LLMs routinely pad limitations and anomalies with vague "cover-your-ass" (CYA) disclaimers (*"It should be noted that..."*, *"Although promising, further research is needed..."*, *"due to unavoidable noise"*). Top engineering papers state **exact physical scope limits** instead—never strip real scope qualifiers, but strip empty defensive fog:

| Defensive AI Hedge (Strip / Rewrite) | Why It Hurts Credibility | Concrete Engineering Replacement (Preserve Real Scope) |
| :--- | :--- | :--- |
| **1. Defensive lead-ins**: `It should be noted that`, `It is important to note that`, `One should keep in mind that`, `Caution should be exercised when`, `It must be acknowledged that` | Announces that a disclaimer is coming without naming any physical condition; sounds apologetic. | Delete the lead-in and state the governing boundary directly: *"Hardware trials cover flat hard ground and level compacted snow; sloped traversal is evaluated in simulation."* |
| **2. Boilerplate closer**: `Although the proposed method shows promising results, further research/investigation is needed to address existing limitations.` | Pure template filler copied from generic LLM conclusions; conveys zero technical content. | Name the exact untested regime and missing calibration: *"Parameter identification used published snow priors rather than triaxial tests on the same field snow sample; steep slopes (>15 deg) remain untested on hardware."* |
| **3. Uncorroborated noise excuse**: `Errors occur due to unavoidable noise / external disturbances / various uncertain factors.` | Blames unverified "noise" instead of reading companion physical channels. | Cite the mechanism and measured bound: *"The 2.4 s roll spike coincides with rear-foot slip exceeding 0.35 and knee torque reaching its 23.7 N·m limit (Fig. 7b–c)."* |
| **4. Double-hedging stacks**: `may potentially`, `could possibly`, `might possibly`, `to some extent` | Weakens precision with stacked modals or unquantified qualifiers (`to some extent`). | Use a single calibrated modal or measured interval: *"reduces lateral drift by 18%–34% across 0.25–0.38 MPa cone resistance."* |

**Keep Concrete Physical Boundaries**: Statements defining experimental vs. simulation bounds (*"Hardware trials are restricted to level flat snow; sloped runs are simulated"*), fit vs. holdout splits (*"Parameters were frozen on A1/A3/A5 before holdout evaluation on A2/A4/A6"*), and uncalibrated onboard channels (*"Joint-current force estimates serve as internal feedback rather than triaxial ground truth"*) are mandatory scientific rigor—keep them crisp and prominent.

- **Strip Second-Order Weak Openers & Assembly Leaks**: Eliminate `The preceding section...`, `Here, we...`, `Table X shows/lists...`, stacked `>=3` consecutive `We <verb>` sentences, double `respectively` in one sentence, raw data filenames (`.csv`/`.json`/`.mat`), `Diff.` abbreviations, duplicate `\caption{Figure~\ref{fig:N}.}` prefixes, and unlinked `et al.` missing `\cite`.
