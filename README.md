# Engineering Paper Writing Skills (eng-paper-skills)

English and Chinese Agent Skills for legged and wheeled-legged robots, dynamics and control, active suspension, snow mechanics, and deformable terrain. Use them for a single paragraph, a figure or table explanation, a manuscript outline, a LaTeX draft, or a point-by-point revision.

| Task | English | 中文 |
| --- | --- | --- |
| Start here | [eng-paper-en](skills/eng-paper-en/SKILL.md) | [eng-paper-zh](skills/eng-paper-zh/SKILL.md) |
| Paragraphs, language and figure interpretation | [Technical writing examples](skills/eng-paper-en/references/paragraph_and_evidence.md) | [段落、图文与证据实例](skills/eng-paper-zh/references/paragraph_and_evidence.md) |
| Annotated readings with source and scope | [English paper readings](skills/eng-paper-en/references/paper_examples.md) · [Further readings](skills/eng-paper-en/references/paper_examples_extended.md) · [Abstract readings](skills/eng-paper-en/references/abstract_readings.md) | [中文论文阅读实例](skills/eng-paper-zh/references/paper_examples.md) · [中文补读](skills/eng-paper-zh/references/paper_examples_extended.md) · [摘要与专题阅读](skills/eng-paper-zh/references/abstract_readings.md) |
| Draft and deliver | [LaTeX workflow and compilable example](skills/eng-paper-en/references/latex_workflow.md) | [图表、公式与排版](skills/eng-paper-zh/references/figures_tables_equations.md) |

## Evidence and venue

The original benchmark indexes contain 295 English and 15 Chinese journal papers. Historical profiles also draw on 6 Chinese engineering theses, 27 arXiv source trees, and related abstract and full-text analysis. The annotated guides cover 208 distinct works across the two language collections, with 102 English and 106 Chinese readings including thesis examples. Each entry gives a writing lesson and identifies the abstract, passage, or figure consulted. The counts for the original benchmark indexes describe the historical corpus. Use the [English venue profiles](skills/eng-paper-en/references/venue_profiles.md) and [中文体例基线](skills/eng-paper-zh/references/venue_profiles.md) as editorial defaults. Follow the target venue or school's current instructions for submission.

The skills distinguish simulation from physical tests, calibration from held-out evaluation, and measured findings from inferred mechanisms. The audit scripts flag potential issues for review. Verify the underlying claims, assets, and references in the actual manuscript.

## Install

~~~bash
npx skills add xstly9420/eng-paper-skills
~~~

For manual installation, copy the individual directories `skills/eng-paper-en` and `skills/eng-paper-zh` into the skill directory your client scans. This is commonly `~/.agents/skills/` for Codex and `~/.claude/skills/` for Claude Code. From a local checkout, use `npx skills add . --list` to preview discovery. Script commands below assume your current directory is the repository root. From an installed skill, use the installed path to its script.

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

中文转换脚本提供基础 Word 排版草稿，支持三线表、上角标引用、简单公式上下标和页码。Markdown 图片写成占位，复杂公式需要另行转换。交付前在 Word 复核。

Both scaffolds check all output paths before writing. `--force` permits replacing generated files. Use a new directory when the project contains material you want to preserve.

## Verification

~~~bash
python -m unittest discover -s tests -v
~~~

The tests cover manuscript fixtures, scaffold collisions and unresolved content, numeric and citation checks, and the basic Markdown-to-Word round trip. Check compilation and rendered output separately with the target LaTeX project.

MIT License. See [LICENSE](LICENSE).
