---
name: eng-paper-en
description: Domain-tailored English academic writing, outlining, LaTeX drafting, humanizing, and pre-submission auditing skill for legged/wheeled-legged robotics, control & dynamics modeling, active suspension, and snow/deformable terramechanics (IEEE T-RO/RA-L/ICRA/IROS, Cold Regions Sci. Technol., J. Terramechanics, The Cryosphere). Use when writing, revising, structuring, or auditing English engineering manuscripts.
---

# Eng-Paper-En (English Engineering & Robotics Manuscript Skill)

Stage-gated academic writing skill calibrated on **295 English domain-matched papers** (within a **310-paper domain corpus**, 2010–2026; 27 real `.tex` trees & 283 abstracts analyzed) across quadruped locomotion, wheel-legged active suspension, and snow/deformable terramechanics.

## 1. Venue Router

Select one target track before drafting; length, citation format, and section architecture depend on it:

| Track | Target Venues | Empirical Profile |
| :--- | :--- | :--- |
| **`EN-Robotics`** | IEEE T-RO / RA-L / ICRA / IROS / MDPI Machines / arXiv | 10-word title (35.4% `Acronym: Subtitle`), 175.5-word 8-sentence abstract, 47.3% standalone `Related Work`, 70.3% explicit Limitations, 75.0% hardware, 24.5 eqs, IEEE `[1]` (median 31 refs) |
| **`EN-Mechanics`** | Cold Regions Sci. Technol. / J. Terramechanics / The Cryosphere | 11-word causal title (84.5% no colon), 196.5-word 8-sentence abstract, 34.5% standalone `Discussion`, 58.6% Limitations, 26-word captions, median 38 refs |

Load exact bounds from `references/venue_profiles.md`.

---

## 2. Four-Stage Gated Workflow

Do not generate an entire paper in one pass. Advance strictly gate by gate:

### Gate 1: Intake & Boundary Lock
- Confirm target venue track (`EN-Robotics` or `EN-Mechanics`), LaTeX class (`IEEEtran`, `elsarticle`, `copernicus`), and available evidence (simulation engine, testbed/hardware scope, calibrated vs. uncalibrated parameters).
- Read `references/venue_profiles.md` and `references/domain_guardrails.md`.

### Gate 2: Outline & Claim-Evidence Matrix
- Scaffold a modular project directory (`main.tex`, `sections/0_abstract.tex`–`5_conclusion.tex`, `refs.bib`, `claim_evidence_matrix.md`):
  ```bash
  python scripts/scaffold_en.py path/to/paper_proj --venue EN-Robotics --title "Manuscript Title"
  ```
- Complete `claim_evidence_matrix.md` before drafting prose (`| Claim ID | Claim | Supporting Fig/Table/Eq | Source | Validation Scope (Fitted vs. Holdout) |`); drop or qualify unsupported claims.

### Gate 3: Section-by-Section Drafting (LaTeX / Markdown)
- Load `references/section_formulas.md`, `references/rhetoric_phrasebook.md`, and `references/style_and_anti_ai.md`.
- Enforce the fixed engineering sequence: **Physical meaning -> Input-Processing-Output signal chain -> Coordinate frames & assumptions -> Equations & units** (`\usepackage{siunitx}` `\SI`/`\qty` and `\usepackage{subcaption}`).

### Gate 4: Automated Audit & Cross-Skill Handoff
1. Run the local zero-dependency auditor (auto-expands `\input{}`/`\include{}` and auto-detects `\bibliography{...}` or `--bib`):
   ```bash
   python scripts/audit_en.py path/to/manuscript.tex --venue EN-Robotics
   ```
2. Resolve every `FAIL` and `WARN` item (title/abstract bounds, leaked `[1]`/`Fig.` in abstract, Abstract–Body numeric mismatches, mixed Unicode/LaTeX math symbols, leftover `[VERIFY]`/`TODO` placeholders, Abstract-Conclusion copy overlap, AI clichés, code identifiers, `Fig. X shows` openers).
3. Cross-check against `references/reviewer_checklist.md` and route specialized tasks to companion skills if available:
   - Reference & BibTeX verification -> `citation-audit`
   - Publication-grade vector plots -> `paper-figure` or `academic-plotting`
   - Adversarial reviewer critique -> `peer-review`

---

## 3. Non-Negotiable Rules

1. **Zero Fabrication**: Never invent citations, DOIs, sample sizes, hardware specs, statistical significance, or experimental values. Mark missing items explicitly as `[VERIFY]` or `[DATA_PENDING]`.
2. **Physical & Calibration Guardrails** (`references/domain_guardrails.md`):
   - Never equate bevameter plates, cone penetrometers, snow tires, or skis with spherical robot foot calibration.
   - Distinguish residual footprint depth, instantaneous dynamic sinkage, and foot contact force.
   - Treat uncalibrated onboard estimates (e.g., motor-current force estimates) as uncalibrated signals, not 3D ground truth.
   - Keep parameter fitting sets strictly separate from holdout validation sets; bound hardware vs. simulation claims honestly.
3. **Top-Journal Prose** (`references/style_and_anti_ai.md`):
   - Open every Results paragraph with the physical finding, placing `(Fig. X)` at the end of the sentence.
   - Never narrate tables cell-by-cell or write bug-fix developer logs.
   - Strip code identifiers (`bottom_hit`, `diff`, `max_excess`) and AI buzzwords.

---

## 4. Progressive Reference Map

| Task | File |
| :--- | :--- |
| Venue quotas, templates & citation rules | `references/venue_profiles.md` |
| Section templates & structural formulas | `references/section_formulas.md` |
| Sentence-level rhetoric templates & LaTeX stack | `references/rhetoric_phrasebook.md` |
| Multi-panel figures, captions, tables & equations | `references/figures_tables_equations.md` |
| Conclusion-first prose & AI-cliché blacklist | `references/style_and_anti_ai.md` |
| Robotics / suspension / snow physics guardrails | `references/domain_guardrails.md` |
| Common reviewer objections & preemptive fixes | `references/reviewer_checklist.md` |
| 295 domain-matched EN benchmark papers | `references/benchmarks_en.md` |
| Gate 2 Claim-Evidence ledger template | `templates/claim_evidence_matrix.md` |
| IEEE RA-L / ICRA LaTeX starter | `templates/ieee_ral_skeleton.tex` |
| Mechanics / Terramechanics `elsarticle` starter | `templates/mechanics_elsarticle_skeleton.tex` |
| Project directory generator (`.tex` + `.bib` + matrix) | `scripts/scaffold_en.py` |
| Automated `.tex`/`.md`/`.docx` + `.bib` auditor | `scripts/audit_en.py` |
