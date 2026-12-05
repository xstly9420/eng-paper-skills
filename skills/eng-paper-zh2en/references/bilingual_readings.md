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
