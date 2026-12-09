# Figure–Text Synergy & Verified Q1/Q2 Visual Casebook

A strong figure is wasted if the caption duplicates panel labels without physics, or if the body text jumps out of order (`(c)` before `(a)`). This guide links visual layout, self-contained captions, and prose flow cleanly—backed by verified visualization literature and top Q1/Q2 domain papers.

---

## 1. Three Rules of Figure–Text Synergy

1. **Match Subpanel Reading Order (`(a) -> (b) -> (c)`) to Narrative Sequence**:
   - Arrange panels in the exact logical order the prose argues them: e.g., `(a)` setup/geometry -> `(b)` peak stage / calibration -> `(c)` steady stage / holdout failure -> `(d)` summary sweep. Never ask the reader to start in `(c)` before explaining `(a)`.
2. **Pair Qualitative Visuals with Synchronized Quantitative Evidence**:
   - *Photos, CEL contours, and MuJoCo snapshots prove **what** happened geometrically* (bow wave, knee penetration, foothold choice).
   - *Paired curves and tables prove **how much** and **for how long*** (`mean ± std`, `n`, peak force, settle time). Put exact paired metrics in adjacent prose clauses rather than leaving a snapshot unquantified.
3. **Strict Terminology & Symbol Lock**:
   - Every symbol, color label, and unit inside figure legends (`PEEQ`, `capON`, `R-only`, `5D`) must match body prose and equations character-for-character. Never introduce raw `.csv` filenames or un-expanded code tokens (`bottom_hit`, `Diff.`) inside titles or legends.

---

## 2. Self-Contained Caption Blueprints (EN & ZH)

A reviewer scanning only figures and captions must grasp: **what is shown + exact operating/solver parameters + statistical/visual scale definition** (without subjective praise like `远低于100%` or `clearly superior`).

### Simulation Contour / Cross-Section Caption (Abaqus CEL Example)
- **EN**: `Vertical Y=0 cross-section of Eulerian snow domain (EVF >= 0.50) during Stage 2 steady drag (dx = 4 mm core, t = 2.00 s, stroke 80 mm), showing frontal bow-wave pileup and locked equivalent plastic hardening pressure PEEQ ∈ [0, 15 kPa].`
- **ZH**: `Stage 2 稳态拖滑（t = 2.00 s，滑移行程 80 mm）下 Y = 0 纵剖面雪体分布（EVF >= 0.50 滤除空气域）与等效应变硬化压力云图（PEEQ 色标锁定 0–15 kPa），展示前方推雪隆起与犁沟压实塑性区。`

### Controlled A/B Render Caption (MuJoCo Example)
- **EN**: `Locked-camera offscreen simulation comparison on 8 deg soft snow (PRESET_ZHU2025_V2, dt = 0.5 ms, dx = 4 mm grid with render-only 3x bilinear hfield smoothing) at t = 1.50 s: (a) shin capsules disabled (capOFF, sinkage 185.7 mm, pitch 9.70 deg); (b) continuous shin projection enabled (capON, sinkage 172.8 mm, pitch 1.73 deg).`
- **ZH**: `相同机位与光照下 8° 哈尔滨软雪（PRESET_ZHU2025_V2，求解网格 dx = 4 mm，仅可视化渲染采用 3× 双线性平滑）在 t = 1.50 s 时刻的对照仿真：（a）关闭小腿胶囊体（capOFF）出现前倾失稳与膝下穿模（俯仰角 9.70°）；（b）开启连续投影小腿（capON）形成连续护胫雪槽并稳定机身（俯仰角 1.73°）。`

### Hardware Filmstrip + Logged Trace Caption
- **EN**: `Sequential filmstrip (a, Δt = 0.40 s) and synchronized body pitch / rear-foot slip traces (b–c) of the quadruped traversing a 12 deg compacted snow ramp at 0.8 m/s (peak slip shaded).`
- **ZH**: `四足样机以 0.8 m/s 通过 12° 压实雪坡的时序连拍序列（a，间隔 Δt = 0.40 s）与同步记录的机身俯仰角/后足滑移率曲线（b–c）。`

---

## 3. Verified Literature Visual Casebook (13 Top Sources)

