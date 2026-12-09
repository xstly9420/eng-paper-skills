# eng-paper-skills 交接

## 2026-12-04 写作能力升级

基于 GitHub `main` 的 `a72b137`。本地变更供安装或应用到仓库，远端和已有用户级安装未变更。

- 两个入口支持单节撰写、局部润色、读图和 R1 修回。完整稿件保留论点与证据账本。目标刊物或学校的现行体例优先，语料统计用作参考。
- 新增中英文段落与证据指南，以及 7 篇英文、5 篇中文的写法实例。记录可核对的节、图或摘要范围。保持原标杆统计不变。
- 英文补齐现稿 LaTeX 修订、模板选择、图表公式交叉引用、单位与参考文献流程。新增可编译图文案例，含同一组教学数据的时域曲线、指标公式、统计表及英文解释。机器人脚手架默认使用通用 IEEEtran 会议体例，RA-L 评审稿显式选择官方 ieeeconf 类，Elsevier 草稿使用 elsarticle。无需分发第三方类文件。
- 从脚手架及证据账本移除预填量化结果与示例论点，删除无证据的基金、利益冲突和数据开放承诺。待补内容保留为质检可识别的占位。中英文建稿会预检所有输出路径。
- 质检覆盖数值及单位完整匹配、中文实际引用编号、无图题的正文图号和滚动五年窗口。中文著录指导更新至 GB/T 7714-2025。

## 验证

- Windows 下 16 项 unittest 通过。两份技能入口通过 skill-creator 格式校验。独立试用英文 LaTeX 结果段、中文仿真讨论段，核对标签、单位和证据范围。修正试用发现的两个教学例细节。
- TeX Live 2026 实际编译 3 种脚手架、2 份独立模板及 1 个教学案例。RA-L 使用 IEEE RAS 提供的类文件，教学案例渲染检查了双面板、曲线、三线表及图表公式引用。
- 第一份未改的旧版代码可通过项目测试但不能生成 RA-L 评审稿 PDF。新版编译和稿件质检单独验证。

- 两个技能从 ZIP 解包后可被 npx 发现，已在隔离的 Codex 项目内安装并运行中英文脚手架。以原提交为基准应用补丁后，文件树与交付包一致。另已验证英文通用稿的 BibTeX 编译和正文引用。

## 后续维护

- 中文 Word 导出仍为基础排版。已有转换器将图链接写成占位，复杂公式要另行转换。用户的真实论文和目标模板仍需各自验证。
- 数值、引用及图题审稿器基于匹配规则，复核时应对照原始数据、原文和最终 PDF。历史语料统计本轮未重新采样。

## 2026-12-04 扩充精读与自主复审

- 在上一版 12 条基础上新增 30 条写法案例。现有 22 篇英文、20 篇中文，覆盖机器人控制与硬件、悬架与车辆动力学、雪力学与地面接触，并补了 3 个学位论文案例。标明所读正文、图表或摘要的范围，历史语料数量、比例和区间保持不变。
- 把拟合与留出、基准的可比性、失败工况、代表波形和重复统计、物理执行与仿真响应等写法落到两份段落指南。增加交付前证据复核，去掉与实际数据无关的强制加粗及统计格式约束。
- 自审复现并修复压力单位大小写混淆、密度与质量混淆、加速度单位不同拼写误报、LaTeX 短标签误匹配和缺失标签漏报，以及英文文本中罗马数字表号漏报。英文审稿器支持常见 ref、cref、subref 和 hyperref 引用。单位检查匹配常见写法，物理换算、语义一致性和宏生成标签仍需对照数据及编译结果。
- 18 项测试、两个技能清单验证和引用路径检查通过。新试写的英文结果段含 `siunitx` 单位和 `cleveref` 的图表引用，已实际编译并检查日志。中文试写核对了平板拟合与球足坡面仿真、未标定参数及机理假设的范围。
- 完整 ZIP 和基于 `a72b137` 的累积 Git 补丁为本轮交付。未更新 GitHub 或已有全局技能。Word 输出仍为基础排版。

## 2026-12-04 同步 GitHub

将扩充精读版同步到 GitHub 默认分支，发布内容包含 42 个带原文定位的案例、中英文写作指南、英文 LaTeX 工作流，以及通过测试的数值和引用质检。完整 ZIP 和以 a72b137 为基线的累积补丁与此版本对应。

## 2026-12-05 第二批中英文补读

