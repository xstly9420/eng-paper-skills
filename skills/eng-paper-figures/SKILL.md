---
name: eng-paper-figures
description: Curate, capture, lay out, and align engineering paper figures with manuscript prose across legged robotics, active suspension, and snow/deformable terramechanics. Covers figure selection and visual budget, Abaqus CEL / MuJoCo offscreen simulation captures, hardware filmstrips, LaTeX/Word insertion and print-width PPI checks, self-contained captions, and figure-text synergy. Use when choosing which figures to include, capturing solver/experiment visuals, formatting floats/subpanels, or pairing visuals with prose.
---

# Engineering Paper Figures: Selection, Capture, Layout & Synergy (`eng-paper-figures`)

Use this skill whenever choosing which visuals belong in a manuscript, scripting Abaqus/MuJoCo or hardware captures, laying out LaTeX/Word figures, or aligning figure panels and captions with body text. Pair with `eng-paper-en` or `eng-paper-zh` for post-figure prose and `eng-paper-formats` for publisher-wide submission checks.

## Route by Visual Task

| Task | Read First |
| :--- | :--- |
| Choose figure archetypes, key frames, A/B pairs & visual budget (vs. table/supplement) | [Figure selection strategy](references/figure_selection_strategy.md) |
| Script Abaqus CEL / MuJoCo offscreen captures or shoot hardware filmstrips | [Simulation & hardware capture protocol](references/simulation_and_hardware_capture.md) |
| Choose single- vs. double-column floats, `subcaption`, DPI/PPI, fonts & Word export | [Layout & insertion standards](references/layout_and_insertion.md) |
| Write self-contained captions, align panel order, & check 57 EN/ZH Q1/Q2 & Tier-1 visual cases | [Figure-text synergy & 57 EN/ZH visual cases](references/figure_text_synergy_and_examples.md) |

## Five Non-Negotiable Visual Rules

1. **Claim-First Selection**: Never generate a figure because data exists. Every figure or subpanel must prove one distinct claim in the argument chain (setup/mesh geometry, physical field mechanism, quantitative benchmark, or failure/regime boundary).
2. **Locked Camera & Scale for Comparisons**: A/B simulation pairs (`baseline` vs. `proposed`, `capOFF` vs. `capON`) must share identical camera azimuth/elevation/distance, lighting, time stamp, and fixed colorbar range (e.g., `PEEQ` upper limit locked across steps).
3. **Disclose Visualization-Only Processing**: Never alter physics mesh/time-step for prettier screenshots; if `hfield` surfaces or textures use bilinear upsampling/smoothing purely at render time, disclose exact factor (`2x`/`3x`) alongside raw solver grid size.
4. **Enforce Print-Width PPI & Post-Reduction Legibility**: Target `>= 300 PPI` at actual print column width (`3.5 in` single / `7.16 in` double), keep axis/legend text `>= 7–8 pt` after scaling, and guard Word-to-PDF exports against `200 PPI` downsampling.
5. **Preserve Narrative-to-Panel Synergy**: Order panels left-to-right `(a)->(b)->(c)` matching prose sequence, pair qualitative snapshots with synchronized quantitative time/depth curves, keep captions objective (strip subjective tags like `<<100%`), and never inject duplicate `Figure N. Figure N.` prefixes inside `\caption{}`.

## Automated Figure Pre-Flight Checker (`scripts/check_figures.py`)

```bash
python skills/eng-paper-figures/scripts/check_figures.py ./figures --column double
python skills/eng-paper-figures/scripts/check_figures.py main.tex --column single
```

Inspects PNG/JPEG pixel dimensions and effective print PPI (`< 200` FAIL, `200–299` WARN), detects vector PDF/EPS graphics, checks extreme aspect ratios, verifies `.tex`/`.md` referenced image paths, flags `[H]` float overuse, duplicate caption prefixes, terse captions, and subpanel-to-text coverage.
