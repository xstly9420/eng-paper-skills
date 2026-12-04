# Engineering Paper Writing Skills (`eng-paper-skills`)

Language-separated, empirically calibrated Agent Skills for academic paper outlining, drafting, polishing, R1 revision, and automated pre-submission auditing in **legged/wheeled-legged robotics, control & dynamics modeling, active suspension, and snow/deformable terramechanics**.

Both skills are empirically calibrated on **310 domain-matched academic papers** (2010–2026; 295 English + 15 Chinese core journal papers, plus 6 Chinese engineering theses, 27 real arXiv `.tex` trees, and real peer-review diagnostics), and cleanly separated by language, rhetoric, citation standard, and publishing convention.

---

## Why Separate EN and ZH Skills?

Empirical structural & micro-craft mining across **310 papers** (plus **283 English abstracts** and **130 full texts**) shows fundamentally different writing regimes between English venues and Chinese core journals / theses:

| Dimension | `eng-paper-en` (`EN-Robotics` n=237 / `EN-Mechanics` n=58) | `eng-paper-zh` (`ZH-Core` n=15 / `ZH-Thesis` n=6) |
| :--- | :--- | :--- |
| **Title Style** | 10–11 words; 35.4% `Acronym: Subtitle` in robotics, 15.5% in mechanics | 20–23 chars; 86.7%–100% causal phrases (no colons) |
| **Abstract Rhythm** | 175.5–196.5 words in 8 single-function sentences | `ZH-Core`: 319 chars (5 dense sentences) · `ZH-Thesis`: 850 chars (14 sentences) |
| **Literature Review** | 47.3% standalone `Related Work` in robotics; 56.1% citations sit in Intro | Embedded in `0/1 引言` (41.7% citations) or Chapter 1 (`绪论`) |
| **Discussion & Limits** | 21.9%–34.5% standalone Discussion; **58.6%–70.3%** explicit Limitations | Embedded mechanism & bounded scope discussion in Results / Conclusion |
| **Visuals, Eqs & Code** | 8–10.5 figs (~78% multi-panel), 26w captions, 14–24.5 eqs, 46.6% code/video | `ZH-Core`: 13 figs, 1.5 tbls, 16 refs · `ZH-Thesis`: 77 figs, 13.5 tbls, 62.5 refs |

---

## Repository Structure

```text
eng-paper-skills/
├── README.md
├── LICENSE
├── .gitignore
├── tests/
│   └── test_auditors.py           # Zero-dependency 14-suite test runner (.tex+\input/.bib/.md/.docx)
└── skills/
    ├── eng-paper-en/              # Pure English Skill (IEEE / Elsevier / Copernicus / arXiv LaTeX)
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── venue_profiles.md
    │   │   ├── section_formulas.md
    │   │   ├── rhetoric_phrasebook.md     # 283-abstract move stats, connectors & LaTeX stack
    │   │   ├── figures_tables_equations.md
    │   │   ├── style_and_anti_ai.md
    │   │   ├── domain_guardrails.md
    │   │   ├── reviewer_checklist.md      # Includes R1 point-by-point rebuttal protocol
    │   │   └── benchmarks_en.md           # 295 curated EN domain benchmark papers
    │   ├── templates/
    │   │   ├── claim_evidence_matrix.md
    │   │   ├── ieee_ral_skeleton.tex
    │   │   └── mechanics_elsarticle_skeleton.tex
    │   └── scripts/
    │       ├── audit_en.py                # Recursive \input{}, BibTeX-key, booktabs & siunitx-aware auditor
    │       └── scaffold_en.py             # Modular LaTeX project scaffolder
    └── eng-paper-zh/              # 纯中文核心期刊与学位论文 Skill（机械工程学报/机器人/硕士学位论文等）
        ├── SKILL.md
        ├── references/
        │   ├── venue_profiles.md
        │   ├── section_formulas.md
        │   ├── rhetoric_phrasebook.md     # 中文高频工程句型库与去 AI 腔替代表
        │   ├── figures_tables_equations.md
        │   ├── style_and_anti_ai.md
        │   ├── domain_guardrails.md
        │   ├── reviewer_checklist.md      # 含中文期刊 R1 逐条修改说明规范
        │   └── benchmarks_zh.md           # 15 篇中文核心对口标杆文献
        ├── templates/
        │   ├── claim_evidence_matrix_zh.md
        │   ├── zh_core_skeleton.md
        │   └── zh_thesis_skeleton.md      # 6 章工学硕士学位论文完整骨架
        └── scripts/
            ├── audit_zh.py                # 零依赖中文质检脚本（含 GB/T 7714 序号引用闭环、双赛道与防误报图题校核）
            ├── md_to_zh_docx.py           # 零依赖 Markdown 转规范 Word（三线表+行内/块级公式上下标+列表+页码）
            └── scaffold_zh.py             # 中文双轨项目脚手架生成器
```

---

## Installation

Compatible with Antigravity, Claude Code, Codex CLI, Cursor, and any [Agent Skills](https://agentskills.io) runner.

```bash
npx skills add xstly9420/eng-paper-skills
```
Or clone manually into `~/.agents/skills/` (or `~/.claude/skills/`).

---

## Quick Usage

```bash
# Scaffold a modular LaTeX or Chinese manuscript project
python skills/eng-paper-en/scripts/scaffold_en.py ./my_paper --venue EN-Robotics --title "Paper Title"
python skills/eng-paper-zh/scripts/scaffold_zh.py ./my_thesis --venue ZH-Thesis --title "学位论文题目"

# Audit single-file or multi-file (\input) LaTeX manuscripts with auto-detected .bib
python skills/eng-paper-en/scripts/audit_en.py main.tex --venue EN-Robotics

# Audit snow/soil/terramechanics manuscripts
python skills/eng-paper-en/scripts/audit_en.py main.tex --venue EN-Mechanics --bib refs.bib

# Audit Chinese core journal or Master's/PhD thesis drafts
python skills/eng-paper-zh/scripts/audit_zh.py manuscript.docx --venue ZH-Core
python skills/eng-paper-zh/scripts/audit_zh.py thesis.docx --venue ZH-Thesis

# Export Markdown draft to publication-ready Chinese Word (.docx with three-line tables, centered math, lists & page footer)
python skills/eng-paper-zh/scripts/md_to_zh_docx.py draft.md manuscript.docx

# Run the full 14-case verification suite
python tests/test_auditors.py
```

---

## License

MIT License — see [LICENSE](LICENSE).
