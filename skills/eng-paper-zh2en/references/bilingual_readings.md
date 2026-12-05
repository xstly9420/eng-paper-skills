# Bilingual ZH->EN Abstract & Passage Restructuring Readings

Derived from authentic Chinese engineering journals and Master's theses containing official bilingual pairs, showing how authors restructure Chinese abstracts and technical descriptions into English. Transfer the structural transformations only; author fresh text from your actual manuscript data.

---

## 1. Empirical Structural Shifts in Mined Bilingual Pairs

| Source (Topic, Pages) | ZH Abstract (Chars / Sents) | Official EN Abstract (Words / Sents) | Observed Restructuring Pattern |
| :--- | :---: | :---: | :--- |
| 《机械工程学报》过约束并联机构动力学建模（李永泉，10p） | 482c / 6s | 324w / 10s | Split long Chinese multi-step derivation sentences (`首先……其次……最后……`) into **10 explicit English sentences** (1.67x split), converting topic-clauses into passive/active method verbs (`is derived`, `verify`). |
| 《中国机械工程》6-UPRU 并联机器人动力学参数（倪涛，9p） | 317c / 2s | 192w / 6s | Unpacked 2 mega-clause Chinese sentences into **6 clean single-function English sentences** (**3.0x sentence split**; ratio `0.61` words/char). |
| 《农业机械学报》考虑关节摩擦并联机构动力学（陈国强，11p） | 305c / 5s | 284w / 3s | Preserved exact friction-law assumptions and quantitative comparison figures; note that `<=5` English sentences becomes overly dense—prefer splitting to 5–7 crisp sentences for IEEE/Elsevier venues. |
| 四足机器人越障姿态估计算法（吕明昱，14p） | 361c / 5s | 211w / 5s | Translated stacked Chinese obstacle-crossing noun phrases into post-nominal prepositional phrases (`for quadruped robot obstacle negotiation`; ratio `0.58` words/char). |
| 深度强化学习下四足机器人平衡控制（罗通，8p） | 270c / 4s | 155w / 4s | Matched exact 4-sentence functional sequence (`problem -> reward/policy -> training -> test comparison`; ratio `0.57` words/char). |
| 四足机器人自适应优化跟踪控制（周晓旭，16p） | 290c / 6s | 164w / 6s | Converted Chinese impersonal `实现了……跟踪` into explicit controller subjects (`the proposed adaptive controller tracks...`; ratio `0.57` words/char). |
| 仿生与力学类工学学位论文（洪永烽，68p） | 1265c / 27s | 709w / 30s | Chapter-by-chapter thesis abstracts translate 1-to-1 per chapter (`In Chapter 2, ...; Chapter 3 formulates...`), keeping `0.56` words/char density. |

---

## 2. Publicly Linked Bilingual Journal Case Lessons

The bilingual Chinese-English journals indexed in `eng-paper-zh/references/paper_examples.md` demonstrate additional translation precision rules:

