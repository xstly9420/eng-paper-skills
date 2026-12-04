# English Academic Prose Standards & Anti-AI Guide

Apply these rules during Gate 3 drafting and Gate 4 polishing to maintain reviewer-grade precision.

---

## 1. Structural & Rhetorical Rules

1. **Conclusion-First Openings (Put `(Fig. X)` at the End)**
   - Start every Results paragraph or subsection with the physical finding or quantitative comparison, then cite the figure in parentheses at the end of the sentence.
   - **Good**: `RK-MPC reduces lateral velocity tracking RMSE by 34.2% compared with nominal MPC on wet grass (Fig. 7).`
   - **Avoid**: `Fig. 7 shows the lateral velocity tracking curves of different controllers.`
2. **Short, Mechanism-Driven Paragraphs**
   - Split multi-figure or multi-condition Results subsections into 2–3 focused paragraphs (4–6 sentences each) structured around physical mechanisms and contrast tensions.
3. **Strict Division of Labor: Figures vs. Tables vs. Text**
   - **Figures**: Trends, transient waveforms, spatial fields, and distributions. Captions must be self-contained (axes, units, test conditions, window, and `mean ± std` or `n`).
   - **Tables**: Full parameter sets and multi-baseline metrics. Bold the best result per metric and report dispersion.
   - **Prose**: Anchor only 1–2 representative data points and direct the reader to `Table X`. Never narrate a table cell by cell.
4. **Zero Developer-Log Narrative**
   - Present only the final synchronized formulation, calibration pipeline, and validation protocol. Never write debugging narratives ("initially we encountered an instability, so we patched...").
5. **Cross-Corroborate Anomalies**
   - When an error spike or failure mode appears, state it directly and corroborate it with an independent signal channel (e.g., slip-ratio surge coinciding with contact-force oscillation) rather than hiding behind vague disclaimers ("some random noise occurred").
6. **Single-Mention Platform Specs**
   - State simulator versions, solver settings, CPU/GPU hardware, and sensor sampling rates once in the Experimental/Simulation Setup section (and table footnotes). Never repeat them in the Abstract, Results, or Conclusion.

---

## 2. Anti-AI Cliché & Vocabulary Blacklist

| Flagged AI Cliché / Filler | Replace With Concrete Engineering Prose |
| :--- | :--- |
| `delve into`, `shed light on`, `pave the way for` | `investigate`, `quantify`, `formulate`, `enable` |
| `groundbreaking`, `revolutionary`, `game-changing` | Exact quantitative gain (e.g., `28% lower RMSE`) |
| `it is worth noting that`, `notably`, `importantly` | Delete the throat-clearing phrase; start with the subject |
| `a plethora of`, `myriad of`, `multifaceted` | `several`, `three primary`, or enumerate explicitly |
| `seamless`, `holistic`, `synergy`, `leveraging` | `coupled`, `integrated`, `using`, `via` |
| `In recent years, X has attracted significant attention...` | Open directly with the physical bottleneck or deployment constraint |

---

## 3. Code-Identifier & Terminology Hygiene

- **Ban Code Artifacts**: Never leak raw variable names, enum tags, or informal shorthand such as `bottom_hit`, `slip_flag`, `max_excess`, `diff`, `lab`, `sim_v7`, or `data_raw`. Translate every term into formal mechanics/control vocabulary (e.g., `end-stop impact`, `maximum overshoot`, `tracking residual`).
- **Prevent Domain Term Conflation**:
  - Use `compaction ratio`, `relative density`, or `porosity` for dry snow compression—never `saturation` (reserved for liquid water content).
  - Use `holdout validation` or `unseen test conditions` rather than stacked modifiers (`brand-new unseen blind test`).
