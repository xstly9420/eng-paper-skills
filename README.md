# Engineering Paper Writing Skills (`eng-paper-skills`)

Language-separated, empirically calibrated Agent Skills for academic paper outlining, drafting, polishing, and automated pre-submission auditing in **legged/wheeled-legged robotics, control & dynamics modeling, active suspension, and snow/deformable terramechanics**.

Both skills are empirically calibrated on **124 domain-matched academic papers** (2010–2026; 111 English + 13 Chinese core journal papers) and cleanly separated by language, rhetoric, citation standard, and publishing convention.

---

## Why Separate EN and ZH Skills?

Empirical structural & micro-craft mining across 124 papers shows fundamentally different writing regimes between English venues and Chinese core journals:

| Dimension | `eng-paper-en` (`EN-Robotics` n=73 / `EN-Mechanics` n=38) | `eng-paper-zh` (`ZH-Core` n=13) |
| :--- | :--- | :--- |
| **Title Style** | 11 words; 28.8% `Acronym: Subtitle` in robotics, 7.9% in mechanics | 23 chars; nearly 0% colon subtitles |
| **Abstract Rhythm** | 175–213 words in 8–9 single-function sentences | ~317 chars in 5 dense multi-clause sentences (80% with bilingual EN abstract) |
| **Literature Review** | 34.2% standalone `Related Work` in robotics; 56.1% citations sit in Intro | 100% embedded inside `0/1 引言` (37.5% citations in Intro) |
| **Discussion** | 26.0% (`EN-Robotics`) to 39.5% (`EN-Mechanics`) standalone | 0% standalone; folded into analysis/conclusion |
| **Visuals & Eqs** | 10–12 figs (71%–81% multi-panel), 19–24w captions, 11–28 eqs, 44.4% code/video | 13 figs (20% multi-panel), 12c captions, 1 table, GB/T 7714 (17 refs) |

Mixing bilingual rules in one prompt degrades phrasing, citation formatting, and length calibration. Separating them keeps each skill lean, idiomatic, and conflict-free.

---

## Repository Structure

```text
eng-paper-skills/
├── README.md
├── LICENSE
├── .gitignore
├── tests/
│   └── test_auditors.py           # Zero-dependency end-to-end test suite (.tex/.bib/.md/.docx)
└── skills/
    ├── eng-paper-en/              # Pure English Skill (IEEE / Elsevier / Copernicus / arXiv LaTeX)
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── venue_profiles.md
    │   │   ├── section_formulas.md
    │   │   ├── figures_tables_equations.md
    │   │   ├── style_and_anti_ai.md
    │   │   ├── domain_guardrails.md
    │   │   ├── reviewer_checklist.md
    │   │   └── benchmarks_en.md   # 111 curated EN domain benchmark papers
    │   ├── templates/
    │   │   ├── claim_evidence_matrix.md
    │   │   ├── ieee_ral_skeleton.tex
    │   │   └── mechanics_elsarticle_skeleton.tex
    │   └── scripts/
    │       └── audit_en.py        # Zero-dependency EN manuscript + external .bib auditor
    └── eng-paper-zh/              # 纯中文核心期刊 Skill（机械工程学报/机器人/农业机械学报等）
        ├── SKILL.md
        ├── references/
        │   ├── venue_profiles.md
        │   ├── section_formulas.md
        │   ├── figures_tables_equations.md
        │   ├── style_and_anti_ai.md
        │   ├── domain_guardrails.md
        │   ├── reviewer_checklist.md
        │   └── benchmarks_zh.md   # 13 篇中文核心对口标杆文献
        ├── templates/
        │   ├── claim_evidence_matrix_zh.md
        │   └── zh_core_skeleton.md
        └── scripts/
            └── audit_zh.py        # 零依赖中文稿件质检脚本（.md/.docx/.tex）
```

---

## Installation

Compatible with Antigravity, Claude Code, Codex CLI, Cursor, and any [Agent Skills](https://agentskills.io) runner.

### Option 1: Skills CLI
```bash
npx skills add xstly9420/eng-paper-skills
```

### Option 2: Manual Clone
```bash
git clone https://github.com/xstly9420/eng-paper-skills.git
cp -r eng-paper-skills/skills/eng-paper-en ~/.agents/skills/
cp -r eng-paper-skills/skills/eng-paper-zh ~/.agents/skills/
# For Claude Code only: copy into ~/.claude/skills/
```

---

## Quick Usage

### English Manuscripts (`eng-paper-en`)
- Prompt your agent: *"Use `eng-paper-en` to design the Claim-Evidence Matrix and draft Section III in LaTeX for IEEE RA-L."*
- Run automated pre-submission audit (auto-detects `\bibliography{...}` or accepts `--bib`):
  ```bash
  python skills/eng-paper-en/scripts/audit_en.py path/to/paper.tex --venue EN-Robotics
  # Or for snow/soil/terramechanics journals:
  python skills/eng-paper-en/scripts/audit_en.py path/to/paper.tex --venue EN-Mechanics --bib refs.bib
  ```

### 中文核心期刊 (`eng-paper-zh`)
- 提示词示例：*“启用 `eng-paper-zh` 帮我按《机械工程学报》规范撰写摘要与引言，并校验论点—证据矩阵。”*
- 运行中文稿件一键质检：
  ```bash
  python skills/eng-paper-zh/scripts/audit_zh.py path/to/manuscript.docx
  ```

### Run Automated Verification Suite
```bash
python tests/test_auditors.py
```

---

## Core Design Principles

1. **Stage-Gated Drafting**: Intake & Venue Lock → Outline & Claim-Evidence Matrix → Section-by-Section Drafting → Automated Audit.
2. **Progressive Disclosure**: Lean `SKILL.md` entrypoints (<150 lines); section templates and domain guardrails load only when needed.
3. **Physical & Experimental Guardrails**: Enforces Input–Processing–Output signal-chain clarity, strict separation of fitted vs. holdout groups, calibration scope boundaries (e.g., bevameter/cone/ski data vs. spherical robot feet), and uncalibrated onboard sensor limits.
4. **Zero-Dependency Local Auditing (v2)**: Pure Python 3 standard-library scripts verify title/abstract/reference bounds (including external `.bib` auto-detection and `.docx` parsing), catch leaked citation tags (`[1]`, `Fig. 1`) in abstracts, check orphan figures/terse captions, inspect Intro citation density and ZH bilingual abstracts, detect Abstract–Conclusion copy-paste overlap, strip AI clichés, and flag code identifiers (`bottom_hit`, `diff`).

---

## License

MIT License — see [LICENSE](LICENSE).
