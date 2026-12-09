# Engineering Paper Writing Skills (eng-paper-skills)

English and Chinese Agent Skills organized around five workflows for legged and wheeled-legged robots, dynamics and control, active suspension, snow mechanics, and deformable terrain: **Chinese writing (`eng-paper-zh`)**, **English writing (`eng-paper-en`)**, **ZH-to-EN academic translation (`eng-paper-zh2en`)**, **figure curation/capture/synergy (`eng-paper-figures`)**, and **universal journal/thesis formatting (`eng-paper-formats`)**. Use them for a single paragraph, figure selection & simulation/hardware screenshot capture, bilingual translation, format anonymization, a manuscript outline, a LaTeX/Word draft, or a point-by-point revision.

| Pillar / Task | Skill Entry | Key Guides & Scripts |
| --- | --- | --- |
| **英文论文撰写** (English writing) | [eng-paper-en](skills/eng-paper-en/SKILL.md) | [Titles & headings](skills/eng-paper-en/references/titles_and_headings.md) · [Paragraphs & evidence](skills/eng-paper-en/references/paragraph_and_evidence.md) · [LaTeX workflow](skills/eng-paper-en/references/latex_workflow.md) · `scaffold_en.py` / `audit_en.py` |
| **中文论文撰写** (Chinese writing) | [eng-paper-zh](skills/eng-paper-zh/SKILL.md) | [题目与大小标题](skills/eng-paper-zh/references/titles_and_headings.md) · [段落与证据写法](skills/eng-paper-zh/references/paragraph_and_evidence.md) · [图表与公式](skills/eng-paper-zh/references/figures_tables_equations.md) · `scaffold_zh.py` / `md_to_zh_docx.py` / `audit_zh.py` |
| **中文翻译成英文** (ZH -> EN translation) | [eng-paper-zh2en](skills/eng-paper-zh2en/SKILL.md) | [Translation principles](skills/eng-paper-zh2en/references/translation_principles.md) · [Domain glossary](skills/eng-paper-zh2en/references/domain_glossary_zh2en.md) · [Bilingual readings](skills/eng-paper-zh2en/references/bilingual_readings.md) · `audit_zh2en.py` |
| **期刊通用格式** (Publisher formats) | [eng-paper-formats](skills/eng-paper-formats/SKILL.md) | [Publisher matrix](skills/eng-paper-formats/references/publisher_matrix.md) · [IEEE guide](skills/eng-paper-formats/references/ieee_guide.md) · [Elsevier/Copernicus/Springer/MDPI](skills/eng-paper-formats/references/elsevier_copernicus_springer_mdpi.md) · `check_format.py` |
| **选图、截图与图文配合** (Figures & visuals) | [eng-paper-figures](skills/eng-paper-figures/SKILL.md) | [Selection strategy](skills/eng-paper-figures/references/figure_selection_strategy.md) · [Abaqus/MuJoCo/hardware capture](skills/eng-paper-figures/references/simulation_and_hardware_capture.md) · [Layout & 57 EN/ZH Q1/Q2 & Tier-1 visual cases](skills/eng-paper-figures/references/figure_text_synergy_and_examples.md) · `check_figures.py` |
| Annotated readings (252 distinct works) | EN (`n=131`) · ZH (`n=121`) | [EN readings](skills/eng-paper-en/references/paper_examples.md) · [EN extended](skills/eng-paper-en/references/paper_examples_extended.md) · [EN abstracts](skills/eng-paper-en/references/abstract_readings.md) / [ZH 实例](skills/eng-paper-zh/references/paper_examples.md) · [ZH 补读](skills/eng-paper-zh/references/paper_examples_extended.md) · [ZH 摘要专题](skills/eng-paper-zh/references/abstract_readings.md) |

## Evidence and venue

The original benchmark indexes contain 295 English and 15 Chinese journal papers. Historical profiles also draw on 6 Chinese engineering theses, 27 arXiv source trees, and related abstract and full-text analysis. The annotated guides cover 252 distinct works across the two language collections, with 131 English and 121 Chinese readings including CAS Q1/Q2 top journals, Chinese Tier-1 journals, and thesis examples. Each entry gives a writing lesson and identifies the abstract, passage, or figure consulted. The counts for the original benchmark indexes describe the historical corpus. Use the [English venue profiles](skills/eng-paper-en/references/venue_profiles.md) and [中文体例基线](skills/eng-paper-zh/references/venue_profiles.md) as editorial defaults. Follow the target venue or school's current instructions for submission.

