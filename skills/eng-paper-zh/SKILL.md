---
name: eng-paper-zh
description: 撰写、润色和审查四足与轮腿机器人、控制与动力学、主动悬架、雪地及可变形地面方向的中文工科论文和学位论文。适用于摘要与引言、段落重组、方法与公式表述、曲线和图表分析、图题与双语摘要、审稿回复，以及 Markdown 转 Word 草稿和投稿前质检。Use for Chinese engineering manuscripts in these fields.
---

# 中文工科论文写作

先按用户指定的章节、稿件格式和目标刊物或学校的现行要求工作。没有明确模板时，使用 [中文期刊与学位论文基线](references/venue_profiles.md) 辅助判断。历史语料中的字数、章节、图表数量只用于参考。

## 按实际请求进入

| 任务 | 优先查阅 |
| --- | --- |
| 列提纲、写摘要、引言、方法或讨论 | [逐节写法](references/section_formulas.md)、[题目与大小章节标题](references/titles_and_headings.md)、[段落与证据写法](references/paragraph_and_evidence.md) |
| 中文润色、重新分段、增强逻辑 | [段落与证据写法](references/paragraph_and_evidence.md)、[行文与术语](references/style_and_anti_ai.md) |
| 解读示意图、波形、对比表或写图题 | [图表与公式](references/figures_tables_equations.md)（含图后四步展开范式）、[段落与证据写法](references/paragraph_and_evidence.md) |
| 选图决策、Abaqus/MuJoCo/实拍截图、插图排布与图文协同 | 调用配套技能 `eng-paper-figures`（选图矩阵、实截协议、`check_figures.py` PPI 校验） |
| 投稿前审查或逐条回复审稿人 | [外审自查与修回](references/reviewer_checklist.md)、[交付前复核](references/paragraph_and_evidence.md#交付前复核) |
| 学习同类中文论文的表达方式 | [按领域分类的论文和图节](references/paper_examples.md)，对比同类写法与不同证据组织方式 |
| 将中文论文/摘要结构化翻译为英文 | 调用配套技能 `eng-paper-zh2en`（句法拆解、术语避坑与中英数值一致性核查） |
| 核对多刊物通用格式或双盲脱敏 | 调用配套技能 `eng-paper-formats`（IEEE / Elsevier / MDPI / 中文一级学报与学位论文格式预检） |

用户只给一段、一个图或一条审稿意见时，直接完成该项。写完整稿件时先确定目标、材料和证据边界，再列章节论证顺序并建立[论点与证据账本](templates/claim_evidence_matrix_zh.md)。涉及建模、控制、标定与实测时参考[专业边界](references/domain_guardrails.md)。

## 写作取舍

- 一段回答一个工程问题。比较段优先写发现，方法段可以先交代受力、输入与输出，复杂多子图可以先说明阅读顺序。工况、问题或证据角色改变时再分段。
- 结果段交代比较对象、指标、工况和对应子图。用少量数字说明变化幅度，把完整对比留给表。拐点、振荡或异常先说明出现在哪条曲线和哪个区间，再依据同步观测或对照试验决定能写到何种机理强度。
- 典型波形用于说明过程，重复试验统计用于说明结果的稳定程度。写清误差带、样本数和分母的含义，保留会改变结论的失败工况与代价。
- 公式前说明要计算什么，以及坐标系和符号约定。公式后解释关键项的物理作用、量纲和适用条件。若方法文稿确实需要接口信息，给出频率、信号维度、方向或约束，并解释它们如何影响结论。
- 拟合组与留出组、软件仿真与台架试验、估算量与物理真值均须在表述中注明。参考文献和实验数值以来源为准。缺失材料用 `[待补实测数据]` 或明确的待核项占位。
- 中文正文、英文摘要、图题和正文引用应使用同一工况、指标和验证边界。术语可按 [修辞实例](references/rhetoric_phrasebook.md) 改写，避免逐句直译。
- **彻底去 AI 感且保持顶刊语域（最高优先级）**：按[行文与去 AI 手册](references/style_and_anti_ai.md)的**四轮最小 Diff 修订协议**，清除空泛虚词、“需要说明的是/受随机干扰影响/有待进一步深入研究”等 **AI 防御性叠甲语句**、正文复读“首先…其次…最后…”与机械对偶，删去段末空洞总结；同时严禁滑向“挺稳/效果很好/搞了/压下去”等口水话，语言质感直接对标[高水平论文精读实例](references/paper_examples.md)。

## 建稿、导出与核对

- 用技能目录内的 `scripts/scaffold_zh.py` 创建 Markdown 草稿和证据账本。用 `scripts/audit_zh.py` 检查 `.md` 或 `.docx`。两者均接受 `--venue ZH-Core` 或 `--venue ZH-Thesis`。Python 3.10 或更高版本。
- `scripts/md_to_zh_docx.py` 提供基础排版草稿，支持三线表、上角标引用、简单上下标、本地 PNG/JPEG 图片自适应嵌入（路径不存在时写占位）与页码；复杂矩阵公式需另行转换。交付前在 Word 复核图片、公式、跨页表格和图文位置。
- 逐条处理证据、引用和占位问题。对字数、句式等编辑告警，结合刊物模板和实际段落功能判断。用 [标杆索引](references/benchmarks_zh.md) 查候选文献，用带原文定位的例子学习写法。
