---
name: eng-paper-en
description: Draft, revise, and audit English engineering papers and LaTeX manuscripts on legged and wheeled-legged robots, control and dynamics, active suspension, snow mechanics, and deformable terrain. Use for section and paragraph structure, technical prose, captions, figure and table interpretation, equations, manuscript scaffolding, or reviewer responses in these fields.
---

# English engineering manuscripts

Follow the requested task and the target venue's current author instructions. Keep the author's terminology, evidence and intended claim strength. Use the robotics and mechanics profiles as editorial defaults when venue rules are unavailable. Corpus statistics describe samples and do not set mandatory word counts, section structures, or figure densities.

## Start where the user needs work

| Request | Read first |
| --- | --- |
| Outline or draft a paper or a single section | [Section guide](references/section_formulas.md), [titles & headings guide](references/titles_and_headings.md), [paragraph and language guide](references/paragraph_and_evidence.md) |
| Improve English, paragraph flow, or a Results/Discussion passage | [Paragraph and language guide](references/paragraph_and_evidence.md), [style guide](references/style_and_anti_ai.md) |
| Explain a diagram, curve, table, or equation, or write its caption | [Figures, tables and equations](references/figures_tables_equations.md) (4-step figure-to-prose walk), [paragraph and language guide](references/paragraph_and_evidence.md) |
| Choose figures, capture Abaqus/MuJoCo/hardware frames, or check PPI/layout | Route to companion skill `eng-paper-figures` (selection matrix, capture protocol, `check_figures.py`) |
| Draft or revise English LaTeX, or choose a venue template | [LaTeX workflow](references/latex_workflow.md), [venue profiles](references/venue_profiles.md) (see also `eng-paper-formats` for multi-publisher & blind checks) |
| Translate a Chinese draft or abstract into English | Route to companion skill `eng-paper-zh2en` for clause restructuring and bilingual parity checks |
| Review a draft or write a point-by-point response | [Reviewer checklist and R1 protocol](references/reviewer_checklist.md), [second-pass review](references/paragraph_and_evidence.md#second-pass-review) |
| Calibrate writing against papers from related work | [Annotated examples by domain](references/paper_examples.md), then compare close passages and one paper with a different evidence design |

For a section, caption, rewrite, or R1 reply, work directly on the supplied material. For a complete manuscript, confirm venue, submission stage, and evidence scope, outline the research argument, fill the [claim–evidence matrix](templates/claim_evidence_matrix.md), then draft and check the sections. Use the [domain guardrails](references/domain_guardrails.md) when interpreting modeling, calibration or validation.

## Draft from evidence

- Make each paragraph answer one question. Choose the opening by purpose. State a finding for a comparison, give orientation when a complex figure needs it, or describe the physical setup before a derivation.
- For results, connect the condition, baseline, metric or curve feature, and exact panel or table. Say why the result matters, and give a trade-off or scope limit when supported. Separate a measured observation, a model prediction, and a proposed mechanism. Use association language if channels only coincide.
- Keep failed cases and deteriorating metrics when they qualify the result. Separate a representative waveform from repeated-trial statistics, and name what any spread band and sample count represent.
- In methods, give the physical role and signal path, then the assumptions, sign conventions, units, and equations that the reader needs. Tie new symbols to an observable quantity or controller interface.
- Label fitted versus held-out conditions and simulation versus hardware. Distinguish numerical agreement, controller performance, and physical validation. Never invent metrics, citations, author declarations, or missing panels. Use `[DATA-PENDING]` or `[VERIFY]` for unresolved content in a draft.
- In a LaTeX revision, preserve the project's class, package choices, labels and citation keys. If given plain evidence and asked to write LaTeX, supply source using semantic references, units, and valid notation. Check in the actual parent document when available.
- **Zero AI Tone (Formal Journal Register)**: Strip LLM fillers (`utilize`, `facilitate`, `paramount`, `notably`, `leverage`), defensive AI hedging (`It should be noted that`, `due to unavoidable noise`, `may potentially`), trailing `, thereby + V-ing` chains, hollow wrap-ups, and uniform sentence rhythm using the 4-pass minimal-diff protocol in [style_and_anti_ai.md](references/style_and_anti_ai.md)—while avoiding casual wording (`works well`, `a lot of`, `pretty`) by matching [annotated paper readings](references/paper_examples.md).

## Scaffold and verify

Run the Python scripts by their paths under this skill directory, with manuscript and output paths relative to your current project or supplied as absolute paths. Python 3.10 or later is required.

- `scripts/scaffold_en.py` generates a modular project with an evidence matrix. Select a generic IEEE conference draft, RAS `ieeeconf` review draft, or Elsevier draft as described in the LaTeX workflow.
- `scripts/audit_en.py` checks a `.tex`, `.md`, or `.docx`; use `--venue EN-Robotics` or `--venue EN-Mechanics`. Investigate unresolved placeholders and broken references. Evaluate style warnings against the supplied evidence and the target venue.
- For delivery, read the compiled PDF when possible and check float placement, figure legibility, equation widths, and references. Record when only source checks were possible.

The [phrasebook](references/rhetoric_phrasebook.md) and [benchmark index](references/benchmarks_en.md) provide additional examples and historical baselines. The new annotated examples record the exact sections and panels studied.