The skills distinguish simulation from physical tests, calibration from held-out evaluation, and measured findings from inferred mechanisms. The audit scripts flag potential issues for review. Verify the underlying claims, assets, and references in the actual manuscript.

## Install

~~~bash
npx skills add xstly9420/eng-paper-skills
~~~

For manual installation, copy the individual directories (`skills/eng-paper-en`, `skills/eng-paper-zh`, `skills/eng-paper-zh2en`, `skills/eng-paper-figures`, and `skills/eng-paper-formats`) into the skill directory your client scans. This is commonly `~/.agents/skills/` for Codex and `~/.claude/skills/` for Claude Code. From a local checkout, use `npx skills add . --list` to preview discovery. Script commands below assume your current directory is the repository root. From an installed skill, use the installed path to its script.

## English LaTeX

Python 3.10 or later is required for the scripts. Use a LaTeX installation that contains the packages for the selected document class.

~~~bash
# Generic IEEE conference draft
python skills/eng-paper-en/scripts/scaffold_en.py ./my_paper --venue EN-Robotics --title "Paper Title"

# RA-L review-stage starter. Place the official RAS ieeeconf.cls beside main.tex.
python skills/eng-paper-en/scripts/scaffold_en.py ./my_ral --venue EN-Robotics --latex-class ieeeconf

# Elsevier-style mechanics draft
python skills/eng-paper-en/scripts/scaffold_en.py ./my_mechanics --venue EN-Mechanics

# Audit a manuscript (point to refs.bib explicitly when needed)
python skills/eng-paper-en/scripts/audit_en.py ./my_paper/main.tex --venue EN-Robotics
~~~

Drafts deliberately contain pending markers and may compile before evidence is supplied. A submission audit flags those markers. For RA-L final formatting, Copernicus journals, or editing an existing project, follow the [LaTeX workflow](skills/eng-paper-en/references/latex_workflow.md).

## 中文工科稿件

~~~bash
python skills/eng-paper-zh/scripts/scaffold_zh.py ./my_thesis --venue ZH-Thesis --title "学位论文题目"
python skills/eng-paper-zh/scripts/audit_zh.py manuscript.docx --venue ZH-Core
python skills/eng-paper-zh/scripts/md_to_zh_docx.py draft.md manuscript.docx
~~~

中文转换脚本提供基础 Word 排版草稿，支持三线表、上角标引用、简单公式上下标、本地 PNG/JPEG 图片自适应嵌入（路径不存在时写占位）和页码。复杂矩阵公式仍需另行转换并在 Word 复核。

Both scaffolds check all output paths before writing. `--force` permits replacing generated files. Use a new directory when the project contains material you want to preserve.

## Bilingual ZH->EN Audit, Figure PPI & Publisher Format Pre-Flight

~~~bash
# Audit ZH source vs. EN translation (bidirectional numeric/unit parity, Abstract scope qualifiers, run-ons, calques)
python skills/eng-paper-zh2en/scripts/audit_zh2en.py source_zh.md translated_en.md

# Check figure print-width PPI (single/double col), missing asset paths, [H] overuse & subpanel synergy
python skills/eng-paper-figures/scripts/check_figures.py ./figures --column double
python skills/eng-paper-figures/scripts/check_figures.py main.tex --column single

# Check venue format, double-blind leaks, LaTeX .log overflows & PDF page limits
python skills/eng-paper-formats/scripts/check_format.py main.tex --venue elsevier
python skills/eng-paper-formats/scripts/check_format.py main.tex --venue ieee-ral --blind --log main.log --pdf main.pdf
~~~

## Verification

~~~bash
python -m unittest discover -s tests -v
~~~

The tests cover manuscript fixtures, scaffold collisions and unresolved content, numeric and citation checks, and the basic Markdown-to-Word round trip. Check compilation and rendered output separately with the target LaTeX project.

MIT License. See [LICENSE](LICENSE).