- 新增英文 15 条和中文 15 条，合计 72 条（英文 37，中文 35）。新条目放在两套技能的补读参考文件中，由原案例入口导航。标明正文、图表或摘要的实际阅读定位。
- 新写作指南补充贯入数据窗口选择、完整曲线与剔除后结果对照、图像量的坐标约定，以及测量、估计和没有外部真值时的表述。效能、追踪和机理仍按证据层级写。
- 核对案例标题与地址去重、表格格式、参考文件链接及 README 数量。原有 18 项测试通过。本轮调整写作参考与说明文件，未改动脚手架或质检代码。

## 2026-12-05 扩充至每种语言 100 篇以上

- 新增 65 篇英文、71 篇中文写法笔记，按独立论文计数后，英文 102 篇、中文 106 篇。每个新增条目记录来源、实际阅读范围与具体写法。新增以可访问摘要为主，包含少量正文与图表定位。
- 两套技能从原案例页进入专题目录，README 同步双语入口和篇数。原 72 条阅读案例和既有标杆统计仍可查阅。本轮无删除。
- 核对三份阅读文件内的规范化题名、来源链接、表格列数和入口，确认英文、中文各超过 100 篇。18 项单元测试和两套技能清单验证通过。使用案例数和证据范围按阅读目录维护。将来引用具体实验前继续按源论文核查正文和图表。

## 2026-12-05 四功能拆分（中译英 + 期刊通用格式独立成章）

