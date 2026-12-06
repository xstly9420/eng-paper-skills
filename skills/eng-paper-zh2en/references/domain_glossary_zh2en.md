# Domain Glossary: Robotics, Suspension, Dynamics & Snow Mechanics (ZH -> EN)

Standardized technical equivalents and mistranslation traps across legged locomotion, wheel-legged active suspension, multibody modeling, and deformable/snow terramechanics.

---

## 1. Legged & Wheel-Legged Robotics

| Chinese Term | Preferred English Term | Avoid (Literal / Ambiguous) |
| :--- | :--- | :--- |
| 四足机器人 | `quadruped robot` / `quadrupedal robot` | `four-foot machine` / `quadruped dog` (unless referring to toy/consumer marketing) |
| 轮腿式机器人 | `wheel-legged robot` / `wheeled quadruped` | `wheel-leg type robot` |
| 全身控制（WBC） | `whole-body control (WBC)` | `full-body control` |
| 凸模型预测控制 | `convex model predictive control (MPC)` | `convex model predict control` |
| 质心（CoM）/ 机体坐标系 | `center of mass (CoM)` / `body frame {B}` | `mass heart` / `machine body frame` |
| 摆动相 / 支撑相 | `swing phase` / `stance phase` | `waving phase` / `supporting stage` |
| 零力矩控制 / 力矩受限 | `torque control` / `torque-limited` | `zero moment` (different concept: ZMP is `zero-moment point`) |
| 地面反作用力（GRF） | `ground reaction force (GRF)` | `ground counter-acting force` |
| 摩擦锥约束 | `friction cone constraint` | `friction taper limit` |
| 足端滑移率 | `foot slip ratio` | `foot slide rate` |
| 运输成本（CoT） | `cost of transport (CoT)` | `transportation expense` |
| 机载状态估计器 | `onboard state estimator` / `proprioceptive estimator` | `on-machine state calculator` |
| 实机部署 / 实物样机 | `hardware deployment` / `physical prototype` | `real object prototype` |

---

## 2. Active Suspension & Multibody Dynamics

| Chinese Term | Preferred English Term | Avoid (Literal / Ambiguous) |
| :--- | :--- | :--- |
| 主动悬架 / 半主动悬架 | `active suspension` / `semi-active suspension` | `initiative suspension` |
| 天棚阻尼控制 | `skyhook damping control` | `sky canopy control` |
| 簧载质量 / 非簧载质量 | `sprung mass` / `unsprung mass` | `spring-loaded mass` |
| 悬架动行程 / 动挠度 | `suspension rattle space` / `suspension travel` | `suspension moving stroke` |
| 平顺性 / 操纵稳定性 | `ride comfort` / `handling stability` | `flat smooth property` |
| 牛顿—欧拉法 | `Newton–Euler formulation` | `Newton Euler method` |
| 广义坐标 / 广义力 | `generalized coordinates` / `generalized forces` | `broad coordinates` |
| 科氏力与向心力项 | `Coriolis and centrifugal terms` | `Kerr force` |
| 雅可比矩阵转置映射 | `Jacobian transpose mapping` | `Jacobian shift map` |
| 静不定问题 / 过约束 | `statically indeterminate` / `over-constrained` | `static undecided` / `over-limited` |
| 触底冲击（非结构化代码禁用 `bottom_hit`） | `end-stop impact` / `suspension bottoming` | `bottom_hit`, `bottom knock` |
| 峰值超调量（禁用 `max_excess`） | `peak overshoot` / `maximum excursion` | `max_excess`, `top exceed` |

---

## 3. Snow & Deformable Terramechanics + False-Friend Traps

| Chinese Term | Preferred English Term | Critical Trap / Boundary Rule |
| :--- | :--- | :--- |
| 干雪压实率 / 相对密度 | `compaction ratio` / `relative density` | **NEVER translate as `snow saturation`** unless explicitly referring to liquid meltwater content |
| 孔隙率 / 密度演化 | `porosity` / `densification` | Keep `firn` (粒雪) distinct from `fresh snow` and `compacted snow` |
| 瞬时动态沉陷量 | `instantaneous dynamic sinkage` | Keep strictly separate from `residual footprint depth` |
| 残余足印深度 | `residual footprint depth` / `post-pass imprint depth` | Do **not** collapse into instantaneous sinkage or normal contact force |
| 平板压陷试验（Bevameter） | `bevameter plate-sinkage test` | State scale separation when comparing planar plates against spherical robot feet |
| 圆锥贯入阻力（CPT） | `cone penetration resistance` | Do **not** call calibrated plate/cone priors spherical-foot ground truth |
| 无侧限压缩 / 直剪试验 | `unconfined compression` / `direct shear test` | Specify strain rate, temperature ($^\circ\mathrm{C}$), and density ($\mathrm{kg/m^3}$) |
| 基底切向剪切与推雪阻力 | `basal shear resistance and frontal bulldozing drag` | Never report synthetic separated ratios from coupled net tow force alone |
| 拟合组 / 辨识组 | `fitting set` / `parameter-identification trials` | Always pair cleanly with `frozen prior to holdout evaluation` |
| 留出验证组 | `holdout validation set` / `unseen evaluation trials` | Avoid redundant phrasing like `brand-new unseen blind test` |
| 未标定机载力估算信号 | `uncalibrated onboard force estimate` | Never upgrade in translation to `measured 3D ground-truth force` |

---

## 4. Q1/Q2 Control, Hardware & Terramechanics Extensions (Wave-1 & Tier-1)

| Chinese Term | Preferred English Term | Avoid / Precision Note |
| :--- | :--- | :--- |
| 变刚度作动器（VSA） | `variable stiffness actuator (VSA)` | State physical stiffness modulation range (`k_min`–`k_max`) and modulation energy separately |
| 硬件在环（HIL）台架 | `hardware-in-the-loop (HIL) testbed` | Keep HIL single-component reduction distinct from full-vehicle simulation projections |
| 天棚—加速度驱动混合阻尼（SH-ADD） | `mixed Skyhook–Acceleration Driven Damping (SH-ADD)` | Specify switching frequency/velocity threshold rather than generic `hybrid skyhook` |
| 线性分式变换（LFT） | `linear fractional transformation (LFT)` | Enumerate exact uncertain plant parameters (`sprung mass`, `stiffness`, `damping`, delay) |
| 临界响应时滞 | `critical response time delay` | Pair theoretical critical bound with measured actuator latency (`ms`) |
| 挂钩牵引力 | `drawbar pull` | Keep distinct from gross tractive effort (`牵引力 = drawbar pull + motion resistance`) |
| 承压沉陷指数 | `pressure–sinkage exponent` | Distinguish plate-calibrated exponent `n` from wheel-load-modified exponent |
| 轮毂电机吸振悬架（DVA） | `in-wheel-motor dynamic vibration absorber (DVA)` | Explicitly state unsprung-mass penalty and motor-torque ripple excitation |
| 双屈服面本构模型 | `dual-yield-surface constitutive model` | Bound claims to tested stress path (e.g., conventional triaxial compression) |
| 被动/主动模态重构 | `passive/active mode reconfiguration` | Separate geometry-triggered passive folding from differential-speed active switching |
| 俯仰/横滚刚度分配 | `pitch/roll stiffness allocation` | State lateral load-transfer ratio or front/rear torque split explicitly |
