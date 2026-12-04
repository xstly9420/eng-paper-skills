# Engineering Paper Writing Skills (`eng-paper-skills`)

Language-separated, empirically calibrated Agent Skills for academic paper outlining, drafting, polishing, R1 revision, and automated pre-submission auditing in **legged/wheeled-legged robotics, control & dynamics modeling, active suspension, and snow/deformable terramechanics**.

Both skills are empirically calibrated on **205 domain-matched academic papers** (2010–2026; 192 English + 13 Chinese core journal papers) plus real peer-review diagnostics, and cleanly separated by language, rhetoric, citation standard, and publishing convention.

---

## Why Separate EN and ZH Skills?

Empirical structural & micro-craft mining across 205 papers shows fundamentally different writing regimes between English venues and Chinese core journals:

| Dimension | `eng-paper-en` (`EN-Robotics` n=138 / `EN-Mechanics` n=54) | `eng-paper-zh` (`ZH-Core` n=13) |
| :--- | :--- | :--- |
| **Title Style** | 11 words; 31.9% `Acronym: Subtitle` in robotics, 14.8% in mechanics | 23 chars; nearly 0% colon subtitles |
| **Abstract Rhythm** | 176–202 words in 8–8.5 single-function sentences | ~317 chars in 5 dense multi-clause sentences (80% with bilingual EN abstract) |
| **Literature Review** | 42.8% standalone `Related Work` in robotics; 56.1% citations sit in Intro | 100% embedded inside `0/1 引言` (37.5% citations in Intro) |
| **Discussion & Limits** | 20.3%–37.0% standalone Discussion; **61%–69%** explicit Limitations | 0% standalone Discussion; mechanism analysis embedded in Results |
| **Visuals, Eqs & Code** | 9–11 figs (~78% multi-panel), 21–28w captions, 13.5–27 eqs, 44.5% code/video | 13 figs (20% multi-panel), 12c captions, 1 table, GB/T 7714 (17 refs) |

---

## Repository Structure

```text
eng-paper-skills/
├── README.md
├── LICENSE
├── .gitignore
├── tests/
│   └── test_auditors.py           # Zero-dependency 9-suite test runner (.tex+\input/.bib/.md/.docx)
└── skills/
    ├── eng-paper-en/              # Pure English Skill (IEEE / Elsevier / Copernicus / arXiv LaTeX)
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── venue_profiles.md
    │   │   ├── section_formulas.md
    │   │   ├── figures_tables_equations.md
    │   │   ├── style_and_anti_ai.md
    │   │   ├── domain_guardrails.md
    │   │   ├── reviewer_checklist.md      # Includes R1 point-by-point rebuttal protocol
    │   │   └── benchmarks_en.md           # 192 curated EN domain benchmark papers
    │   ├── templates/
    │   │   ├── claim_evidence_matrix.md
    │   │   ├── ieee_ral_skeleton.tex
    │   │   └── mechanics_elsarticle_skeleton.tex
    │   └── scripts/
    │       └── audit_en.py                # Recursive \input{} + external .bib auditor
    └── eng-paper-zh/              # 纯中文核心期刊 Skill（机械工程学报/机器人/农业机械学报等）
        ├── SKILL.md
        ├── references/
        │   ├── venue_profiles.md
        │   ├── section_formulas.md
        │   ├── figures_tables_equations.md
        │   ├── style_and_anti_ai.md
        │   ├── domain_guardrails.md
        │   ├── reviewer_checklist.md      # 含中文期刊 R1 逐条修改说明规范
        │   └── benchmarks_zh.md           # 13 篇中文核心对口标杆文献
        ├── templates/
        │   ├── claim_evidence_matrix_zh.md
        │   └── zh_core_skeleton.md
        └── scripts/
            ├── audit_zh.py                # 零依赖中文质检脚本（支持 ZH-Core 与 ZH-Thesis 双赛道）
            └── md_to_zh_docx.py           # 零依赖 Markdown 转规范 Word 导出脚本（三线表+上角标）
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
# Audit single-file or multi-file (\input) LaTeX manuscripts with auto-detected .bib
python skills/eng-paper-en/scripts/audit_en.py main.tex --venue EN-Robotics

# Audit snow/soil/terramechanics manuscripts
python skills/eng-paper-en/scripts/audit_en.py main.tex --venue EN-Mechanics --bib refs.bib

# Audit Chinese core journal or Master's/PhD thesis drafts
python skills/eng-paper-zh/scripts/audit_zh.py manuscript.docx --venue ZH-Core
python skills/eng-paper-zh/scripts/audit_zh.py thesis.docx --venue ZH-Thesis

# Export Markdown draft to publication-ready Chinese Word (.docx with three-line tables & superscripts)
python skills/eng-paper-zh/scripts/md_to_zh_docx.py draft.md manuscript.docx

# Run the full 9-case verification suite
python tests/test_auditors.py
```

---

## License

MIT License — see [LICENSE](LICENSE).