- 围绕“中文论文撰写、英文论文撰写、中文翻译成英文、期刊通用格式”四大模块新增两套独立技能：`skills/eng-paper-zh2en`（`translation_principles.md`、`domain_glossary_zh2en.md`、`bilingual_readings.md`、`chinglish_rewrites.md` 及 `scripts/audit_zh2en.py`）与 `skills/eng-paper-formats`（`publisher_matrix.md`、`ieee_guide.md`、`elsevier_copernicus_springer_mdpi.md`、`zh_journal_and_thesis_format.md` 及 `scripts/check_format.py`）。
- 实证依据：提取 9 篇中文核心/学位论文真实双语对照摘要（揭示一级学报中译英 1.5–3 倍拆句、约 0.57–0.61 英文词/汉字比例规律），结合 27 份真实 `.tex` 源码工程统计（`IEEEtran.bst`、CTAN/RAS `ieeeconf`、`booktabs` 与 `IEEEkeywords` 分布）。
- `eng-paper-en` 与 `eng-paper-zh` 主入口、`README.md` 与 `tests/test_auditors.py` 已补齐跨技能导航、格式预检、双盲脱敏与双语数值/边界核查用例，并将 4 套技能同步镜像至全局技能目录（不提前跳发 Release tag）。
- 续完四项实质优化与验证收尾：升级 `audit_zh2en.py` 支持反向幻觉数值（EN->ZH）、多单位等价与摘要作用域隔离校对；`bilingual_readings.md` 补充中英双语图题与 R1 审稿回复模式；`check_format.py` 支持 `.log` 未定义引用/`Overfull \hbox` 与 `.pdf` 页数预算校验，并在 `eng-paper-formats/templates/` 新增 Copernicus、Springer `sn-jnl`、MDPI 与中英文 R1 模板；`md_to_zh_docx.py` 支持本地 PNG/JPEG 零依赖自适应嵌入 OOXML；通过 23 项单元测试并同步全局目录（GitHub Actions CI 配置待补充 `workflow` 令牌权限后再单独推入）。
- 强化核心去 AI 味体系：深化 `eng-paper-en`/`eng-paper-zh` 的 `style_and_anti_ai.md`（六大 AI 骨架病、25+ 词汇黑名单、四步改写范例与终检清单）及 `eng-paper-zh2en/references/chinglish_rewrites.md` 反译膨胀规范；同步升级三个审计脚本的结构级 AI 检测（英文 `, thereby V-ing`/空洞升华/密集过渡词、`utilize`/`facilitate`；中文虚词套话/正文复读“首先…其次…”/机械对偶）并通过 24 项单元测试与真实语料复核。
- 补齐“去 AI 感不降格为口水话”学术语域护栏：在双语 `style_and_anti_ai.md`、`chinglish_rewrites.md` 与三套 `SKILL.md` 中加入“AI 腔 vs 口水话 vs 顶刊学术书面语”三向标尺并直接对标 208 篇高水平精读案例；在 `audit_en.py` 与 `audit_zh.py` 新增口语/随笔腔检测并通过 25 项单元测试及全局镜像同步。
- 校准长文密度阈值与补齐成段中译英：将 `audit_en.py` 去 AI 句式改为按千词密度触发、将 `audit_zh.py` 虚词拆分为严格词与高密度复现两档以消除长期刊/硕士论文误报；在 `eng-paper-zh2en/references/bilingual_readings.md` 新增方法、多通道结果与边界限定三组完整成段重构范例；在 `eng-paper-formats/SKILL.md` 索引全部模板位置，并通过 26 项单元测试与真实语料降噪复核。
- 吸收外部优秀学术 Skills 精选做法（`labarba/sciwrite`、`bahayonghang/academic-writing-skills`、`writing-anti-ai`、`K-Dense`）：在 `figures_tables_equations.md`（EN/ZH）与 `bilingual_readings.md` 新增四足波形/主动悬架/雪力学回线/控制框图“图后四步解图展开范式”；在三套去 AI 手册新增“四轮独立润色与最小 Diff 修订协议”；在 `audit_en.py` / `audit_zh.py` 新增句长节奏（Burstiness）与长定语“的”字连环检测；在 `eng-paper-formats` 补充主流出版商合规 AI 润色披露声明模板，并通过 27 项单元测试与全局同步。
- 专项治理 AI 防御性叠甲语句（`Defensive AI Hedging`）：在 `eng-paper-en`/`eng-paper-zh` 的 `style_and_anti_ai.md` 及 `eng-paper-zh2en/references/chinglish_rewrites.md` 新增“防御性起手式/空洞局限收尾/万能噪声甩锅/双重模糊叠甲”四类改写表并显式保留硬核物理边界；在 `audit_en.py`、`audit_zh.py`、`audit_zh2en.py` 新增独立 `WARN` 级防御性叠甲检测（`Defensive AI Hedging` / `AI防御性叠甲语句`），通过 28 项单元测试（0.955s OK）及 27 篇 arXiv `.tex` + 8 篇中文实证文本零误杀复核，并同步全局目录与 `main`。
- 2026-12-06 全仓库复审打磨与一区/二区顶刊扩充学习：修复 `SKILL.md` 四项对齐（修正 `eng-paper-zh` Word 插图实图嵌入说明、四套入口补齐图后四步解图/防AI叠甲/四轮修订与 AI 披露声明导航、模板链接可点击化）；校准 `audit_en.py` 的 `Mild Stylistic Filler`（按千词密度降噪，27 篇 arXiv 误报率由 20/27 降至 14/27）并扩展摘要量化单位识别（`kg`/`km/h`/`fps`/`N·m`/`rad/s`）；新增 **15 篇 2022–2025 年 CAS 一区/二区英文顶刊**（*Science Robotics*、*IEEE T-RO*、*IEEE/ASME TMECH*、*VSD*、*IEEE TVT*、*Cold Regions Sci. Technol.*、*IEEE RA-L*、*J. Terramechanics*）与 **8 篇中文一级学报**（《机械工程学报》《岩土工程学报》）精读条目，去重精读总库扩至 **231 篇（EN 117 + ZH 114）** 并在双语 `paragraph_and_evidence.md` 凝练 4 条一区/二区写法范式；通过 29 项单元测试、断链 0、隐私 0 与全局目录镜像同步。
- 2026-12-06 `/goal` 二轮深度打磨与一区/二区顶刊二批扩充：消除中英文修辞库自身禁用表达自相矛盾（`notably,` / `有效提升了` / `而非`）；扩展 `audit_zh.py` 摘要量化单位（`kg`/`km/h`/`fps`/`N·m`/`°C`/`℃`/`rad/s`/`kN`/`μm`）并在 `domain_glossary_zh2en.md` 扩充 11 条一区/二区核心动力学控制词条；继续研读并纳入 **14 篇 2022–2026 年 CAS 一区/二区英文顶刊**（*IEEE T-RO*、*IEEE/ASME TMECH*、*MMT*、*MSSP*、*IEEE T-IE*、*IEEE T-CST*、*The Cryosphere*、*J. Glaciology*、*Cold Regions Sci. Technol.*）与 **7 篇中文一级学报**（《自动化学报》《兵工学报》《控制与决策》《北京理工大学学报》），去重总库达 **252 篇（EN 131 + ZH 121）** 并升级双语 `paragraph_and_evidence.md` 至 6 条跨文献写作准则；通过 30 项单元测试（0.941s+）、全库 0 断链 0 隐私泄露、100% 全局镜像一致并推送 `main`。
- 2026-12-06 吸收双论文实战踩坑教训（Go2 雪坡 + Go2-W 主动悬架）固化脚本门禁与审稿防线：在 `audit_en.py`、`check_format.py` 与 `audit_zh.py` 新增 **脚本组装卫生**（重复 `\caption{Figure N.}` 前缀、嵌套 `\textbf`、裸写 `Fig./Table \d+`、同句 `et al.` 缺 `\cite`、`.csv/.json/.mat` 文件名与 `Diff.` 缩写残留）与 **二阶隐性弱起句**（`Table X shows` / `The preceding` / `Here we` / 同句双 `respectively` / 连三句 `We` / 中文`表 X 显示/的差值均为`/`上一节/这里我们`）检测；在双语 `domain_guardrails.md` 写入“防审稿质疑 6 问预审表”；在 `eng-paper-formats/SKILL.md` 新增 Word 导 PDF 200 PPI 防降采样与 `SHA256SUMS` / `citation-audit` 门禁；通过 **31 项单元测试**（`0.826s OK`）、27 篇 arXiv `.tex` + 8 篇中文实证复核、全库 0 断链 0 隐私、100% 全局镜像一致并推送 `main`。
- 2026-12-09 新增第 5 套独立技能 `skills/eng-paper-figures`（论文选图、仿真/实物截图、LaTeX/Word 插图排布与图文配合）：吸收 Abaqus 2026 CEL 实截流程（`EVF >= 0.50` 过滤、`Y=0` 纵剖/`PEEQ` 锁定色标）与 MuJoCo `snow_v2` 离屏渲染规范（机位光照锁定、仅渲染双线性平滑透明披露），结合 27 份真实 arXiv `.tex` 源码插图统计（256 张图：单栏 `figure` 66.8% / 跨双栏 `figure*` 33.2%，`.png` 141 / `.pdf` 131 / `.jpg` 31 / `.eps` 14）及 13 篇经核真文献（含 Rougier 2014 *PLOS Comput. Biol.*、*Science Robotics*、`ANYmal parkour`、*Machines* CEL 等）；写入 4 份参考指南与零依赖 `scripts/check_figures.py`（PNG/JPEG 印刷 PPI 校核、矢量检测、缺失图路径/`[H]` 滥用/子图互引校验，实测 8 张 Abaqus/MuJoCo 实截单栏 `457.1 PPI` 全 PASS）；同步接入 `README.md` 及相关 `SKILL.md` 导航，通过 **32 项单元测试**（`1.362s OK`）、0 断链 0 隐私与 5/5 全局镜像校验并推送 `main`。
- 2026-12-09 扩充 `eng-paper-figures` 文献学习样本量：将 `figure_text_synergy_and_examples.md` 从 13 篇扩增至 **37 篇经核真高水平文献**（2 篇可视化基准含 Crameri 2020 *Nature Communications* + 12 篇足/轮腿顶刊 + 10 篇雪力学/CEL/µCT/可变形地面顶刊 + 7 篇主动悬架与控制曲面顶刊 + 6 篇中文一级学报），并反向提炼 Crameri 感知均匀色标禁令（禁 `jet`/rainbow）、连拍图下方同步步态相甘特条、以及三阶段主动悬架视觉链（Pareto/三维调度面 -> PSD/Bode -> 含限位时域波形）；32/32 单测、全库断链/隐私检查与 5/5 全局镜像校验通过并推送 `main`。
- 2026-12-09 三轮双语视觉文献扩充（37 -> **57 篇**）与技能互连：继续纳入 **12 篇英文 Q1/Q2 顶刊**（*IJRR*、*IEEE T-RO*、*IEEE/ASME TMECH*、*IEEE RA-L*、*J. Terramechanics*、*J. Glaciology*、*Mech. Syst. Signal Process.*、*IEEE T-CST*、*Vehicle System Dynamics*）与 **8 篇中文一级学报**（《机械工程学报》2 篇、《控制理论与应用》2 篇、《振动与冲击》2 篇、《冰川冻土》1 篇、《力学学报》1 篇），累计 **43 篇英文 Q1/Q2 + 14 篇中文一级学报**；提炼“本构验证离散点对连续预测线”和“强约束/时滞/死区包络叠图”两条规则写入 `figure_selection_strategy.md`，补齐 `eng-paper-en` / `eng-paper-zh` 图表指南交叉导航与章节序号修正；全部测试、断链、隐私与全局镜像校验通过后推送 `main`。
- 2026-12-09 新增“论文题目与大小章节标题”双语实证规范与自动质检：基于 **229 篇英文 Q1/Q2 题名**（中位 `12.0` 词、仅 `3.9%` `A Study on...` 弱起手、仅 `0.4%` `Novel/Comprehensive`）与 **120 篇中文一级学报题名**（中位 `20.5` 字、`0%` 冒号、超六成删去“……的研究”），新建中英文 `titles_and_headings.md`（含三大领域题名公式、IEEE/*Sci. Robot.*/Elsevier/中文期刊与学位论文一级大章蓝图及排比二三级小节树），补齐 `eng-paper-zh2en` 标题去膨胀对译规范，并在 `audit_en.py` / `audit_zh.py` 新增“弱/虚词题名 + 末尾句号 + 空泛光杆小节名 + 超长标题”自动检查，通过 **33 项单元测试** 并同步全局镜像与 `main`。
