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

## 3. Verified Literature Visual Casebook (37 Q1/Q2 & Tier-1 Sources)

### 3.1 Visualization Science Anchors (n = 2)

| Verified Source & Focus | Key Visual Selection, Capture & Layout Rule | Direct Action for Your Paper |
| :--- | :--- | :--- |
| [Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833) (*PLOS Comput. Biol.*, 2014, CAS Q1) | Establishes the 10-rule framework: define the core message before plotting, adapt text size and layout to final column width, write standalone captions, strip chartjunk, and replace distant legend boxes with direct curve labels where feasible. | Decide the single claim first, strip redundant borders/grids, and inspect legibility at exact column print size. |
| [The misuse of colour in science communication](https://doi.org/10.1038/s41467-020-19160-7) (*Nature Communications*, 2020, CAS Q1) | Proves mathematically why rainbow/`jet` colormaps create artificial visual boundaries through non-uniform lightness jumps and exclude color-vision-deficient readers; recommends perceptually uniform maps (`Viridis`, `Cividis`, `Batlow`). | Ban `jet`/rainbow in Abaqus CEL stress/PEEQ and MuJoCo `hfield` sinkage plots; adopt uniform sequential LUTs. |

### 3.2 Legged & Wheel-Legged Robotics Visuals (n = 12)

| Verified Source & Journal | Observed Visual / Panel Design Choice | Apply When Curating & Pairing Prose |
| :--- | :--- | :--- |
| [ANYmal parkour: Learning agile navigation for quadrupedal robots](https://doi.org/10.1126/scirobotics.adi7566) (*Science Robotics*, 2024, CAS Q1) | Sequences multi-obstacle parkour clips left-to-right paired with skill-selection overlays and velocity milestones (`up to 2 m/s`) on hardware. | Use horizontal sequential clips with minimal phase overlays when proving agile skill transitions across obstacles. |
| [Learning robust perceptive locomotion for quadrupedal robots in the wild](https://doi.org/10.1126/scirobotics.abk2822) (*Science Robotics*, 2022, CAS Q1) | Shows real outdoor depth-degradation hazards (`snow`, vegetation, water reflectance) directly beside attention-encoder gait adaptation and Alpine hike endurance traces. | Place photographs of actual sensor-degrading surfaces (`snow`/glare) beside proprioceptive recovery plots. |
| [Attention-based map encoding for learning generalized legged locomotion](https://doi.org/10.1126/scirobotics.adv3604) (*Science Robotics*, 2025, CAS Q1) | Visualizes learned spatial attention heatmaps directly over steppable foothold regions alongside both quadruped (12-DoF) and humanoid (23-DoF) hardware traversals. | Render spatial attention or terrain-cost heatmaps directly onto ground heightfields so network focus matches hardware footholds visually. |
| [High-speed control and navigation on complex and discrete terrain](https://doi.org/10.1126/scirobotics.ads6192) (*Science Robotics*, 2025, CAS Q1) | Pairs vertical walls, `1.3 m` gaps, `4 m/s` stepping stones, and `30 deg` ramps with hierarchical planner-vs.-tracker rollout visualizations. | Stamp exact obstacle geometry (`1.3 m gap`, `30 deg`, `4 m/s`) onto hardware filmstrips to substantiate agility claims. |
| [Agile perceptive multi-skill locomotion in the wild](https://doi.org/10.1126/scirobotics.adz7397) (*Science Robotics*, 2026, CAS Q1) | Pairs trot-to-bound gait transitions across hurdles, drops, and stairs with discrete phase-transition indicators. | Add a compact gait-phase strip (`LF/RF/LH/RH` stance bars) directly under filmstrips when proving gait switching. |
| [Agile and Generalized Legged Locomotion via Attention-Based Neural Map Encoding](https://doi.org/10.1109/tro.2026.3742243) (*IEEE T-RO*, 2026, CAS Q1) | Displays occluded depth inputs -> uncertainty-aware local elevation maps -> cross-platform (quadruped + biped) terrain traversal in parallel. | Put degraded raw input, reconstructed uncertainty map, and executed trajectory side-by-side to close the perception loop visually. |
| [α-WaLTR: Adaptive Wheel-and-Leg Transformable Robot](https://doi.org/10.1109/tro.2022.3226114) (*IEEE T-RO*, 2022, CAS Q1) | Shows wheel-to-leg mechanical folding sequence -> Unity co-design trade-off plots -> prototype stair-climbing photos paired with vibration isolation curves. | Pair wheel-leg reconfiguration sequence with spring-suspension vibration curves proving isolation in legged mode. |
| [LSTP: Long Short-Term Motion Planning for Legged and Legged-Wheeled Systems](https://doi.org/10.1109/tro.2023.3302239) (*IEEE T-RO*, 2023, CAS Q1) | Uses whole-body keyframe stick-figures/snapshots across three distinct platforms (`quadruped`, `wheeled quadruped`, `legged excavator`) to show contact schedules. | Use keyframe body-pose overlays to explain global contact schedules before plotting nonlinear dynamics refinement traces. |
| [Walking in Mud: Modeling, Control, and Experiments](https://doi.org/10.1109/tmech.2025.3560588) (*IEEE/ASME TMECH*, 2025, CAS Q1) | Pairs `12 cm` (`0.35` water/solid) mud-tank hardware frames comparing baseline stall vs. six staged controllers with `4.42x` energy-cost bars. | Juxtapose baseline stuck/failure hardware frames directly against proposed traversal alongside quantitative energy bars. |
| [Flexibility and Granular Terrain Adaptability: LinkWheg](https://doi.org/10.1109/tmech.2025.3566586) (*IEEE/ASME TMECH*, 2025, CAS Q1) | Shows four-bar wheel-leg linkage kinematics (`40.9%` leg mass drop) alongside three-gait speed and drawbar-pull plots on sand slopes. | Pair kinematic linkage diagrams directly with slope speed vs. drawbar-pull multi-curve benchmarks. |
| [Design and Control of TAWL—A Wheel-Legged Rover](https://doi.org/10.1109/tmech.2022.3176638) (*IEEE/ASME TMECH*, 2022, CAS Q1) | Separates structured indoor testbed shots (`>90%` attitude drop) cleanly from outdoor rough terrain runs (`< 1 deg` attitude bound) and failure tests. | Group indoor rig snapshots separately from outdoor field panels so environment contrast stays explicit. |
| [Keep Rollin' – Wheeled Quadrupedal Whole-Body Control](https://arxiv.org/pdf/1809.03557#page=7) (Figs. 6–7) | Separates desired/optimized/measured trajectory plots cleanly from hardware maneuver photo sequences. | Use photos to verify physical completion and logged curves for mm/deg tracking residuals. |

### 3.3 Snow Mechanics, CEL / µCT & Deformable Terramechanics Visuals (n = 10)

| Verified Source & Journal | Observed Visual / Contour / Curve Strategy | Apply When Rendering & Captioning |
| :--- | :--- | :--- |
| [Simulation of Load–Sinkage & Parameter Inversion of Snow via CEL](https://doi.org/10.3390/machines13010008) (*Machines*, 2024/2025) | Pairs Abaqus CEL load–sinkage contours across plate sizes (`D=10/14/18 cm`) with experimental vs. CEL validation curves (`r = 0.87–0.979`). | Compare CEL cross-section contours at matched depth directly against test curves under identical fixed stress limits. |
| [Bevameter pressure-sinkage testing on snow](https://doi.org/10.1016/j.coldregions.2024.104187) (*Cold Regions Sci. Technol.*, 2024, CAS Q2) | Contrasts rectangular vs. circular plate geometries and marks hard-base interference regimes (`< 5x` max sinkage) directly on pressure–sinkage plots. | Draw indenter planform comparison beside curves and shade substrate-thickness boundary regions explicitly. |
| [Macroscopic cross-country ski parameters on gliding friction](https://doi.org/10.1016/j.coldregions.2024.104264) (*Cold Regions Sci. Technol.*, 2024, CAS Q2) | Splits friction–load/area figures across temperature bands (`-10 °C` vs. `-2 °C/+5 °C`) exposing opposite front/rear load-split slopes. | Facet friction figures by temperature regime so pressure- vs. area-dominated slope inversions stand out cleanly. |
| [Snow mechanical property variability at the slope scale](https://doi.org/10.5194/tc-18-1359-2024) (*The Cryosphere*, 2024, CAS Q1) | Pairs sub-metre UAV microtopography rasters with SMP variograms/fractal curves across six slopes (`5–50 m`), keeping negative stability-metric fits visible. | Put UAV terrain covariates beside spatial variogram plots and show non-predictive residual scatter honestly. |
| [Revisiting snow settlement with microstructural knowledge](https://tc.copernicus.org/articles/20/1257/2026/) (*The Cryosphere*, 2026, CAS Q1, Figs. 2–5) | Sequences sample microstructure -> load-path schematic -> transient stress–strain regimes -> across-specimen inset trends. | Order figures by causal scale (microstructure -> boundary load -> trace -> inset summary) rather than dual y-axes. |
| [On the compressive strength of weak snow layers of depth hoar](https://doi.org/10.1017/jog.2025.16) (*Journal of Glaciology*, 2025, CAS Q2) | Pairs 3D µCT microstructural renders with density–strength power-law plots (`n = 92`, `1–150 kPa`) and horizontal-correlation residual panels. | Show representative 3D µCT slice alongside scatter fits and plot residuals vs. secondary geometry variables. |
| [Pressure sintering effect on compacted Antarctic snow](https://doi.org/10.1017/jog.2026.10157) (*Journal of Glaciology*, 2026, CAS Q2) | Contrasts conventional vs. pressure-sintered (`40 kPa`) mesoscale connectivity/orthotropy metrics directly next to stress–strain curves (`0.132` vs. `0.246 MPa`). | Pair A/B mesoscale directional microstructure snapshots cleanly against uniaxial peak-strength curves. |
| [Cone Penetration in Snow Using X-Ray Tomography](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2020.00063/full) (Figs. 1 & 7) | Separates apparatus schematic from radial grain-displacement vector + density-change contour plots with normalized axes. | Normalize spatial coordinates (`r/R`, `z/R`) on contour/vector cuts and specify averaging symmetry in the caption. |
| [Wheel-Terrain Contact Geometry Estimation Using Aside-Wheel Camera](https://doi.org/10.1109/lra.2023.3320614) (*IEEE RA-L*, 2023, CAS Q2) | Shows annotated fisheye camera wheel-rut segmentation frames (`>30 Hz`) directly beside time-synchronized sinkage (`~2%` error) and slip (`<0.7%`) curves. | Overlay detected contact entry/exit angles directly onto raw testbed photos next to estimation residual plots. |
| [Push-pull locomotion: Increasing travel velocity via induced wheel slip](https://doi.org/10.1016/j.jterra.2023.08.005) (*J. Terramechanics*, 2023, CAS Q2) | Pairs anchored-vs.-driving rover wheel kinematic schematics with `10°–20°` slope speed/power trade-off plots (`8x` energy drop) marking low-slip oscillations. | Place gait phase kinematic sketch above regime-inversion plots highlighting threshold slip (`30%–40%`). |

### 3.4 Active Suspension & Vehicle Dynamics Visuals (n = 7)

| Verified Source & Journal | Observed Trade-Off, Frequency & Validation Layout | Apply When Plotting Suspension Data |
| :--- | :--- | :--- |
| [Optimal Hardware & Control Co-Design for Active Suspension](https://www.mdpi.com/2075-1702/9/3/55) (*Machines*, Fig. 9 & §4.2) | Places model Pareto fronts directly ahead of bench time-domain bump responses (`nominal` vs. `optimal` point) using identical disturbance profiles. | Show Pareto front with selected design markers first, then trace time-domain bench waveforms at those exact points. |
| [Double Sky-Hook Algorithm for In-Wheel Motor Suspension](https://www.mdpi.com/2076-3417/11/19/8912) (*Appl. Sci.*, Figs. 8–12) | Cross-plots sprung comfort vs. tire normal-force variation using numbered markers indexed directly to damping parameter tables. | Plot conflicting objectives directly against one another with numbered operating markers rather than isolated bar charts. |
| [Deep Reinforcement Learning of Semi-Active Suspension Controller](https://doi.org/10.1109/tvt.2022.3207510) (*IEEE TVT*, 2022, CAS Q2) | Compares learned policy switching maps side-by-side with analytical mixed SH-ADD boundaries to give visual physical interpretability. | Plot RL/optimal policy heatmaps on `(v_sprung, v_rel)` planes beside analytical Skyhook/ADD switching lines. |
| [Driving-Style-Adaptive Active Suspension With Pareto-Front MPC](https://doi.org/10.1109/tvt.2026.3728802) (*IEEE TVT*, 2026, CAS Q2) | Visualizes a 3D Pareto-front weight-scheduling surface `(style score, speed) -> weights` paired with continuous-vs.-discrete transition force transients. | Render smooth 3D weight-scheduling surfaces next to transient step plots proving spike-free weight switching. |
| [Modelling, HIL tests and numerical simulation of MR suspensions](https://doi.org/10.1080/00423114.2023.2239391) (*Vehicle System Dynamics*, 2023, CAS Q2) | Organizes validation visuals cleanly in three tiers: physical damper characterization -> quarter-car HIL (`~30%`) -> full flexible vehicle (`40%–45%`). | Tag every panel/legend clearly (`Bench`, `Quarter-Car HIL`, `Full-Vehicle Sim`) so evidence layers stay separated. |
| [Robust High-Bandwidth Preview Control for Active Suspension](https://doi.org/10.1109/tie.2025.3616441) (*IEEE T-IE*, 2025, CAS Q1) | Pairs disturbance observer estimation error plots with preview bump/random responses and hardware solve-latency histograms (`< 1.1 ms`). | Include a solver-latency distribution panel alongside tracking plots when claiming real-time preview MPC. |
| [Dual-Channel Uncertainty Estimation Residual-Augmented Preview MPC](https://doi.org/10.1109/tie.2026.3725373) (*IEEE T-IE*, 2026, CAS Q1) | Separates Quanser QV-ASS bench plots cleanly across three excitations (speed bump `77.41%`, sine `52.52%`, ISO Class-B `56.92%`) + uncertainty bounds. | Keep bump, harmonic PSD, and ISO random excitation in separate synchronized panels rather than lumping metrics. |

### 3.5 Chinese Tier-1 Engineering Journals (n = 6)

| 原文与核对期刊/定位 | 选图与图文协同特征 | 可直接迁移的制图与排版动作 |
| :--- | :--- | :--- |
| [基于地形和刚度自适应的四足机器人姿态控制](https://robot.sia.cn/cn/article/pdf/preview/10.13973/j.cnki.robot.230304.pdf#page=11)（《机器人》，图 13 实物段） | 先放带障碍标尺的非结构化场地实拍图交代物理边界，再紧接实物姿态角收敛波形曲线。 | 中文论文先用场地实拍确立坡度与障碍尺度，再展开时域控制律定量曲线。 |
| [一种多模型融合的仿猎豹四足机器人复杂运动控制方法](https://robot.sia.cn/article/doi/10.13973/j.cnki.robot.210500?viewType=HTML)（《机器人》，图 3 & 图 17） | 用三层控制架构框图对齐自由度分工，再用虚拟样机动作截图序列标明步态切换关键帧。 | 控制架构图与仿真动作序列各自承担职责：框图讲接口，连拍图讲动作时序。 |
| [面向不同粗糙程度地面的四足机器人自适应控制方法](https://doi.org/10.16383/j.aas.c240738)（《自动化学报》，2025, 51(7)，图 6 图题） | 十二幅子图按“质心高度、运动速度、足端滑移距离”三大物理量分组编写图题，避免罗列十二个冗余标签。 | 多子图工况矩阵统一按物理观测量分组命名图题，正文只拎核心对照子图。 |
| [高地隙喷雾机主动空气悬架减振控制与实验](https://nyjxxb.ijournals.cn/jcsamen/article/pdf/20180607)（《农业机械学报》，图 1–2 & 台架段） | 先以二自由度简图锁定簧载/簧下位移与路面输入，台架图同时呈现加速度与动行程极限以核对约束。 | 悬架结果图始终让主减振指标图与行程/作动力边界图成对出现。 |
| [自然积雪与雪崩堆积体的剖面密度特征分析](https://www.sciengine.com/doi/10.3799/dqkx.2025.102)（《地球科学》，2025，图 4a–b） | 同张双子图中严格区分实测剖面密度点与积分推算上覆压力线，并在图题和正文交代数据来源。 | 实测点与模型积分推算线共用图表时，用不同线型/图例及正文句显式区分来源。 |
| [超低温冻结黏土单轴抗压力学性质试验研究](https://www.cgejournal.com/cn/article/pdf/preview/10.11779/CJGE202110011.pdf#page=3)（《岩土工程学报》，图 2） | 按温度梯度横向排列试样破坏实拍照片，紧随其后给出弹塑性与脆性转折本构曲线。 | 按单一变量横排试验/仿真破坏截面，使宏观形态演化和曲线平台/拐点一一对应。 |
