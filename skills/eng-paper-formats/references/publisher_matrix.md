# Cross-Publisher Format & Convention Matrix

Unified comparison across the six major publication families used in legged robotics, active suspension, control, snow mechanics, and Chinese engineering theses. Always cross-check the current Guide for Authors at submission time.

| Venue Family | LaTeX Class / Doc Format | Review Mode / Line Nos | Citation Style | Abstract Limit | Page / Mandatory Extras |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IEEE RA-L / ICRA / IROS** | RAS `ieeeconf.cls` (review/conf) or `IEEEtran.cls` (final journal) | Single-blind (RA-L/ICRA default unless specified; check CFP) | Numeric `[1]`, `IEEEtran.bst` + `cite` | ~150–200w (IEEE Xplore hard cap ~250w) | **6 + 2 pages** (refs included in base/extra fee budget) |
| **IEEE T-RO / T-MECH / T-CST** | `IEEEtran` (`journal`) | Single-blind / no line numbers in final | Numeric `[1]`, `IEEEtran.bst` | ~150–250w | Biographies & author photos at camera-ready; `IEEEkeywords` required |
| **Elsevier (`Cold Regions Sci. Technol.`, `J. Terramechanics`)** | `elsarticle.cls` (`preprint` / `review` / `5p`) | `lineno` (`\linenumbers`) recommended for review | **Author–Year** (`elsarticle-harv`, `natbib`) or check specific journal | ~200–250w | **Highlights** (3–5 bullets, `<=85` chars incl. spaces), `CRediT`, competing interest, data availability |
| **Copernicus (`The Cryosphere`)** | `copernicus.cls` | Two-column / discussion preprint | **Author–Year** (`copernicus.bst`, `natbib`) | <=250w | Code/data availability section mandatory; author contributions & competing interests |
| **Springer Nature (`Auton. Robots`, `Nonlinear Dyn.`)** | `sn-jnl.cls` (`sn-mathphys` / `sn-basic`) | Continuous review / optional double-blind | Numbered (`sn-mathphys-num`) or Author–Year (`sn-basic`) | ~150–250w (unstructured) | Statements & Declarations (`Funding`, `Competing Interests`, `Author Contributions`) |
| **MDPI (`Machines`, `Sensors`, `Actuators`, `Appl. Sci.`)** | `mdpi.cls` (LaTeX or official Word) | Continuous PDF with line numbers | Numeric `[1]`, `\reftitle{References}` | **<=200 words** (single unstructured paragraph) | `Author Contributions`, `Funding`, `Data Availability Statement`, `Conflicts of Interest` |
| **中文一级学报（《机械工程学报》《机器人》《农业机械学报》）** | Word `.docx` 或期刊专用 LaTeX 模板 | 双盲审查需去作者/单位/基金 | GB/T 7714-2025 顺序编码 `[1]` 上角标 | 中文 280–380 字（5 句左右）+ 英文 `Abstract` | 无竖线三线表、物理量斜体/单位正体、双语图表题、中文文献附英文对照 |
| **中文工学硕博学位论文** | 学校官版 Word `.docx` / XeLaTeX 模板 | 盲审版去导师/致谢/本人发表标注 | GB/T 7714-2025 顺序编码 `[1]` | 硕士约 700–1300 字 + 对应英文 `Abstract` | 第 1–6 章分章结构、按章编号（`图 2-1` / `表 3.2`）、符号表、致谢（终版保留） |