1. **Error Attribution Preservation** ([中山大学学报 2025](https://xuebaozr.sysu.edu.cn/zh/article/doi/10.13471/j.cnki.acta.snus.ZR20250083/), bilingual abstract): Keep swing-phase tracking error, mechanism repeatability, and wheel-leg switching error as **three separate metrics** in English rather than collapsing them into `"overall positioning error"`.
2. **Calibration Source vs. Simulation Mechanism** ([极地研究 2022](https://journal.chinare.org.cn/CN/10.13679/j.jdyj.20220436), bilingual abstract): Explicitly separate laboratory triaxial calibration runs (`calibrated against indoor compression tests`) from DEM bond-breakage observations (`simulated particle bond breakage indicates...`).
3. **Grouped Multi-Panel Captions** ([自动化学报 2024](https://www.aas.net.cn/cn/article/doi/10.16383/j.aas.c240738), Fig. 6): When translating bilingual captions for 6–12 subfigures, group by **physical quantity** (`center-of-mass height, forward speed, and foot slip distance`) first, then list controllers or terrains instead of translating panel labels one-by-one mechanically.
4. **Coordinate Frame Naming** ([浙江大学学报 2024](https://www.zjujournals.com/eng/article/2024/1008-973X/20240804.shtml), Fig. 3): Carry over origin, axis alignment, and signal separation (`position tracking` vs. `attitude tracking`) verbatim when translating method paragraphs—never merge them into generic `"motion error"`.

---

## 3. Bilingual Figure/Table Captions & R1 Rebuttal Translation Patterns

### Figure & Table Captions (Keep Noun-Phrase Tightness)
| Chinese Source Pattern | Direct Calque (Avoid) | Idiomatic Engineering English |
| :--- | :--- | :--- |
| `图 4 12° 压实雪坡工况下三种控制器横向速度跟踪误差对比（n=5）` | `Fig. 4 Comparison curve of lateral velocity tracking error of three controllers under 12 deg compacted snow slope working condition (n=5).` | `Fig. 4. Lateral velocity tracking error across three controllers on a 12 deg compacted snow slope (n = 5 runs).` |
| `表 2 拟合组与留出验证组下的轨迹跟踪均方根误差对比` | `Table 2 Comparison table of trajectory tracking root mean square error under fitting group and holdout validation group.` | `Table II. Trajectory tracking RMSE under parameter-fitting and holdout validation regimes.` |

### R1 Rebuttal Letter Openings (ZH -> EN)
| Chinese Rebuttal Intent | Idiomatic IEEE / Elsevier English |
| :--- | :--- |
| `感谢审稿专家指出该问题，我们已在第 3.2 节补充了……` | `We thank the reviewer for raising this point. We have added ... in Section III-B and updated Table II accordingly.` |
| `受限于低温实机条件，斜坡试验目前仅在仿真中开展，已在局限性中说明。` | `Because low-temperature field deployment remains constrained to level static trials, dynamic slope validation is bounded to simulation; we have made this scope explicit in Section V-C (Limitations).` |

---

## 4. Full-Paragraph ZH -> EN Reconstruction Walkthroughs

Three representative full-paragraph reconstructions showing how Chinese topic-comment paragraphs unpack into natural, non-AI English without inflating scope or diluting engineering precision:

### A. Method & I-P-O Modeling Paragraph
- **Chinese Source**:
  > 控制闭环以 200 Hz 频率运行：机体坐标系 $\{B\}$ 的原点固定于质心，传感器读取的关节角速度与惯性测量单元信号先经由自适应观测器估计足端滑移状态与等效法向沉陷深度；随后将该观测向量输入带摩擦锥与关节力矩极限约束的凸二次规划求解器，输出各支撑足的期望接触反力并经雅可比矩阵转置映射为关节参考力矩。
- **Restructured English**:
  > The control loop executes at 200 Hz with the body frame $\{B\}$ fixed at the center of mass. At each tick, an adaptive state observer fuses joint velocity measurements and IMU signals to estimate instantaneous foot slip and normal sinkage depth. Passing this state estimate to a convex quadratic program subject to friction-cone and torque limits yields desired ground reaction forces, which map to joint torque commands via Jacobian transpose.

### B. Multi-Channel Results Paragraph
- **Chinese Source**:
  > 在 12° 压实雪坡留出验证工况下，引入滑移偏置补偿后，样机质心横向速度跟踪均方根误差由常规刚性接触模型的 0.24 m/s 降至 0.16 m/s（图 7a）。在同一试次的 $t = 2.4$ s 处出现瞬时俯仰角尖峰，与后足端滑移率突破 0.35 及驱动力矩达到上限同步发生（图 7b–c）。上述 5 次重复对比试验的均值与标准差汇总于表 2，其中所提方法的峰值漂移不超过 0.19 m/s。
- **Restructured English**:
  > On the 12 deg holdout compacted-snow slope, adding slip-bias compensation lowers center-of-mass lateral velocity RMSE from 0.24 m/s under rigid-contact MPC to 0.16 m/s (Fig. 7a). A transient pitch spike at $t = 2.4$ s in the same run coincides with rear-foot slip exceeding 0.35 while joint torques saturate at the actuator limit (Fig. 7b–c). Table II reports means and standard deviations across all five repeated runs, where peak lateral drift stays within 0.19 m/s.

### C. Bounded Limitations & Scale Caveat Paragraph
- **Chinese Source**:
  > 需明确当前结果的验证边界：所用雪地压力—沉陷与剪切先验主要参考平板压陷及冷区文献参数，目前尚未用同一批次真实雪样开展球形足端独立标定；受低温密封条件限制，现阶段实机仅在硬地参考路面及水平雪面完成短暂静态站立测试，斜坡动态滑行数据来自物理仿真推演，机载关节估算力仅作为未标定参考信号使用。
- **Restructured English**:
  > Three validation boundaries govern the present findings. First, the snow pressure-sinkage and shear priors derive from plate-indentation literature rather than independent spherical-foot calibration on matched physical samples. Second, constrained by low-temperature sealing requirements, hardware testing covers only level hard-ground baselines and brief static stance on flat snow, leaving sloped dynamic traversal bounded to simulation. Third, onboard joint-current force readings serve strictly as uncalibrated internal reference signals rather than triaxial ground-truth measurements.

### D. Snow Load–Penetration Hysteresis Loop (Figure-to-Prose)
- **Chinese Source**:
  > 如图 4a 所示，动态贯入深度低于 18 mm 时法向压实应力随位移线性增大，此后受雪体压实硬化影响进入平台段；卸载回弹阶段残余足印深度稳定在 14.2 mm，显式区别于峰值沉陷量（图 4b）。由于本试验未同步采集侧壁正应力，切向拖动力仍按耦合法向—推雪总阻力报告。
- **Restructured English**:
  > Normal compressive stress increases nearly linearly up to 18 mm dynamic sinkage before transitioning into a hardening plateau (Fig. 4a). During unloading recovery, residual footprint depth settles at 14.2 mm, distinct from instantaneous peak penetration (Fig. 4b). Because sidewall stress was not measured independently, horizontal drag is reported as coupled net resistance.

### E. Active Suspension Frequency-Response Trade-Off (Figure-to-Prose)
- **Chinese Source**:
  > 相比被动悬架，主动天棚控制使 1.8 Hz 簧载质量共振峰衰减 6.4 dB，有效抑振带覆盖 0.8–3.2 Hz（图 5a）；代价是 8–12 Hz 高频非簧载局部出现轻微放大，且动行程峰值接近 21.5 mm 限位（图 5b）。
- **Restructured English**:
  > Active skyhook damping attenuates the 1.8 Hz sprung-mass resonance peak by 6.4 dB relative to passive springs across the 0.8–3.2 Hz target band (Fig. 5a). This improvement incurs minor amplification between 8 and 12 Hz near the unsprung mode while peak rattle space approaches 21.5 mm against the 25 mm stop (Fig. 5b).
