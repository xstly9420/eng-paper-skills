---
name: eng-paper-zh
description: 面向四足机器人、轮腿主动悬架、控制与多体动力学建模、雪地/可变形地面力学方向的中文核心期刊与一级学报（`ZH-Core`）及工学硕博学位论文（`ZH-Thesis`）写作技能。覆盖 Word 一键排版导出（三线表与上角标引用）与 GB/T 7714-2015 文献规范，提供四阶段门禁起草、去 AI 腔润色及本地质检脚本。
---

# Eng-Paper-Zh（中文工科核心期刊论文写作技能）

面向**四足机器人步态与控制、轮腿主动悬架、多体动力学建模、雪地/地面力学**的阶段门禁型中文核心期刊写作技能，参数基线校准自中文机器人与机械一级学报实证语料（2020–2026）。

---

## 一、中文双赛道路由（`ZH-Core` vs `ZH-Thesis`）

动笔前先选定赛道并切换对应质检参数（详见 `references/venue_profiles.md`）：
- **`ZH-Core`（核心期刊/一级学报，n=15）**：23 字无冒号题、319 字 5 长复句摘要、4–5 关键词、综述融入“0/1 引言”、无独立讨论节、13 图 / 1.5 表、GB/T 7714 16 篇（一级学报建议 18–28 篇）、78.6% 附英文摘要。
- **`ZH-Thesis`（工学硕博学位论文，n=6）**：20 字无冒号题、850 字（710–1331 字）分章摘要、6 章结构（第 1 章绪论单设文献综述）、按章编号（`图 2-1` / `表 3-2`，中位 77 图 / 13.5 表）、62.5 篇文献（硕士 42–70+ 篇）。

---

## 二、四阶段门禁工作流

禁止跳过门禁直接盲写全文；逐门禁确认后推进：

### Gate 1：需求采集与边界锁定
- 确认目标刊物（如《机械工程学报》《机器人》《农业机械学报》）、交付格式（Word `.docx` / Markdown）、已有仿真与实物试验数据范围。
- 必读：`references/venue_profiles.md` 与 `references/domain_guardrails.md`。

### Gate 2：章节大纲与“论点—证据”账本
- 使用脚手架脚本一键生成对应赛道骨架与账本文件（支持 `--venue ZH-Core | ZH-Thesis`）：
  ```bash
  python scripts/scaffold_zh.py path/to/proj --venue ZH-Thesis --title "学位论文题目"
  ```
- 逐条填写 `claim_evidence_matrix_zh.md` 论点绑定表：
  `| 论点编号 | 核心科学/工程论点 | 支撑图/表/公式 | 数据来源（仿真/样机/文献） | 边界（拟合组 vs 留出组） |`

### Gate 3：分节撰写（Word / Markdown）
- 按需加载 `references/section_formulas.md`、`references/rhetoric_phrasebook.md` 与 `references/style_and_anti_ai.md`。
- 工程推导顺序固定：**物理含义 → 输入—处理—输出信号链 → 坐标系与物理假设 → 动力学/控制方程与单位**。

### Gate 4：本地质检、Word 一键排版与跨技能联动
1. 运行中文专用零依赖质检脚本（支持 `--venue ZH-Core` 或 `--venue ZH-Thesis`，含摘要—正文数值一致性与符号规范核查）：
   ```bash
   python scripts/audit_zh.py path/to/manuscript.docx --venue ZH-Core
   ```
2. 若草稿为 Markdown，可直接一键导出带三线表、居中 `$$...$$` 公式块、有序/无序列表、页脚页码与上角标引用的规范 Word（`.docx`）：
   ```bash
   python scripts/md_to_zh_docx.py path/to/manuscript.md path/to/output.docx
   ```
3. 逐条消除 `FAIL` 与 `WARN`（摘要泄密、摘要与正文数字不一致、数学符号混用、未清理占位符、禁用冒号、AI 套话、代码枚举名）。
4. 对照 `references/reviewer_checklist.md` 自查，并按需联动调用 `citation-audit`、`paper-figure`、`peer-review`。

---

## 三、不可妥协的硬红线

1. **零编造**：严禁编造参考文献、卷期页码、DOI、基金项目编号、实验数值或样本量；缺失数据显式标 `[待补实测数据]`。
2. **领域物理边界**（`references/domain_guardrails.md`）：
   - 压板/锥贯入/雪胎试验参数不可直接冒充四足球形足端标定值；
   - 残余足印深、瞬时动态沉陷与足端接触力三者严格区分；
   - 未标定机载力估测信号不可作三维物理真值；
   - 拟合组与留出验证组严格隔离；仿真斜坡结果不可暗示为实机斜坡实测。
3. **行文红线**（`references/style_and_anti_ai.md`）：
   - 结果段首句结论先行，图号置句尾括号，禁用“图 X 展示了……”开头；
   - 禁止逐格复读表格与图注，禁止写修 Bug 式开发日志语；
   - 禁用代码变量名（`bottom_hit`、`diff`）、易混词（雪压实程度勿写“饱和度”）及“不是 A 而是 B”句式。

---

## 四、参考文件路由表（按需读取）

| 使用场景 | 对应文件（相对本技能目录） |
| :--- | :--- |
| 中文核心与硕博学位论文双轨基线及排版规范 | `references/venue_profiles.md` |
| 从题目到参考文献 01–11 节公式、结构拆解与改写 | `references/section_formulas.md` |
| 摘要压缩、破题转折、结论先行及去 AI 腔句型修辞库 | `references/rhetoric_phrasebook.md` |
| 插图、图题、三线表与公式符号写作规范 | `references/figures_tables_equations.md` |
| 顶刊中文行文规范、去 AI 腔词表与术语纠偏 | `references/style_and_anti_ai.md` |
| 四足/轮腿/主动悬架/雪地力学物理与实验边界红线 | `references/domain_guardrails.md` |
| 国内一级学报外审专家高频质疑自查清单 | `references/reviewer_checklist.md` |
| 中文核心期刊对口标杆文献清单（15 篇） | `references/benchmarks_zh.md` |
| Gate 2 中文“论点—证据”账本模板 | `templates/claim_evidence_matrix_zh.md` |
| 中文一级学报完整撰稿骨架（含双语摘要与文献示例） | `templates/zh_core_skeleton.md` |
| 工学硕士学位论文 6 章完整撰稿骨架 | `templates/zh_thesis_skeleton.md` |
| 中文双轨项目目录脚手架生成器 | `scripts/scaffold_zh.py` |
| 零依赖中文稿件质检脚本（支持 `ZH-Core` / `ZH-Thesis`） | `scripts/audit_zh.py` |
| 零依赖 Markdown 转 Word 导出脚本（三线表+公式+列表+页码） | `scripts/md_to_zh_docx.py` |
