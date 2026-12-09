---
name: eng-paper-formats
description: Multi-publisher journal, conference, and thesis formatting guide and automated pre-flight checker across IEEE (RA-L, T-RO, ICRA, IROS), Elsevier (Cold Regions Sci. Technol., J. Terramechanics), Copernicus (The Cryosphere), Springer Nature, MDPI, and Chinese Tier-1 engineering journals and theses. Use when selecting templates, enforcing blind-review anonymization, validating declarations, checking table/unit/reference styling, or preparing R1/camera-ready submissions.
---

# Universal Academic Publishing Formats (`eng-paper-formats`)

Use this skill for publisher templates, front/back matter rules, citation styles, typography, table/figure formatting, and double-blind anonymization across robotics, control, mechanics, and cold-regions journals. When the target venue publishes current author instructions, those always govern over generic defaults.

## Route by Target Publisher

| Venue Family | Read First |
| :--- | :--- |
| Cross-publisher comparison (class, limits, citations, blind & AI disclosure rules) | [Publisher matrix](references/publisher_matrix.md) |
| IEEE T-RO / RA-L (review vs. final) / ICRA / IROS | [IEEE guide](references/ieee_guide.md) |
| Elsevier (`elsarticle`), Copernicus, Springer (`sn-jnl`), MDPI | [Elsevier, Copernicus, Springer & MDPI guide](references/elsevier_copernicus_springer_mdpi.md) |
| 中文核心/一级学报与工学硕博学位论文格式、GB/T 7714-2025、盲审 | [中文期刊与学位论文格式规范](references/zh_journal_and_thesis_format.md) |
| Copernicus / Springer `sn-jnl` / MDPI 投稿骨架与中英文 R1 修回模板 | [copernicus_skeleton.tex](templates/copernicus_skeleton.tex) · [springer_sn_jnl_skeleton.tex](templates/springer_sn_jnl_skeleton.tex) · [mdpi_skeleton.tex](templates/mdpi_skeleton.tex) · [rebuttal_en_template.md](templates/rebuttal_en_template.md) · [rebuttal_zh_template.md](templates/rebuttal_zh_template.md) |
| IEEE RA-L (`ieeeconf`) 与 Elsevier (`elsarticle`) 英文骨架索引 | Stored in companion skill `eng-paper-en/templates/` (`ieee_ral_skeleton.tex`, `mechanics_elsarticle_skeleton.tex`, `scaffold_en.py`) |
| 选图、Abaqus/MuJoCo/实物截图、LaTeX/Word 插图排布与图文配合 | Route to companion skill `eng-paper-figures` (`figure_selection_strategy.md`, `check_figures.py`) |

## Pre-Submission Format & Anonymization Rules

1. **Match Template vs. Stage**: Never mix review-stage `ieeeconf` (RAS double-column submission without `IEEEkeywords` when blind/review instructions forbid it) with final `IEEEtran` camera-ready metadata or CTAN `ieeeconf`.
2. **Enforce Booktabs Tables & Semantic SI Units**: Remove all vertical grid lines (`|`) inside `\begin{tabular}` specs; maintain consistent physical symbol-in-italic / unit-in-roman formatting (`\siunitx` or `t / s`).
3. **Complete Publisher-Specific Matter Before Submission**: Verify `highlights` (`<= 85` chars/bullet), `CRediT`, competing interests, and data availability for Elsevier, or `<= 200`-word single-paragraph abstracts for MDPI.
4. **Sanitize Double-Blind Drafts**: For anonymized peer review (`--blind`), strip author names, emails, affiliations, grant numbers, self-identifying URLs (personal GitHub repos), and unredacted acknowledgments.
5. **Verify Exported PDF PPI, Package Sync & Citations**: Guard Word-to-PDF exports against default `200 PPI` image downsampling, verify journal upload folders match master `SHA256SUMS` after edits, and run `citation-audit` before final submission.

## Automated Format Pre-Flight Script

Run `scripts/check_format.py` (Python 3.10+) against `.tex`, `.md`, or `.docx` (auto-detects adjacent `.log` and `.pdf` beside `.tex`, or accepts `--log` / `--pdf`):

```bash
python scripts/check_format.py main.tex --venue elsevier
python scripts/check_format.py main.tex --venue ieee-ral --blind --log main.log --pdf main.pdf
python scripts/check_format.py manuscript.md --venue zh-tier1
```

Supported venues: `ieee-ral`, `ieee-tro`, `elsevier`, `copernicus`, `springer`, `mdpi`, `zh-tier1`, `zh-thesis`.