| Verified Source & Visual Type | How the Paper Selected, Framed & Paired Figures | Direct Action for Your Paper |
| :--- | :--- | :--- |
| [Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833) (*PLOS Comput. Biol.*, 2014) | Core visualization science rules: message before plot, adapt to print column width, self-contained captions, strip chartjunk, prefer direct labels over crowded legends. | Decide claim first, eliminate redundant gridlines/frames, test legibility at exact column print size. |
| [ANYmal parkour: Learning agile navigation for quadrupedal robots](https://doi.org/10.1126/scirobotics.adi7566) (*Science Robotics*, 2024, CAS Q1) | Uses clean multi-obstacle parkour sequences paired with skill-switching indicators and trajectory overlays up to 2 m/s hardware runs. | Use left-to-right obstacle sequences with minimal overlaid phase markers when proving multi-skill transitions. |
| [Learning robust perceptive locomotion in the wild](https://doi.org/10.1126/scirobotics.abk2822) (*Science Robotics*, 2022, CAS Q1) | Captures degraded outdoor scenes (`snow`, `water`, occlusion) beside sensor-attention / gait adaptation plots across an Alpine hike. | Show visual evidence of real terrain hazards (`snow`/`reflectance`) next to proprioceptive recovery signals. |
| [Walking in Mud: Modeling, Control, and Experiments](https://doi.org/10.1109/tmech.2025.3560588) (*IEEE/ASME TMECH*, 2025, CAS Q1) | Pairs instrumented mud-tank (`12 cm`, `0.35` water/solid) hardware shots of baseline stall vs. six staged controllers with quantitative energy bars (`4.42x` lower). | Pair baseline stuck/failure hardware frames directly against proposed traversal alongside bar summaries of energy cost. |
| [Keep Rollin' – Wheeled Quadrupedal Whole-Body Control](https://arxiv.org/pdf/1809.03557#page=7) (Figs. 6–7) | Separates trajectory tracking curves (desired vs. optimized vs. measured) cleanly from hardware maneuver photo sequences. | Use photo strips to prove task completion and logged plots for quantitative error; never infer mm/deg precision from photos alone. |
| [Simulation of Load–Sinkage & Parameter Inversion of Snow via CEL](https://doi.org/10.3390/machines13010008) (*Machines*, 2024/2025) | Pairs Abaqus CEL load-sinkage field plots across plate sizes (`D=10/14/18 cm`) with matching experimental vs. CEL curves (`r = 0.87–0.979`). | Compare CEL cross-section contours at fixed depth/time directly against experimental plate-loading curves under identical scale bars. |
| [Bevameter pressure-sinkage testing on snow](https://doi.org/10.1016/j.coldregions.2024.104187) (*Cold Regions Sci. Technol.*, 2024, CAS Q2) | Contrasts rectangular vs. circular plate geometries and plots thickness-to-sinkage regimes pinpointing hard-base interference (`< 5x` max sinkage). | Draw physical geometric equivalence clearly beside pressure-sinkage plots and mark substrate-thickness limits directly on the curve. |
| [Revisiting snow settlement with microstructural knowledge](https://tc.copernicus.org/articles/20/1257/2026/) (*The Cryosphere*, 2026, CAS Q1, Figs. 2–5) | Orders visuals strictly along argument: microstructure map -> boundary-condition sketch -> transient stress–strain regimes -> across-specimen parameter inset. | Sequence figures from sample geometry -> boundary load -> transient trace -> summary trend; use clean insets over dual y-axes. |
| [Cone Penetration in Snow Using X-Ray Tomography](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2020.00063/full) (Figs. 1 & 7) | Separates rig sketch from grain-scale density-change contour + normalized radial displacement vectors. | Normalize coordinate axes on contour/vector fields and disclose whether fields come from imaging, averaging, or FEA cut planes. |
| [Optimal Hardware & Control Co-Design for Active Suspension](https://www.mdpi.com/2075-1702/9/3/55) (Fig. 9 & §4.2) | Places model Pareto fronts ahead of rig time-domain validation on identical road bumps. | Show Pareto trade-off curves before time-domain rig traces so reviewers trace chosen weights directly back to hardware curves. |
| [Double Sky-Hook Algorithm for In-Wheel Motor Suspension](https://www.mdpi.com/2076-3417/11/19/8912) (Figs. 8–12) | Cross-plots body acceleration vs. tire normal-force variation with numbered damping markers indexed to setup tables. | When trading off two conflicting objectives, plot one vs. the other directly with indexed operating markers rather than two unrelated bar charts. |
| [基于地形和刚度自适应的四足机器人姿态控制](https://robot.sia.cn/cn/article/pdf/preview/10.13973/j.cnki.robot.230304.pdf#page=11)（《机器人》，图 13 实物段） | 先附图交代非结构化实场地貌与障碍尺寸，再紧接实物姿态收敛波形。 | 中文论文先用实拍图确立物理场地尺度与坡度边界，再展开时域控制曲线。 |
| [超低温冻结黏土单轴抗压力学性质](https://www.cgejournal.com/cn/article/pdf/preview/10.11779/CJGE202110011.pdf#page=3)（《岩土工程学报》，图 2） | 按温度梯度水平排列试样破坏实拍照片，再紧跟弹塑性 vs. 脆性分段本构曲线。 | 按单一控制变量（温度/密实度/护胫开关）横排试验或仿真对照照片，使破坏形态演化与力学曲线拐点一一对齐。 |
