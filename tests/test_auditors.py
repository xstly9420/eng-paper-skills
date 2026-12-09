# -*- coding: utf-8 -*-
r"""
Automated test suite for eng-paper-skills:
  1) Good EN .tex + auto-detected external .bib + consistent Abstract-Body metrics
  2) Flawed EN .md manuscript
  3) Good ZH .docx binary manuscript
  4) Flawed ZH .md manuscript
  5) Skill structural integrity & zero private paths
  6) Multi-file EN .tex (\input resolution)
  7) Abstract-Body numeric mismatch & mixed Unicode/LaTeX symbol hygiene
  8) ZH-Thesis mode audit (6-chapter engineering thesis baselines)
  9) md_to_zh_docx.py -> audit_zh.py full round-trip (three-line tables + superscripts)
  10) scaffold_en.py (EN-Robotics & EN-Mechanics) -> flags deliberately unresolved content
  11) scaffold_zh.py (ZH-Core & ZH-Thesis) + upgraded md_to_zh_docx ($$ math, lists, footer page num)
  12) siunitx (\SI/\qty/\num/\ang) + subfigure/\subfloat parsing + SKILL line bounds (<155)
  13) BibTeX Key Sync, ieeeconf optional keywords & Booktabs table vertical-rule hygiene
  14) ZH GB/T 7714 out-of-bounds citation loop & inline LaTeX math -> OOXML sup/sub rendering
"""
import importlib.util
import re
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

REPO_ROOT = Path(__file__).resolve().parent.parent
EN_SKILL = REPO_ROOT / "skills" / "eng-paper-en"
ZH_SKILL = REPO_ROOT / "skills" / "eng-paper-zh"
ZH2EN_SKILL = REPO_ROOT / "skills" / "eng-paper-zh2en"
FORMATS_SKILL = REPO_ROOT / "skills" / "eng-paper-formats"
FIGURES_SKILL = REPO_ROOT / "skills" / "eng-paper-figures"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit_en = load_module("audit_en", EN_SKILL / "scripts" / "audit_en.py")
audit_zh = load_module("audit_zh", ZH_SKILL / "scripts" / "audit_zh.py")
md_to_docx = load_module("md_to_zh_docx", ZH_SKILL / "scripts" / "md_to_zh_docx.py")
scaffold_en = load_module("scaffold_en", EN_SKILL / "scripts" / "scaffold_en.py")
scaffold_zh = load_module("scaffold_zh", ZH_SKILL / "scripts" / "scaffold_zh.py")
check_figures = load_module("check_figures", FIGURES_SKILL / "scripts" / "check_figures.py")
audit_zh2en = load_module("audit_zh2en", ZH2EN_SKILL / "scripts" / "audit_zh2en.py")
check_format = load_module("check_format", FORMATS_SKILL / "scripts" / "check_format.py")


def build_minimal_docx(out_path: Path, paragraphs: list[str]) -> None:
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    body_xml = "".join(f"<w:p><w:r><w:t>{escape(p)}</w:t></w:r></w:p>" for p in paragraphs)
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body_xml}</w:body></w:document>"
    )
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc_xml)


def find_check(res: dict, name: str) -> dict:
    for f in res["findings"]:
        if f["item"] == name:
            return f
    raise KeyError(f"Missing check item: {name}")


class TestEngPaperSkillsV4(unittest.TestCase):
    def test_01_good_en_latex_with_external_bib_and_v4_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            bib_entries = [
                f"@article{{ref{i},\n  author={{Author {i}}},\n  title={{Paper {i}}},\n  journal={{IEEE Trans. Robot.}},\n  year={{{2023 if i <= 14 else 2018}}}\n}}"
                for i in range(1, 29)
            ]
            (td / "refs.bib").write_text("\n".join(bib_entries), encoding="utf-8")

            abs_text = (
                "Legged locomotion on sloped compacted snow suffers from unmodeled plastic sinkage, rate-dependent stiffening, and directional slip. "
                "Existing rigid-contact model predictive controllers overestimate tangential traction and trigger lateral drift on deformable snowpacks. "
                "We formulate a spherical-foot viscoplastic contact model embedded directly into a convex whole-body MPC controller for real-time traversal. "
                "The onboard state estimator fuses IMU kinematics and leg odometry at 500 Hz to detect contact slip onset online without external motion capture. "
                "Parameter fitting is strictly frozen on calibration slopes before evaluating generalization across unseen snow densities on holdout trials. "
                "Across 24 simulated runs on slopes up to 15 deg, the proposed controller cuts lateral tracking RMSE by 34.2% against nominal rigid MPC. "
                "Flat-snow hardware trials further verify static load distribution error below 6.5% across all four spherical feet. "
                "These findings establish a tractable contact-aware control baseline for quadruped traversal in cold regions."
            )
            intro_text = (
                "Quadruped robots operating in winter field environments encounter deformable compacted snowpacks "
                "where rigid ground assumptions routinely break down and induce excessive yaw or lateral slip \\cite{ref1,ref2}. "
                "Prior control pipelines fall broadly into three methodological streams: rigid-contact optimization \\cite{ref3,ref4}, "
                "offline discrete-element or finite-element terramechanical simulation \\cite{ref5}, and data-driven reinforcement learning \\cite{ref6}. "
                "However, integrating online viscoplastic sinkage constraints and directional friction anisotropy into convex whole-body control remains open, "
                "motivating the residual contact formulation developed and verified in this paper across multiple slope gradients and compacted snow densities."
            )
            tex = (
                "\\documentclass[journal]{IEEEtran}\n"
                "\\title{RK-MPC: Viscoplastic Contact Control for Quadruped Locomotion on Snow Slopes}\n"
                "\\begin{document}\n"
                f"\\begin{{abstract}}\n{abs_text}\n\\end{{abstract}}\n"
                "\\begin{IEEEkeywords}\nquadruped robot; snow mechanics; model predictive control; sinkage; slip mitigation\n\\end{IEEEkeywords}\n"
                f"\\section{{Introduction}}\n{intro_text}\n"
                "\\section{Results}\n"
                "Running at 500 Hz across slopes up to 15 deg, the proposed controller lowers lateral tracking RMSE by 34.2\\% and keeps flat-snow load distribution error below 6.5\\% (Fig.~\\ref{fig:slip}).\n"
                "\\begin{figure}[t]\\caption{Peak foot slip ratio across slope angles under rigid MPC and RK-MPC (mean $\\pm$ std, n=5).}\\label{fig:slip}\\end{figure}\n"
                "\\section{Conclusion}\n"
                "Convex viscoplastic contact constraints prevent lateral instability on sloped snowpacks while keeping solver runtime under 2 ms. "
                "Future work will calibrate spherical-foot parameters directly against triaxial snow shear benches.\n"
                "\\bibliography{refs}\n"
                "\\end{document}\n"
            )
            tex_path = td / "paper.tex"
            tex_path.write_text(tex, encoding="utf-8")

            res = audit_en.audit(tex_path, "EN-Robotics")
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(res["warn"], 0, msg=res)
            self.assertEqual(find_check(res, "Abstract-Body Numeric Consistency")["status"], "PASS")
            self.assertEqual(find_check(res, "Math Symbol Hygiene")["status"], "PASS")

    def test_02_flawed_en_markdown_catches_traps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.md"
            abs_body = (
                "In this groundbreaking work we delve into quadruped locomotion [1] as shown in Fig. 1. "
                "Our holistic framework achieves 99% accuracy [VERIFY] on snow saturation tests."
            )
            long_intro = " ".join(["Quadruped locomotion on deformable terrains remains challenging [1]."] * 12)
            md = (
                "# A Novel Study of Quadruped Robots\n\n"
                f"## Abstract\n{abs_body}\n\n"
                "Keywords: robotics; snow\n\n"
                f"## Introduction\n{long_intro}\n\n"
                "## Results\n"
                "Fig. 2 shows the tracking trajectory with bottom_hit events.\n\n"
                "Fig. 1: Tracking plot.\n"
                "Fig. 2: Trajectory.\n"
                "Fig. 3: Uncited plot.\n\n"
                f"## Conclusion\n{abs_body}\n"
            )
            p.write_text(md, encoding="utf-8")
            res = audit_en.audit(p, "EN-Mechanics")
            self.assertGreaterEqual(res["fail"], 4, msg=res)
            self.assertEqual(find_check(res, "Intro Citation Density")["status"], "WARN")
            self.assertEqual(find_check(res, "Orphan Figures/Tables")["status"], "WARN")
            self.assertEqual(find_check(res, "Caption Completeness (>=6 words)")["status"], "WARN")
            self.assertEqual(find_check(res, "Unresolved Placeholders")["status"], "FAIL")
            self.assertEqual(find_check(res, "Hard AI Clichés")["status"], "FAIL")

    def test_03_good_zh_docx_manuscript(self):
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "good_zh.docx"
            paras = [
                "考虑足地黏塑性接触的四足机器人雪坡防滑移控制研究",
                "摘要",
                (
                    "针对四足机器人在压实雪坡行进时因塑性沉陷与方向滑移未建模导致的轨迹偏离问题，提出一种耦合黏塑性接触模型的凸模型预测控制方法。"
                    "首先，建立面向球形足端的雪地法向压实与切向摩擦耦合本构模型，并将拟合组参数与留出验证组严格隔离；"
                    "其次，设计融合机载运动学与惯性测量的滑移状态观测器以 200 Hz 频率在线修正接触约束；"
                    "最后，在多坡度雪面仿真环境中开展对比验证并在平雪场地完成静态支撑测试。"
                    "结果表明，在 12° 雪坡留出工况下，所提方法较传统刚性接触模型预测控制将横向速度跟踪均方根误差降低了 34.2%，验证了接触约束建模的有效性。"
                ),
                "关键词：四足机器人；雪地力学；模型预测控制；塑性沉陷；滑移抑制",
                "Abstract",
                "A convex model predictive control framework with viscoplastic foot-snow contact is proposed for quadruped locomotion on sloped snow.",
                "Key words: quadruped robot; snow mechanics; model predictive control; sinkage; slip mitigation",
                "0 引言",
                (
                    "四足机器人在寒区非结构化雪地环境中行进时，足地接触常伴随不可逆塑性沉陷与方向滑移，导致基于刚性接触假定的经典全身控制方法出现显著横向漂移[1-2]。"
                    "既有研究主要包括基于 Bevameter 压陷理论的准静态建模[3]、离散元细观颗粒数值模拟[4]以及基于强化学习的自适应步态策略[5]，"
                    "但尚缺乏兼顾球形足端接触动力学与高频实时求解的控制框架，因此本文围绕雪地黏塑性接触建模与抗滑移优化展开系统研究。"
                ),
                "4 结果分析",
                "控制器以 200 Hz 频率运行后，在 12° 压实雪坡留出工况下使横向速度跟踪均方根误差降低了 34.2%（图 1）。",
                "图 1 12°压实雪坡下三种控制器横向速度跟踪误差曲线（n=5）",
                "5 结论",
                "本文建立了球形足端雪地黏塑性接触耦合控制框架，揭示了压实密度与坡度梯度对足端切向极限牵引力的约束规律；受限于试验条件，实机验证目前限于水平雪面静态支撑，后续将开展低温密封防护下的斜坡动态实验。",
                "参考文献",
            ]
            for i in range(1, 16):
                yr = 2024 if i <= 9 else 2016
                paras.append(f"[{i}] 作者{i}. 四足机器人雪地接触建模与控制研究[J]. 机械工程学报, {yr}, 60(1): 10-20.")
            build_minimal_docx(docx_path, paras)

            res = audit_zh.audit(docx_path, venue="ZH-Core")
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(res["warn"], 0, msg=res)
            self.assertEqual(find_check(res, "摘要-正文数值一致性")["status"], "PASS")

    def test_04_flawed_zh_markdown_catches_traps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_zh.md"
            abs_zh = "随着科技的飞速发展，本文研究雪坡四足控制 [1]，见图 1。实测雪的饱和度与 bottom_hit 结果写在这里 [待补实验数据]，增幅[X%]。"
            long_intro = "四足机器人在复杂冰雪地面环境下的自主运动控制与稳定性研究已经成为当前机器人领域的重要热点方向之一[1]。" * 3
            md = (
                "# 基于雪地模型的控制：仿真研究\n\n"
                f"## 摘要\n{abs_zh}\n\n"
                "关键词：四足机器人；控制\n\n"
                f"## 0 引言\n{long_intro}\n\n"
                "## 3 结果分析\n"
                "图 2 展示了测试结果。本方案不是简单的控制，而是智能融合。\n\n"
                "图 1 结果图\n\n"
                f"## 4 结论\n{abs_zh}\n\n"
                "## 参考文献\n"
                "[1] 张三. 四足控制[J]. 机器人, 2024.\n"
            )
            p.write_text(md, encoding="utf-8")
            res = audit_zh.audit(p, venue="ZH-Core")
            self.assertGreaterEqual(res["fail"], 4, msg=res)
            self.assertEqual(find_check(res, "英文双语摘要完整性")["status"], "WARN")
            self.assertEqual(find_check(res, "引言引文密度")["status"], "WARN")
            self.assertEqual(find_check(res, "孤立图表交叉引用")["status"], "WARN")
            self.assertEqual(find_check(res, "图题信息量(>=8字)")["status"], "WARN")
            self.assertEqual(find_check(res, "未清理占位符")["status"], "FAIL")

    def test_05_skill_integrity_and_privacy(self):
        for skill_dir, expected_name in [
            (EN_SKILL, "eng-paper-en"),
            (ZH_SKILL, "eng-paper-zh"),
            (ZH2EN_SKILL, "eng-paper-zh2en"),
            (FORMATS_SKILL, "eng-paper-formats"),
            (FIGURES_SKILL, "eng-paper-figures"),
        ]:
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.exists(), msg=f"Missing {skill_md}")
            txt = skill_md.read_text(encoding="utf-8")
            self.assertLess(len(txt.splitlines()), 155, msg=f"{expected_name}/SKILL.md >= 155 lines")
            self.assertIn(f"name: {expected_name}", txt)
            for rel in set(re.findall(r"`((?:references|templates|scripts)/[A-Za-z0-9_.\-]+)`", txt)):
                self.assertTrue((skill_dir / rel).exists(), msg=f"Broken skill ref: {skill_dir / rel}")
            for rel in set(re.findall(r"\(((?:references|templates|scripts)/[A-Za-z0-9_.\-]+)(?:#[^)]+)?\)", txt)):
                self.assertTrue((skill_dir / rel).exists(), msg=f"Broken md link: {skill_dir / rel}")
            lines = txt.splitlines()
            self.assertLess(len(lines), 160, msg=f"{skill_md} too long: {len(lines)} lines")
            self.assertIn(f"name: {expected_name}", txt)
            self.assertIn("description:", txt)
            for rel in set(re.findall(r"`((?:references|templates|scripts)/[A-Za-z0-9_.\-]+)`", txt)):
                self.assertTrue((skill_dir / rel).exists(), msg=f"Broken skill ref: {skill_dir / rel}")

        private_pat = re.compile("C:\\\\Users|F:\\\\Machine|xstly9420\\\\|gho_", re.I)
        for fp in REPO_ROOT.rglob("*"):
            if fp.resolve() == Path(__file__).resolve():
                continue
            if fp.is_file() and ".git" not in fp.parts and fp.suffix in {".md", ".py", ".tex"}:
                content = fp.read_text(encoding="utf-8", errors="ignore")
                self.assertIsNone(private_pat.search(content), msg=f"Private pattern found in {fp}")

    def test_06_multifile_en_latex_input_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            (td / "sections").mkdir()
            bib_entries = [
                f"@article{{ref{i},\n  author={{Author {i}}},\n  title={{Paper {i}}},\n  journal={{IEEE RA-L}},\n  year={{{2024 if i <= 15 else 2018}}}\n}}"
                for i in range(1, 27)
            ]
            (td / "refs.bib").write_text("\n".join(bib_entries), encoding="utf-8")

            (td / "sections" / "abstract.tex").write_text(
                "\\begin{abstract}\n"
                "Legged locomotion on sloped compacted snow suffers from unmodeled plastic sinkage, rate-dependent stiffening, and directional slip. "
                "Existing rigid-contact model predictive controllers overestimate tangential traction and trigger lateral drift on deformable snowpacks. "
                "We formulate a spherical-foot viscoplastic contact model embedded directly into a convex whole-body MPC controller for real-time traversal. "
                "The onboard state estimator fuses IMU kinematics and leg odometry at 500 Hz to detect contact slip onset online without external motion capture. "
                "Parameter fitting is strictly frozen on calibration slopes before evaluating generalization across unseen snow densities on holdout trials. "
                "Across 24 simulated runs on slopes up to 15 deg, the proposed controller cuts lateral tracking RMSE by 34.2\\% against nominal rigid MPC. "
                "Flat-snow hardware trials further verify static load distribution error below 6.5\\% across all four spherical feet. "
                "These findings establish a tractable contact-aware control baseline for quadruped traversal in cold regions.\n"
                "\\end{abstract}\n",
                encoding="utf-8",
            )
            (td / "sections" / "intro.tex").write_text(
                "\\section{Introduction}\n"
                "Quadruped robots operating in winter field missions encounter deformable compacted snowpacks where rigid ground assumptions fail and induce severe yaw or lateral slip \\cite{ref1,ref2}. "
                "Existing locomotion strategies fall broadly into rigid-contact whole-body optimization \\cite{ref3,ref4}, offline discrete-element or finite-element terramechanical simulation \\cite{ref5}, and data-driven reinforcement learning policies \\cite{ref6}. "
                "However, integrating online viscoplastic sinkage bounds and anisotropic friction limits into convex whole-body control remains challenging. "
                "To bridge offline terramechanical fidelity with 500 Hz online control, we couple viscoplastic contact constraints directly into convex MPC across multiple slope angles and snow densities.\n",
                encoding="utf-8",
            )
            (td / "sections" / "results.tex").write_text(
                "\\section{Results}\n"
                "At 500 Hz up to 15 deg slope, the proposed controller cuts lateral tracking RMSE by 34.2\\% and limits flat-snow load error below 6.5\\% (Fig.~\\ref{fig:slip_cmp}).\n"
                "\\begin{figure}[t]\\caption{\\textbf{Slip ratio comparison} across slopes under rigid MPC and RK-MPC (mean $\\pm$ std, n=5).}\\label{fig:slip_cmp}\\end{figure}\n"
                "\\section{Conclusion}\n"
                "Convex viscoplastic contact constraints suppress lateral drift while maintaining sub-2 ms QP solve times.\n",
                encoding="utf-8",
            )
            main_tex = td / "main.tex"
            main_tex.write_text(
                "\\documentclass[journal]{IEEEtran}\n"
                "% \\title{Commented Out Old Draft Title That Should Be Ignored}\n"
                "\\title{RK-MPC: Viscoplastic Contact Control for Quadruped Locomotion on Snow Slopes}\n"
                "\\begin{document}\n"
                "\\input{sections/abstract}\n"
                "\\begin{IEEEkeywords}\nquadruped robot; snow mechanics; model predictive control; sinkage; slip mitigation\n\\end{IEEEkeywords}\n"
                "\\input{sections/intro}\n"
                "\\input{sections/results}\n"
                "\\bibliography{refs}\n"
                "\\end{document}\n",
                encoding="utf-8",
            )

            res = audit_en.audit(main_tex, "EN-Robotics")
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(res["warn"], 0, msg=res)

    def test_07_abstract_body_numeric_mismatch_and_symbol_hygiene(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            p_en = td / "mismatch.tex"
            p_en.write_text(
                "\\documentclass[journal]{IEEEtran}\n"
                "\\title{Snow Slope Control via Viscoplastic Contact Modeling}\n"
                "\\begin{document}\n"
                "\\begin{abstract}\n"
                "On compacted snow slopes, our controller reduces lateral tracking RMSE by 34.2\\% at 200 Hz control frequency.\n"
                "\\end{abstract}\n"
                "\\section{Results}\n"
                "Extensive simulations across twenty compacted snow slopes verify that the proposed controller operates reliably at 200 Hz control frequency, "
                "where lateral velocity tracking RMSE is reduced by 31.8\\% compared with nominal rigid MPC, and both θ and \\theta denote pitch angle throughout the derivation.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_en = audit_en.audit(p_en, "EN-Robotics")
            self.assertEqual(find_check(res_en, "Abstract-Body Numeric Consistency")["status"], "WARN")
            self.assertIn("34.2%", find_check(res_en, "Abstract-Body Numeric Consistency")["note"])
            self.assertEqual(find_check(res_en, "Math Symbol Hygiene")["status"], "WARN")

            p_zh = td / "mismatch_zh.md"
            p_zh.write_text(
                "# 基于接触建模的四足机器人雪坡控制研究\n\n"
                "## 摘要\n针对雪坡打滑问题，所提方法在 200 Hz 下将横向误差降低 34.2%。\n\n"
                "## 4 结果分析\n"
                "在多组压实雪坡仿真验证工况中，所提控制器均以 200 Hz 控制频率稳定运行并实时更新接触滑移边界约束，有效抑制了足端横向滑移累积。"
                "对比传统刚性接触模型预测控制，留出坡度工况下的横向速度跟踪均方根误差实际降低了 29.5%，且正文推导中混用了 θ 与 \\theta 符号表示机身俯仰角。\n",
                encoding="utf-8",
            )
            res_zh = audit_zh.audit(p_zh, venue="ZH-Core")
            self.assertEqual(find_check(res_zh, "摘要-正文数值一致性")["status"], "WARN")
            self.assertEqual(find_check(res_zh, "数学符号规范一致性")["status"], "WARN")

    def test_08_zh_thesis_mode_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "thesis.md"
            abs_thesis = (
                "四足机器人在复杂冰雪非结构化地形中行进时面临严重的塑性沉陷与侧向滑移问题。"
                "为提升寒区机动稳定性，本文围绕足—雪接触力学建模与抗滑移全身控制展开系统研究。"
                "首先，分析了国内外四足步态控制与雪地地面力学研究现状，指出了刚性假设的失效根源。"
                "其次，建立了面向球形足端的黏塑性压力—沉陷本构模型并完成参数敏感性辨识。"
                "随后，将方向滑移约束与接触柔顺项嵌入凸模型预测控制框架，以 200 Hz 频率滚动求解。"
                "在多工况仿真中验证了所提算法在 12° 雪坡上将横向误差降低了 34.2%。"
                "最后，在水平压实雪地搭建实验平台验证了静态接触力分配规律，明确了仿真与实机验证边界。"
            ) * 3  # ~760 chars, 21 sents -> fits 600-1450 chars thesis range
            intro_cites = "".join(f"第{i}类工作开展了基础探索[{i}]。" for i in range(1, 16))
            refs = "\n".join(f"[{i}] 作者{i}. 文献题名[J]. 机械工程学报, {2023 if i <= 25 else 2015}, 59(1): 1-10." for i in range(1, 46))
            md = (
                "# 四足机器人雪地接触建模与抗滑移控制研究\n\n"
                f"## 摘要\n{abs_thesis}\n\n"
                "关键词：四足机器人；雪地力学；模型预测控制；主动悬架\n\n"
                "## Abstract\nThis thesis investigates viscoplastic snow contact modeling and anti-slip control for quadruped robots.\n"
                "Key words: quadruped robot; snow mechanics; model predictive control; active suspension\n\n"
                f"## 第 1 章 绪论\n{intro_cites}\n\n"
                "## 第 4 章 仿真与试验\n"
                "控制器在 200 Hz 下于 12° 雪坡将横向误差降低了 34.2%（图 4-1）。\n\n"
                "图 4-1 12°压实雪坡下的四足横向误差对比曲线（n=5）\n\n"
                "## 第 6 章 总结与展望\n"
                "本文完成了四足雪地黏塑性模型与控制框架的构建，后续将开展实机动态坡面测试。\n\n"
                f"## 参考文献\n{refs}\n"
            )
            p.write_text(md, encoding="utf-8")
            res = audit_zh.audit(p, venue="ZH-Thesis")
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(res["warn"], 0, msg=res)
            self.assertEqual(find_check(res, "参考文献数量")["value"], 45)
            self.assertEqual(find_check(res, "引言引文密度")["status"], "PASS")

    def test_09_md_to_zh_docx_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            md_p = td / "paper.md"
            docx_p = td / "paper.docx"
            refs = "\n".join(f"[{i}] 作者{i}. 四足控制与雪力学研究[J]. 机器人, {2024 if i <= 10 else 2017}, 46(1): 1-10." for i in range(1, 17))
            md_p.write_text(
                "# 考虑足地黏塑性接触的四足机器人雪坡防滑移控制研究\n\n"
                "## 摘要\n"
                "针对四足机器人在压实雪坡行进时因塑性沉陷与方向滑移未建模导致的轨迹偏离问题，提出一种耦合黏塑性接触模型的凸模型预测控制方法。"
                "首先，基于连续介质压陷与切向摩擦理论建立面向球形足端的雪地法向—切向耦合本构模型，并在多组独立试验中严格隔离拟合组与留出验证组参数，避免跨载体直接套用压板或雪胎经验值；"
                "其次，设计融合机载运动学与惯性测量的滑移状态观测器，以 200 Hz 频率在线修正凸优化求解器中的方向滑移约束与接触柔顺项；"
                "最后，在多坡度压实雪面仿真环境中开展全面对比验证，并在水平雪面完成静态支撑样机测试。"
                "结果表明，在 12° 雪坡留出工况下，所提方法较传统刚性接触模型预测控制将横向速度跟踪均方根误差降低了 34.2%，验证了接触建模有效性。\n\n"
                "关键词：四足机器人；雪地力学；模型预测控制；滑移抑制\n\n"
                "## Abstract\nA convex MPC framework with viscoplastic snow contact is proposed for quadruped robots on sloped snow.\n"
                "Key words: quadruped robot; snow mechanics; model predictive control; slip mitigation\n\n"
                "## 0 引言\n"
                "四足机器人在冰雪非结构化地形行进面临显著塑性沉陷与方向滑移[1-2]。"
                "现有方案涵盖刚性假设优化[3]、离散元模拟[4]与强化学习适应[5]，但尚缺兼具实时性与接触保真度的控制方法，故本文提出黏塑性接触 MPC 框架[6]。\n\n"
                "## 4 结果分析\n"
                "控制器以 200 Hz 运行后在 12° 雪坡留出工况将横向误差降低了 34.2%（图 1），明细见表 1。\n\n"
                "表 1 不同控制器在 12° 雪坡工况下的跟踪误差对比\n\n"
                "| 控制器 | 横向 RMSE (m/s) | 峰值滑移率 |\n"
                "| :--- | :---: | :---: |\n"
                "| 传统刚性 MPC | 0.24 | 0.42 |\n"
                "| **本文方法** | **0.16** | **0.14** |\n\n"
                "图 1 12°压实雪坡下三种控制器横向速度跟踪误差曲线（n=5）\n\n"
                "## 5 结论\n"
                "本文建立了球形足端黏塑性雪地接触与凸优化控制闭环，明晰了密度与坡度边界；实机测试限于水平雪面静态支撑，后续将扩展低温动态斜坡实验。\n\n"
                f"## 参考文献\n{refs}\n",
                encoding="utf-8",
            )
            md_to_docx.convert_md_to_docx(md_p, docx_p)
            self.assertTrue(docx_p.exists())
            with zipfile.ZipFile(docx_p, "r") as z:
                doc_xml = z.read("word/document.xml").decode("utf-8")
            # Verify three-line table XML + superscript citation XML
            self.assertIn('<w:insideV w:val="none"/>', doc_xml)
            self.assertIn('<w:vertAlign w:val="superscript"/>', doc_xml)

            res = audit_zh.audit(docx_p, venue="ZH-Core")
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(res["warn"], 0, msg=res)

    def test_10_scaffold_en_and_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            for venue in ("EN-Robotics", "EN-Mechanics"):
                proj = td / venue.lower().replace("-", "_")
                scaffold_en.scaffold_en_project(proj, venue=venue, title=f"Scaffolded Manuscript for {venue}")
                self.assertTrue((proj / "main.tex").exists())
                self.assertTrue((proj / "refs.bib").exists())
                self.assertTrue((proj / "claim_evidence_matrix.md").exists())
                self.assertTrue((proj / "sections" / "0_abstract.tex").exists())
                res = audit_en.audit(proj / "main.tex", venue=venue)
                self.assertEqual(find_check(res, "Unresolved Placeholders")["status"], "FAIL")
                self.assertIn("[DATA-PENDING]", find_check(res, "Unresolved Placeholders")["note"])
                all_sections = "\n".join(path.read_text(encoding="utf-8") for path in (proj / "sections").glob("*.tex"))
                self.assertNotIn("24.5", all_sections)
                self.assertNotIn("200 Hz", all_sections)

    def test_scaffolds_check_all_output_paths_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            english = root / "english"
            (english / "sections").mkdir(parents=True)
            existing_refs = english / "refs.bib"
            existing_refs.write_text("Existing bibliography", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                scaffold_en.scaffold_en_project(english)
            self.assertEqual(existing_refs.read_text(encoding="utf-8"), "Existing bibliography")
            self.assertFalse((english / "main.tex").exists())

            chinese = root / "chinese"
            chinese.mkdir()
            existing_matrix = chinese / "claim_evidence_matrix_zh.md"
            existing_matrix.write_text("既有证据", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                scaffold_zh.scaffold_zh_project(chinese)
            self.assertEqual(existing_matrix.read_text(encoding="utf-8"), "既有证据")
            self.assertFalse((chinese / "manuscript.md").exists())

    def test_auditors_match_full_values_units_and_actual_reference_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            en = root / "paper_en.md"
            en.write_text(
                "# Paper\n\n## Abstract\nTracking error decreased by 34.2% at 200 Hz.\n\n"
                "## Results\nThe peak force was 134.2 N (Fig. 2b). A timer recorded 200 ms.\n\n"
                "## References\n[1] A study with 34.2% in its title, 2025.\n",
                encoding="utf-8",
            )
            res = audit_en.audit(en, "EN-Robotics")
            self.assertEqual(find_check(res, "Abstract-Body Numeric Consistency")["value"], 2)
            self.assertIn("missing caption for Fig.2", find_check(res, "Orphan Figures/Tables")["note"])

            zh = root / "paper_zh.md"
            zh.write_text(
                "# 稿件\n\n## 摘要\n在 200 Hz 下误差降低 34.2%。\n\n"
                "## Abstract\nError decreased 34.2% at 200 Hz.\n\n"
                "## 结果\n峰值力为 134.2 N（图 2(b)），计时器显示 200 ms。参考[2]和［1，4］。\n\n"
                "## 参考文献\n[1] 第一条, 2025.\n[3] 第三条, 2024.\n",
                encoding="utf-8",
            )
            res = audit_zh.audit(zh, "ZH-Core")
            self.assertEqual(find_check(res, "摘要-正文数值一致性")["value"], 2)
            self.assertEqual(find_check(res, "参考文献数量")["value"], 2)
            self.assertEqual(find_check(res, "文献序号引用闭环")["note"], "缺失编号: [2],[4]")
            self.assertIn("正文引用图2但缺图题", find_check(res, "孤立图表交叉引用")["note"])

    def test_mechanics_units_keep_scale_and_dimension(self):
        for auditor in (audit_en, audit_zh):
            with self.subTest(auditor=auditor.__name__):
                self.assertNotEqual(auditor.metric_tokens("2.0 MPa"), auditor.metric_tokens("2.0 mPa"))
                self.assertNotEqual(auditor.metric_tokens("550 kg"), auditor.metric_tokens("550 kg m−3"))
                self.assertNotEqual(auditor.metric_tokens("−5 ℃"), auditor.metric_tokens("−5°"))
                self.assertTrue(auditor.metric_tokens("2.5 m/s²"))
                self.assertEqual(auditor.metric_tokens("2.5 m·s⁻²"), auditor.metric_tokens("2.5 m/s²"))

        tex = r"Report \qty{550}{\kilogram\per\cubic\metre} and \qty{2.5}{\metre\per\second\squared}."
        self.assertEqual(
            audit_en.metric_tokens(audit_en.strip_latex_noise(tex)),
            audit_en.metric_tokens("Report 550 kg/m³ and 2.5 m/s²."),
        )

    def test_latex_labels_are_exact_and_text_tables_include_roman_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            paper = Path(tmp) / "draft.tex"
            paper.write_text(
                "\\documentclass{article}\n\\begin{document}\n"
                "\\begin{abstract}Comparison of vertical suspension responses.\\end{abstract}\n"
                "\\begin{figure}\\caption{Vertical acceleration under the common bump input.}"
                "\\label{fig:sweep}\\end{figure}\n"
                "See \\ref{sweep} and \\eqref{eq:missing}.\n"
                "\\begin{table}\\caption{Measured parameters.}\\label{tab:rig}\\end{table}\n"
                "Fitted parameters are listed in \\hyperref[tab:rig]{the rig table}.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res = audit_en.audit(paper, "EN-Mechanics")
            self.assertEqual(find_check(res, "LaTeX Label References")["note"], "eq:missing, sweep")
            self.assertEqual(find_check(res, "Orphan Figures/Tables")["note"], "figure:fig:sweep")
        orphans, _ = audit_en.check_figures_tables_captions(
            "Table I. Parameters of the physical suspension test rig\n\n"
            "Table I lists the plant parameters. The comparison is in Table IV.", ".md"
        )
        self.assertEqual(orphans, ["missing caption for Table IV"])

    def test_11_scaffold_zh_and_docx_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            for venue in ("ZH-Core", "ZH-Thesis"):
                proj = td / venue.lower().replace("-", "_")
                scaffold_zh.scaffold_zh_project(proj, venue=venue, title=f"面向复杂工况的{venue}动力学测试")
                self.assertTrue((proj / "manuscript.md").exists())
                self.assertTrue((proj / "claim_evidence_matrix_zh.md").exists())
                if venue == "ZH-Thesis":
                    self.assertIn("第 1 章", (proj / "manuscript.md").read_text(encoding="utf-8"))

            # Verify upgraded md_to_zh_docx: $$...$$ equations, bulleted & numbered lists, and footer page numbers
            rich_md = td / "rich.md"
            rich_docx = td / "rich.docx"
            rich_md.write_text(
                "# 基于接触建模的动力学控制研究\n\n"
                "## 摘要\n针对复杂地形打滑问题，提出动力学控制算法并在 200 Hz 下将横向误差降低 24.5%。\n\n"
                "**关键词**：四足机器人；动力学建模；模型预测控制；滑移抑制\n\n"
                "## 2 动力学方程\n系统输入—处理—输出关系见下式：\n\n"
                "$$\n\\tau = M(q)\\ddot{q} + C(q,\\dot{q})\\dot{q} + g(q) \\quad (1)\n$$\n\n"
                "- 约束项一：法向压实单向接触约束[1]\n"
                "1. 第一步：在 200 Hz 频率下冻结拟合参数[2]\n\n"
                "## 参考文献\n[1] 作者A. 文献[J]. 机器人, 2024, 46(1): 1-8.\n[2] 作者B. 文献[J]. 机械工程学报, 2023, 59(2): 10-18.\n",
                encoding="utf-8",
            )
            md_to_docx.convert_md_to_docx(rich_md, rich_docx)
            with zipfile.ZipFile(rich_docx, "r") as z:
                names = set(z.namelist())
                self.assertIn("word/footer1.xml", names)
                self.assertIn("word/_rels/document.xml.rels", names)
                doc_xml = z.read("word/document.xml").decode("utf-8")
                footer_xml = z.read("word/footer1.xml").decode("utf-8")
                ct_xml = z.read("[Content_Types].xml").decode("utf-8")
            self.assertIn("M(q)", doc_xml)
            self.assertIn("• 约束项一", doc_xml)
            self.assertIn("1. 第一步", doc_xml)
            self.assertIn('<w:footerReference w:type="default" r:id="rId2"/>', doc_xml)
            self.assertIn("PAGE", footer_xml)
            self.assertIn("footer1.xml", ct_xml)

    def test_12_siunitx_and_subfigure_latex_edge_cases(self):
        # Verify compact SKILL.md budgets (<155 lines)
        for sd in (EN_SKILL, ZH_SKILL):
            lines = (sd / "SKILL.md").read_text(encoding="utf-8").splitlines()
            self.assertLess(len(lines), 155, msg=f"{sd.name}/SKILL.md exceeds 155 lines ({len(lines)})")

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            bib = "\n".join(f"@article{{k{i}, author={{A{i}}}, title={{T{i}}}, journal={{IEEE T-RO}}, year={{{2024 if i<=18 else 2018}}}}}" for i in range(1, 31))
            (td / "refs.bib").write_text(bib, encoding="utf-8")
            tex = td / "main.tex"
            tex.write_text(
                "\\documentclass[journal]{IEEEtran}\n"
                "\\usepackage{amsmath,amssymb,graphicx,booktabs,siunitx,subcaption,cite}\n"
                "\\title{Torque-Limited Legged Locomotion over Sloped Compacted Snowpack Terrains}\n"
                "\\begin{document}\n\\maketitle\n"
                "\\begin{abstract}\n"
                "Traversing sloped compacted snowpack degrades quadruped tracking due to viscoplastic foot sinkage. "
                "Existing rigid planners neglect strain-rate stiffening and underestimate slip on loose strata. "
                "We formulate a convex controller enforcing anisotropic slip bounds at \\qty{200}{\\hertz}. "
                "Online estimation fuses IMU kinematics to detect tangential slip onset without external motion capture. "
                "Across \\ang{15} holdout snow slopes, lateral RMSE drops by \\SI{34.2}{\\percent} over rigid MPC. "
                "Peak lateral velocity drift remains within \\SI{0.14}{\\meter\\per\\second} across unseen densities. "
                "Calibration parameters identified in flat trials transfer cleanly without retuning.\n"
                "\\end{abstract}\n"
                "\\begin{IEEEkeywords}\nquadruped robot; snow mechanics; convex MPC; slip control\n\\end{IEEEkeywords}\n"
                "\\section{Introduction}\n"
                "Prior controllers\\cite{k1,k2,k3,k4,k5,k6,k7,k8,k9,k10,k11,k12,k13,k14,k15} assume rigid support.\n"
                "\\section{Results}\n"
                "Operating at \\qty{200}{\\hertz} on \\ang{15} slopes cuts lateral RMSE by \\SI{34.2}{\\percent} with drift below \\SI{0.14}{\\meter\\per\\second} (Fig.~\\ref{fig:panels}).\n"
                "\\begin{figure*}[t]\n"
                "  \\begin{subfigure}{0.48\\linewidth}\\caption{(a)}\\label{fig:sub_a}\\end{subfigure}\n"
                "  \\subfloat[(b)]{\\includegraphics{b.png}}\n"
                "  \\caption{Tracking error profiles comparing rigid MPC against viscoplastic MPC across sloped compacted snow.}\n"
                "  \\label{fig:panels}\n"
                "\\end{figure*}\n"
                "\\bibliography{refs}\n\\end{document}\n",
                encoding="utf-8",
            )
            res = audit_en.audit(tex, venue="EN-Robotics")
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(find_check(res, "Abstract-Body Numeric Consistency")["status"], "PASS")
            self.assertEqual(find_check(res, "Caption Completeness (>=6 words)")["status"], "PASS")
            self.assertEqual(find_check(res, "Orphan Figures/Tables")["status"], "PASS")

    def test_13_bib_key_sync_and_table_hygiene(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            (td / "refs.bib").write_text(
                "\n".join(f"@article{{valid{i}, author={{A{i}}}, title={{T{i}}}, journal={{IEEE RA-L}}, year={{2024}}}}" for i in range(1, 26)),
                encoding="utf-8",
            )
            tex = td / "main.tex"
            tex.write_text(
                "\\documentclass[letterpaper, 10pt, conference]{ieeeconf}\n"
                "\\title{Compact Control Framework for Wheeled Quadrupeds on Steep Granular Slopes}\n"
                "\\begin{document}\n\\maketitle\n"
                "\\begin{abstract}\n"
                "Navigating granular slopes challenges legged planners because rigid traction cones fail. "
                "We formulate a slip-aware MPC loop verified across 15 trials with 24.5\\% error drop.\n"
                "\\end{abstract}\n"
                "\\section{Introduction}\n"
                "Prior controllers\\cite{valid1,missing_ref_key} rely on static friction.\n"
                "\\section{Results}\n"
                "On holdout runs, tracking error drops by 24.5\\% (Table~\\ref{tab:bad}).\n"
                "\\begin{table}[t]\\caption{Vertical rule check.}\\label{tab:bad}\n"
                "\\begin{tabular}{|l|c|}\\hline A & B \\\\ \\hline \\end{tabular}\\end{table}\n"
                "\\bibliography{refs}\n\\end{document}\n",
                encoding="utf-8",
            )
            res = audit_en.audit(tex, venue="EN-Robotics")
            self.assertEqual(find_check(res, "Keywords Count")["status"], "PASS")
            self.assertEqual(find_check(res, "BibTeX Key Sync")["status"], "WARN")
            self.assertIn("missing_ref_key", find_check(res, "BibTeX Key Sync")["note"])
            self.assertEqual(find_check(res, "Booktabs Table Hygiene")["status"], "WARN")

    def test_14_zh_citation_loop_and_math_docx_subscripts(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            md_p = td / "zh_math.md"
            docx_p = td / "zh_math.docx"
            md_p.write_text(
                "# 考虑雪地沉陷耦合法向刚度的四足控制研究\n\n"
                "## 摘要\n针对压实雪面沉陷问题，建立含 $z_{\\text{res}}$ 与 $\\Delta t = 1\\,\\text{ms}$ 的动力学模型，使误差下降 24.5%。\n\n"
                "**关键词**：四足机器人  雪地力学  模型预测控制  滑移抑制\n\n"
                "## 0 引言\n"
                "既有研究[1]与近期方法[99]尚未考虑应变率硬化效应。\n\n"
                "## 4 结果分析\n"
                "在 1 ms 步长下误差下降 24.5%（见表 1）。\n\n"
                "表 1 不同方案误差汇总\n\n"
                "| 方案 | 误差 (m/s) |\n"
                "| :--- | :---: |\n"
                "| **本文** | **0.12** |\n\n"
                "![压实雪面测试示意图](fig1.png)\n\n"
                "## 参考文献\n"
                "[1] 作者A. 雪地机器人控制[J]. 机器人, 2024, 46(1): 1-8.\n",
                encoding="utf-8",
            )
            res = audit_zh.audit(md_p, venue="ZH-Core")
            self.assertEqual(find_check(res, "关键词数量")["value"], 4)
            self.assertEqual(find_check(res, "关键词数量")["status"], "PASS")
            self.assertEqual(find_check(res, "文献序号引用闭环")["status"], "WARN")
            self.assertIn("[99]", find_check(res, "文献序号引用闭环")["note"])

            md_to_docx.convert_md_to_docx(md_p, docx_p)
            with zipfile.ZipFile(docx_p, "r") as z:
                doc_xml = z.read("word/document.xml").decode("utf-8")
            self.assertNotIn("$", doc_xml)
            self.assertIn("Δ", doc_xml)
            self.assertIn('<w:vertAlign w:val="subscript"/>', doc_xml)
            self.assertIn("[插图占位：压实雪面测试示意图]", doc_xml)

    def test_19_zh2en_bilingual_pair_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            zh_p = td / "src_zh.md"
            en_good = td / "good_en.md"
            en_bad = td / "bad_en.md"
            zh_p.write_text(
                "# 四足机器人雪地接触控制\n"
                "在 200 Hz 下，仿真表明横向跟踪误差降低了 34.2%；实机试验仅限平雪静态支撑，机载估算未标定（图 1）。\n",
                encoding="utf-8",
            )
            en_good.write_text(
                "# Quadruped Snow Contact Control\n"
                "Simulated trials at 200 Hz cut lateral tracking RMSE by 34.2% (Fig. 1). "
                "Hardware tests remain restricted to flat-snow static stance with uncalibrated onboard force estimates.\n",
                encoding="utf-8",
            )
            res_good = audit_zh2en.audit_pair(zh_p, en_good)
            self.assertEqual(res_good["fail"], 0, msg=res_good)
            self.assertEqual(res_good["warn"], 0, msg=res_good)

            en_bad.write_text(
                "# Research on Robot Control Based on Contact\n"
                "With the rapid development of robotics, hardware tests verify snow saturation drops error by 30%.\n",
                encoding="utf-8",
            )
            res_bad = audit_zh2en.audit_pair(zh_p, en_bad)
            self.assertGreaterEqual(res_bad["fail"], 2, msg=res_bad)
            self.assertEqual(find_check(res_bad, "Numeric & Unit Preservation")["status"], "FAIL")
            self.assertEqual(find_check(res_bad, "Scope Qualifier Fidelity")["status"], "FAIL")
            self.assertEqual(find_check(res_bad, "Chinglish Calques & Traps")["status"], "WARN")

    def test_20_formats_preflight_and_blind_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            els = td / "els.tex"
            els.write_text(
                "\\documentclass[preprint,12pt,authoryear]{elsarticle}\n"
                "\\begin{document}\n"
                "\\begin{highlights}\n"
                "\\item Bounding slip on compacted snow improves pitch stability.\n"
                "\\item Parameter calibration stays separated from holdout trials.\n"
                "\\item Validated up to 15 deg slopes in simulation.\n"
                "\\end{highlights}\n"
                "\\section*{CRediT authorship contribution statement} Author roles.\n"
                "\\section*{Declaration of competing interest} None.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_els = check_format.check_format(els, venue="elsevier")
            self.assertEqual(res_els["fail"], 0, msg=res_els)
            self.assertEqual(res_els["warn"], 0, msg=res_els)

            ral_leak = td / "ral_blind.tex"
            ral_leak.write_text(
                "\\documentclass[letterpaper,10pt,conference]{ieeeconf}\n"
                "\\usepackage{subfigure}\n\\usepackage{subcaption}\n"
                "\\author{Jane Doe}\n"
                "\\begin{document}\nCode: https://github.com/myorg/myrepo\n"
                "\\begin{tabular}{|l|c|}a&b\\end{tabular}\n\\end{document}\n",
                encoding="utf-8",
            )
            res_ral = check_format.check_format(ral_leak, venue="ieee-ral", blind=True)
            self.assertEqual(find_check(res_ral, "Subfigure Package Clash")["status"], "FAIL")
            self.assertEqual(find_check(res_ral, "Double-Blind Anonymization")["status"], "FAIL")
            self.assertEqual(find_check(res_ral, "Table Rules (No Vertical Lines)")["status"], "WARN")

            mdpi = td / "mdpi.tex"
            mdpi.write_text(
                "\\documentclass[machines]{mdpi}\n\\begin{document}\n\\begin{abstract}\n"
                + ("word " * 215)
                + "\n\\end{abstract}\n\\authorcontributions{X.}\n\\end{document}\n",
                encoding="utf-8",
            )
            res_mdpi = check_format.check_format(mdpi, venue="mdpi")
            self.assertEqual(find_check(res_mdpi, "MDPI Abstract Hard Cap")["status"], "FAIL")

    def test_21_zh2en_bidirectional_and_abstract_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            zh_p = td / "full_zh.md"
            en_p = td / "full_en.md"
            zh_p.write_text(
                "# 四足机器人控制研究\n\n## 摘要\n仿真验证表明在 12° 雪坡下误差降低 24.5%，机载估计未标定。\n\n"
                "## 4 结果分析\n仿真中 12 度工况下降 24.5%。\n",
                encoding="utf-8",
            )
            # Abstract omits simulation & uncalibrated qualifiers even though body mentions simulation later,
            # AND introduces an ungrounded 48.9% number not present in ZH.
            en_p.write_text(
                "# Quadruped Control Study\n\n## Abstract\nTrials on 12 degrees slope cut error by 24.5% and boost gain by 48.9%.\n\n"
                "## 4 Results\nSimulated trials use uncalibrated estimates at 12 deg (24.5%).\n",
                encoding="utf-8",
            )
            res = audit_zh2en.audit_pair(zh_p, en_p)
            self.assertEqual(find_check(res, "Numeric & Unit Preservation")["status"], "PASS")
            self.assertEqual(find_check(res, "Hallucinated Metrics Check (EN->ZH)")["status"], "WARN")
            self.assertIn("48.9%", find_check(res, "Hallucinated Metrics Check (EN->ZH)")["note"])
            self.assertEqual(find_check(res, "Abstract Scope Qualifier Fidelity")["status"], "FAIL")

    def test_22_formats_log_and_pdf_preflight(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            tex = td / "main.tex"
            log = td / "main.log"
            pdf = td / "main.pdf"
            tex.write_text(
                "\\documentclass[letterpaper,10pt,conference]{ieeeconf}\n"
                "\\begin{document}\n\\bibliographystyle{IEEEtran}\n\\end{document}\n",
                encoding="utf-8",
            )
            log.write_text(
                "LaTeX Warning: Reference `fig:missing' on page 3 undefined on input line 42.\n"
                "Overfull \\hbox (14.2pt too wide) in paragraph at lines 50--51\n",
                encoding="utf-8",
            )
            # Minimal valid-header byte payload containing 9 pages catalog for RA-L ceiling check
            pdf.write_bytes(b"%PDF-1.4\n1 0 obj\n<< /Type /Pages /Count 9 >>\nendobj\n")
            res = check_format.check_format(tex, venue="ieee-ral")
            self.assertEqual(find_check(res, "LaTeX Log Undefined Refs/Cites")["status"], "FAIL")
            self.assertEqual(find_check(res, "LaTeX Log Overfull Hbox")["status"], "WARN")
            self.assertEqual(find_check(res, "Compiled PDF Page Budget")["status"], "FAIL")

    def test_23_md_to_zh_docx_embeds_real_png(self):
        import struct, zlib
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            png_p = td / "plot.png"
            md_p = td / "paper_img.md"
            docx_p = td / "paper_img.docx"

            def chunk(ctype: bytes, data: bytes) -> bytes:
                c = ctype + data
                return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

            ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
            idat = zlib.compress(b"\x00\xff\x00\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\xff")
            png_p.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))

            md_p.write_text("# 测试实图嵌入论文标题\n\n![图 1 雪坡仿真曲线对比图](plot.png)\n", encoding="utf-8")
            md_to_docx.convert_md_to_docx(md_p, docx_p)
            with zipfile.ZipFile(docx_p, "r") as z:
                names = set(z.namelist())
                self.assertIn("word/media/image1.png", names)
                doc_xml = z.read("word/document.xml").decode("utf-8")
                rels_xml = z.read("word/_rels/document.xml.rels").decode("utf-8")
                ct_xml = z.read("[Content_Types].xml").decode("utf-8")
            self.assertIn("<a:blip r:embed=\"rId3\"/>", doc_xml)
            self.assertIn("media/image1.png", rels_xml)
            self.assertIn('Extension="png"', ct_xml)

    def test_24_anti_ai_syntactic_tells_en_zh_zh2en(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1) EN structural AI tells without hard clichés
            en_ai = td / "en_ai.md"
            en_ai.write_text(
                "# Slip Control on Compacted Snow\n\n## Abstract\n"
                "We utilize a tailored formulation, thereby reducing slip across 15 deg runs by 24.5%.\n\n"
                "## 1. Introduction\nNotably, prior planners ignore sinkage, thereby causing drift. "
                "Moreover, rigid assumptions fail. Furthermore, tests remain limited. "
                "This method is not only compact, but also fast. It is not merely reactive, but rather predictive.\n\n"
                "## 4. Results\nTracking RMSE drops by 24.5% on 15 deg runs. "
                "Overall, these results clearly confirm the effectiveness and superiority of our method.\n",
                encoding="utf-8",
            )
            res_en = audit_en.audit(en_ai, "EN-Robotics")
            self.assertEqual(find_check(res_en, "Mild Stylistic Filler")["status"], "WARN")
            self.assertEqual(find_check(res_en, "AI Syntactic Tells")["status"], "WARN")
            en_tells = find_check(res_en, "AI Syntactic Tells")["note"]
            self.assertIn("thereby/thus", en_tells)
            self.assertIn("hollow effectiveness", en_tells)

            # 2) ZH structural AI tells (fillers, repeated First/Second in body, mechanical couplets, hollow wrap-up)
            zh_ai = td / "zh_ai.md"
            zh_ai.write_text(
                "# 四足机器人控制方法研究\n\n## 摘要\n"
                "针对打滑问题，首先建立模型，其次优化控制，使误差降低 24.5%。\n\n"
                "关键词：四足机器人；雪地力学；控制；滑移\n\n"
                "## 1 建模与设计\n"
                "首先，构建坐标系并推导公式；其次，代入步长计算。值得注意的是，该模块赋能实时求解。\n"
                "首先，设置权重矩阵；其次，引入约束。本研究不仅降低了超调，而且提升了平稳性；一方面减少能耗，另一方面简化结构。\n\n"
                "## 4 结果分析\n"
                "误差降低 24.5%，充分验证了所提方法的有效性与优越性，为后续研究奠定了坚实基础。\n\n"
                "## 参考文献\n[1] 作者. 题名[J]. 机器人, 2024, 46(1): 1-5.\n",
                encoding="utf-8",
            )
            res_zh = audit_zh.audit(zh_ai, "ZH-Core")
            self.assertEqual(find_check(res_zh, "中文AI句式与空洞套话")["status"], "WARN")
            zh_tells = find_check(res_zh, "中文AI句式与空洞套话")["note"]
            self.assertIn("虚词套话", zh_tells)
            self.assertIn("段末空洞总结", zh_tells)
            self.assertIn("首先…其次", zh_tells)
            self.assertIn("机械对偶", zh_tells)

            # 3) ZH->EN translation AI padding check
            zh_src = td / "zh_src.md"
            en_tr_ai = td / "en_tr_ai.md"
            zh_src.write_text("# 标题\n仿真在 200 Hz 下将误差降低 24.5%。\n", encoding="utf-8")
            en_tr_ai.write_text(
                "# Title\nSimulated tests utilize a solver at 200 Hz, effectively reducing error by 24.5%, "
                "thereby ensuring superior tracking and confirming the effectiveness of our design.\n",
                encoding="utf-8",
            )
            res_pair = audit_zh2en.audit_pair(zh_src, en_tr_ai)
            self.assertEqual(find_check(res_pair, "Chinglish Calques & Traps")["status"], "WARN")

    def test_25_academic_register_rejects_colloquialisms(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            en_casual = td / "en_casual.md"
            en_casual.write_text(
                "# Tracking Test on Snow\n\n## Abstract\n"
                "Our controller works well on a lot of snow slopes and gets better tracking pretty fast.\n\n"
                "## 4. Results\nTracking RMSE drops by 24.5%.\n",
                encoding="utf-8",
            )
            res_en = audit_en.audit(en_casual, "EN-Robotics")
            self.assertEqual(find_check(res_en, "Academic Register (Anti-Colloquial)")["status"], "WARN")

            zh_casual = td / "zh_casual.md"
            zh_casual.write_text(
                "# 雪地防滑移控制研究\n\n## 摘要\n该控制器走得挺稳，晃动一下就压下去了，效果很好。\n\n"
                "关键词：四足机器人；雪地力学；防滑控制；步态\n\n## 参考文献\n[1] 作者. 题名[J]. 机器人, 2024.\n",
                encoding="utf-8",
            )
            res_zh = audit_zh.audit(zh_casual, "ZH-Core")
            self.assertEqual(find_check(res_zh, "学术语域(防口水化)")["status"], "WARN")

    def test_26_long_paper_density_avoids_false_ai_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 4,000-word EN paper with 4 legitimate section transitions (~1.0 per 1k words < 2.0 threshold) -> PASS
            filler_body = " ".join(["Legged locomotion over compacted granular media requires bounded slip estimation."] * 360)
            en_long = td / "en_long.md"
            en_long.write_text(
                "# Terrain-Aware Locomotion Control for Quadruped Robots on Snow\n\n"
                "## Abstract\nWe formulate a convex MPC controller over 12 deg compacted snow at 200 Hz, cutting error by 24.5%.\n\n"
                "Keywords: quadruped robot; snow mechanics; convex MPC; slip mitigation; state estimation\n\n"
                f"## 1. Introduction\n{filler_body}\nMoreover, slip estimation stays bounded.\n"
                f"## 2. Formulation\n{filler_body}\nFurthermore, constraint limits hold.\n"
                f"## 3. Setup\n{filler_body}\nAdditionally, parameters freeze prior to testing.\n"
                f"## 4. Results\nMoreover, holdout tracking error drops by 24.5% at 200 Hz on 12 deg runs (Fig. 1).\n"
                "Fig. 1: Lateral velocity tracking error across rigid MPC and slip-aware MPC.\n"
                "## 5. Conclusion\nBounded validation holds on simulated slopes and level snow.\n",
                encoding="utf-8",
            )
            res_en = audit_en.audit(en_long, "EN-Robotics")
            self.assertEqual(find_check(res_en, "AI Syntactic Tells")["status"], "PASS", msg=res_en)

            # 3,000-char ZH thesis excerpt with 1 natural "综上所述" (<3 threshold) -> PASS
            zh_filler = "四足机器人在压实雪坡运行时的足端垂向沉陷与切向滑移存在显著强耦合作用。" * 85
            zh_long = td / "zh_long.md"
            zh_long.write_text(
                "# 四足机器人雪地接触建模与控制研究\n\n## 摘要\n仿真在 200 Hz 下将横向误差降低 24.5%。\n\n"
                f"## 第 1 章 绪论\n{zh_filler}\n综上所述，雪地接触边界约束需与动力学联立求解。\n\n"
                "## 参考文献\n[1] 作者. 文献[J]. 机器人, 2024.\n",
                encoding="utf-8",
            )
            res_zh = audit_zh.audit(zh_long, "ZH-Thesis")
            self.assertEqual(find_check(res_zh, "中文AI句式与空洞套话")["status"], "PASS", msg=res_zh)

    def test_27_burstiness_and_zh_de_chain_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1) Uniform ~20-word sentences -> triggers monotonous sentence rhythm WARN
            mono_sents = [
                f"Controller trial number {i} evaluates quadruped body pitch deviation across flat compacted terrain at steady speed."
                for i in range(1, 10)
            ]
            en_mono = td / "mono.md"
            en_mono.write_text(
                "# Study of Pitch Control\n\n## Abstract\nPitch error drops by 24.5% in 200 Hz tests.\n\n"
                "## 4. Results\n" + " ".join(mono_sents) + " Pitch error drops by 24.5%.\n",
                encoding="utf-8",
            )
            res_mono = audit_en.audit(en_mono, "EN-Robotics")
            self.assertEqual(find_check(res_mono, "AI Syntactic Tells")["status"], "WARN")
            self.assertIn("monotonous sentence rhythm", find_check(res_mono, "AI Syntactic Tells")["note"])

            # 2) Nested 4+ '的' modifiers in multiple ZH sentences -> triggers 长定语'的'字连环
            zh_de = td / "de_chain.md"
            zh_de.write_text(
                "# 雪坡动力学控制研究\n\n## 摘要\n仿真将误差降低 24.5%。\n\n"
                "## 1 引言\n"
                "针对复杂非结构化冰雪路面上的具有强耦合特性的四足机器人的足端滑动的控制问题开展研究。\n"
                "基于极端工况下的考虑了法向压实与切向滑移的球形足端的连续介质力学的模型给出约束。\n\n"
                "## 参考文献\n[1] 作者. 文献[J]. 机器人, 2024.\n",
                encoding="utf-8",
            )
            res_de = audit_zh.audit(zh_de, "ZH-Core")
            self.assertEqual(find_check(res_de, "中文AI句式与空洞套话")["status"], "WARN")
            self.assertIn("长定语'的'字连环", find_check(res_de, "中文AI句式与空洞套话")["note"])

    def test_28_defensive_hedging_detection_en_zh_zh2en(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)

            # 1) EN positive vs negative (concrete physical boundary)
            en_hedged = td / "en_hedged.md"
            en_hedged.write_text(
                "# Snow Locomotion Control Study\n\n## Abstract\n"
                "We formulate a convex MPC lowering tracking RMSE by 24.5%.\n\n"
                "## 4. Results\n"
                "It should be noted that tracking residuals rise due to unavoidable noise, and velocity drift may potentially grow. "
                "Although the method shows promising results, further research is needed.\n",
                encoding="utf-8",
            )
            res_en_bad = audit_en.audit(en_hedged, "EN-Robotics")
            chk_en_bad = find_check(res_en_bad, "Defensive AI Hedging")
            self.assertEqual(chk_en_bad["status"], "WARN", msg=res_en_bad)
            self.assertGreaterEqual(chk_en_bad["value"], 4, msg=chk_en_bad)

            en_bound = td / "en_bound.md"
            en_bound.write_text(
                "# Snow Locomotion Control Study\n\n## Abstract\n"
                "We formulate a convex MPC lowering tracking RMSE by 24.5% in 200 Hz simulation.\n\n"
                "## 4. Results\n"
                "Hardware trials are restricted to level flat snow; sloped traversal is evaluated in simulation. "
                "Tracking RMSE drops by 24.5% across holdout runs.\n",
                encoding="utf-8",
            )
            res_en_ok = audit_en.audit(en_bound, "EN-Robotics")
            self.assertEqual(find_check(res_en_ok, "Defensive AI Hedging")["status"], "PASS", msg=res_en_ok)

            # 2) ZH positive vs negative (concrete physical boundary)
            zh_hedged = td / "zh_hedged.md"
            zh_hedged.write_text(
                "# 四足机器人雪地接触控制研究\n\n## 摘要\n仿真在 200 Hz 下将横向误差降低 24.5%。\n\n"
                "关键词：四足机器人；雪地力学；防滑控制；步态\n\n"
                "## 4 结果分析\n"
                "需要说明的是，受随机干扰影响，峰值误差上升，具体偏差视具体情况而定。"
                "尽管所提控制框架取得了一定成效，但仍存在局部不足，有待进一步深入研究。\n\n"
                "## 参考文献\n[1] 作者. 文献[J]. 机器人, 2024.\n",
                encoding="utf-8",
            )
            res_zh_bad = audit_zh.audit(zh_hedged, "ZH-Core")
            chk_zh_bad = find_check(res_zh_bad, "AI防御性叠甲语句")
            self.assertEqual(chk_zh_bad["status"], "WARN", msg=res_zh_bad)
            self.assertGreaterEqual(chk_zh_bad["value"], 5, msg=chk_zh_bad)

            zh_bound = td / "zh_bound.md"
            zh_bound.write_text(
                "# 四足机器人雪地接触控制研究\n\n## 摘要\n仿真在 200 Hz 下将横向误差降低 24.5%。\n\n"
                "关键词：四足机器人；雪地力学；防滑控制；步态\n\n"
                "## 4 结果分析\n"
                "实机测试仅覆盖硬地与水平雪面静站，斜坡工况基于仿真。误差下降 24.5%。\n\n"
                "## 参考文献\n[1] 作者. 文献[J]. 机器人, 2024.\n",
                encoding="utf-8",
            )
            res_zh_ok = audit_zh.audit(zh_bound, "ZH-Core")
            self.assertEqual(find_check(res_zh_ok, "AI防御性叠甲语句")["status"], "PASS", msg=res_zh_ok)

            # 3) ZH->EN defensive hedge injection vs clean translation
            zh_src = td / "zh_src.md"
            en_tr_hedged = td / "en_tr_hedged.md"
            en_tr_clean = td / "en_tr_clean.md"
            zh_src.write_text("# 标题\n实机测试仅覆盖水平雪面静站，仿真将误差降低 24.5%。\n", encoding="utf-8")
            en_tr_hedged.write_text(
                "# Title\nIt should be noted that flat snow stance may potentially improve stability to some extent while cuts remain 24.5%.\n",
                encoding="utf-8",
            )
            en_tr_clean.write_text(
                "# Title\nHardware trials are restricted to level flat snow static stance; simulated runs lower tracking error by 24.5%.\n",
                encoding="utf-8",
            )
            res_pair_bad = audit_zh2en.audit_pair(zh_src, en_tr_hedged)
            self.assertEqual(find_check(res_pair_bad, "Defensive AI Hedging")["status"], "WARN", msg=res_pair_bad)
            res_pair_ok = audit_zh2en.audit_pair(zh_src, en_tr_clean)
            self.assertEqual(find_check(res_pair_ok, "Defensive AI Hedging")["status"], "PASS", msg=res_pair_ok)

    def test_29_mild_filler_density_and_abstract_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1) Long 3,800-word draft with 1 stray 'leverage' + Abstract '45 kg' -> PASS on both
            body = " ".join(["Quadruped motion on compacted snow demands bounded slip estimation."] * 420)
            long_ok = td / "long_ok.md"
            long_ok.write_text(
                "# Terrain-Aware Control for a 45 kg Quadruped\n\n"
                "## Abstract\nA 45 kg quadruped traverses 12 deg compacted snow while tracking yaw rates.\n\n"
                f"## 1. Introduction\n{body}\nWe leverage static calibration tables.\n"
                "## 4. Results\nTracking RMSE stays within 0.14 m/s across 12 deg trials.\n",
                encoding="utf-8",
            )
            res_ok = audit_en.audit(long_ok, "EN-Robotics")
            self.assertEqual(find_check(res_ok, "Abstract Numeric Metric")["status"], "PASS", msg=res_ok)
            self.assertEqual(find_check(res_ok, "Mild Stylistic Filler")["status"], "PASS", msg=res_ok)

            # 2) Short draft with 1 'utilize' -> still WARN
            short_warn = td / "short_warn.md"
            short_warn.write_text(
                "# Compact Controller\n\n## Abstract\nWe utilize a 12\\% slip bound on snow.\n\n"
                "## 4. Results\nTracking RMSE drops 12\\%.\n",
                encoding="utf-8",
            )
            res_short = audit_en.audit(short_warn, "EN-Robotics")
            self.assertEqual(find_check(res_short, "Abstract Numeric Metric")["status"], "PASS", msg=res_short)
            self.assertEqual(find_check(res_short, "Mild Stylistic Filler")["status"], "WARN", msg=res_short)

    def test_30_zh_abstract_extended_units_and_phrasebook_hygiene(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            zh_p = td / "zh_units.md"
            zh_p.write_text(
                "# 45 kg 四足机器人雪地接触控制研究\n\n## 摘要\n"
                "在 -10 °C 雪面条件下，45 kg 样机膝关节峰值力矩控制在 18 N·m 以内。\n\n"
                "关键词：四足机器人；雪地力学；力矩限制；接触控制\n\n"
                "## 4 结果分析\n"
                "样机质量 45 kg，-10 °C 试验中峰值力矩为 18 N·m。\n\n"
                "## 参考文献\n[1] 作者. 文献[J]. 机械工程学报, 2024.\n",
                encoding="utf-8",
            )
            res = audit_zh.audit(zh_p, "ZH-Core")
            self.assertEqual(find_check(res, "摘要量化指标")["status"], "PASS", msg=res)

        en_pb = (EN_SKILL / "references" / "rhetoric_phrasebook.md").read_text(encoding="utf-8")
        self.assertNotIn("notably,", en_pb.lower())
        zh_pb = (ZH_SKILL / "references" / "rhetoric_phrasebook.md").read_text(encoding="utf-8")
        self.assertNotIn("有效提升了", zh_pb)
        self.assertNotIn("而非", zh_pb)

    def test_31_latex_assembly_and_second_order_openers(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)

            # 1) EN LaTeX assembly leaks + second-order weak openers
            bad_tex = td / "assembly_bad.tex"
            bad_tex.write_text(
                "\\documentclass[journal]{IEEEtran}\n"
                "\\title{Compact Control of Wheeled Quadrupeds on Compacted Snow}\n"
                "\\begin{document}\n\\maketitle\n"
                "\\begin{abstract}\n"
                "Viscoplastic slip control reduces lateral drift by 24.5\\% at 200 Hz across simulated 12 deg slopes.\n"
                "\\end{abstract}\n"
                "\\section{Results}\n"
                "The preceding section introduced the setup and data in summary_metrics.csv with Diff. errors. "
                "Herny et al. reported strong coupling. As seen in Fig. 6(d), drift falls by 24.5\\%, and drops by 12\\% and 18\\%, respectively, for pitch and roll, respectively.\n"
                "Table 1 shows aggregate metrics.\n\n"
                "We froze parameters. We evaluated slopes. We logged torque residuals.\n"
                "\\begin{figure}[t]\\caption{Figure~\\ref{fig:1}. Tracking curve.}\\label{fig:1}\\end{figure}\n"
                "\\section*{Declarations}\\textbf{\\textbf{Ethics:}} None.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_en = audit_en.audit(bad_tex, "EN-Robotics")
            chk_asm = find_check(res_en, "LaTeX Assembly & Data-File Hygiene")
            self.assertEqual(chk_asm["status"], "WARN", msg=res_en)
            for needle in ["summary_metrics.csv", "Diff.", "duplicate Figure/Table prefix", "nested \\textbf", "hardcoded Fig./Table", "et al. missing"]:
                self.assertIn(needle, chk_asm["note"], msg=chk_asm)

            chk_weak = find_check(res_en, "Second-Order Weak Openers")
            self.assertEqual(chk_weak["status"], "WARN", msg=res_en)
            for needle in ["Table X shows", "metatext opener", "double 'respectively'", "3+ consecutive 'We"]:
                self.assertIn(needle, chk_weak["note"], msg=chk_weak)

            res_fmt = check_format.check_format(bad_tex, venue="ieee-tro")
            self.assertEqual(find_check(res_fmt, "LaTeX Caption & Formatting Hygiene")["status"], "WARN", msg=res_fmt)

            # 2) ZH weak table openers, metatext openers & data-file/Diff. leaks
            bad_zh = td / "zh_weak2.md"
            bad_zh.write_text(
                "# 轮腿悬架控制优化研究\n\n## 摘要\n仿真将垂向加速度降低 24.5%。\n\n"
                "关键词：轮腿机器人；主动悬架；控制；优化\n\n"
                "## 4 结果分析\n"
                "上一节给出权重设置，表 1 显示仿真均值与 Diff. 结果，原始导出见 metrics_v2.csv。\n\n"
                "## 参考文献\n[1] 作者. 文献[J]. 机械工程学报, 2024.\n",
                encoding="utf-8",
            )
            res_zh = audit_zh.audit(bad_zh, "ZH-Core")
            chk_zh2 = find_check(res_zh, "二阶弱起句与文件名残留")
            self.assertEqual(chk_zh2["status"], "WARN", msg=res_zh)
            for needle in ["表号弱起句", "元话语弱起句", "metrics_v2.csv", "Diff."]:
                self.assertIn(needle, chk_zh2["note"], msg=chk_zh2)

    def test_32_figure_curation_and_check_figures(self):
        import struct, zlib
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            fig_dir = td / "figures"
            fig_dir.mkdir()

            def make_png(path: Path, w: int, h: int):
                def chunk(ct: bytes, d: bytes) -> bytes:
                    c = ct + d
                    return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
                ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
                raw_rows = b"".join(b"\x00" + (b"\xff\xff\xff" * w) for _ in range(h))
                path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw_rows)) + chunk(b"IEND", b""))

            make_png(fig_dir / "hi_render.png", 1600, 1050)
            make_png(fig_dir / "low_res.png", 500, 300)
            (fig_dir / "plot_vec.pdf").write_bytes(b"%PDF-1.4\n1 0 obj<<>>endobj\n")

            res_single = check_figures.check_target(fig_dir, column="single")
            by_name_s = {x["file"]: x for x in res_single["images"]}
            self.assertEqual(by_name_s["hi_render.png"]["status"], "PASS")
            self.assertEqual(by_name_s["plot_vec.pdf"]["status"], "PASS")
            self.assertEqual(by_name_s["low_res.png"]["status"], "FAIL")

            res_double = check_figures.check_target(fig_dir, column="double")
            by_name_d = {x["file"]: x for x in res_double["images"]}
            self.assertEqual(by_name_d["hi_render.png"]["status"], "WARN")  # 223.5 PPI (200-299)

            bad_tex = td / "fig_bad.tex"
            bad_tex.write_text(
                "\\documentclass[journal]{IEEEtran}\n\\begin{document}\n"
                "We show results below.\n"
                "\\begin{figure}[H]\\includegraphics{figures/hi_render.png}\\caption{Figure~\\ref{fig:1}. (a) First; (b) Second.}\\label{fig:1}\\end{figure}\n"
                "\\begin{figure}[H]\\includegraphics{figures/missing_pic.png}\\caption{Short.}\\label{fig:2}\\end{figure}\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_tex = check_figures.check_target(bad_tex, column="single")
            mc = {x["item"]: x for x in res_tex["manuscript_checks"]}
            self.assertEqual(mc["Referenced Image Paths"]["status"], "FAIL")
            self.assertEqual(mc["Float Placement ([H] Overuse)"]["status"], "WARN")
            self.assertEqual(mc["Caption Duplicate Prefix"]["status"], "WARN")
            self.assertEqual(mc["Self-Contained Captions (>=6w)"]["status"], "WARN")
            self.assertEqual(mc["Subpanel-to-Prose Citation"]["status"], "WARN")

            good_tex = td / "fig_good.tex"
            good_tex.write_text(
                "\\documentclass[journal]{IEEEtran}\n\\begin{document}\n"
                "The peak pressure bulb expands (Fig.~\\ref{fig:ok}(a)) while the lateral berm stabilizes (Fig.~\\ref{fig:ok}(b)).\n"
                "\\begin{figure}[t]\\includegraphics{figures/plot_vec.pdf}\\caption{Vertical cross-section (a) and 3D oblique surface view (b) under steady snow drag.}\\label{fig:ok}\\end{figure}\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_good = check_figures.check_target(good_tex, column="single")
            self.assertEqual(res_good["fail"], 0, msg=res_good)
            self.assertEqual(res_good["warn"], 0, msg=res_good)

    def test_33_title_and_heading_quality_en_and_zh(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)

            en_good = td / "en_good.tex"
            en_good.write_text(
                "\\documentclass[journal]{IEEEtran}\n"
                "\\title{Slip-Compensated Whole-Body MPC for Quadruped Locomotion on Compacted Snow}\n"
                "\\begin{document}\n\\maketitle\n"
                "\\begin{abstract}Legged locomotion suffers slip. We cut RMSE by 34.2% across 24 runs.\\end{abstract}\n"
                "\\section{Introduction}\nSee [1].\n"
                "\\section{System Modeling and Control}\n"
                "\\subsection{Foot--Snow Viscoplastic Contact Law}\nText.\n"
                "\\subsection{Convex QP Torque Allocation}\nText.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_en_ok = audit_en.audit(en_good, "EN-Robotics")
            chk_en_ok = find_check(res_en_ok, "Title & Heading Quality")
            self.assertEqual(chk_en_ok["status"], "PASS", msg=chk_en_ok)

            en_bad = td / "en_bad.tex"
            en_bad.write_text(
                "\\documentclass[journal]{IEEEtran}\n"
                "\\title{A Novel Study on Quadruped Walking.}\n"
                "\\begin{document}\n\\maketitle\n"
                "\\begin{abstract}We cut RMSE by 10%.\\end{abstract}\n"
                "\\section{Methodology.}\n"
                "\\subsection{Results}\nText.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            res_en_bad = audit_en.audit(en_bad, "EN-Robotics")
            chk_en_bad = find_check(res_en_bad, "Title & Heading Quality")
            self.assertEqual(chk_en_bad["status"], "WARN", msg=chk_en_bad)
            for needle in ["weak title opener", "title fluff", "title trailing period", "heading trailing period", "bare generic subsection"]:
                self.assertIn(needle, chk_en_bad["note"], msg=chk_en_bad)

            zh_good = td / "zh_good.md"
            zh_good.write_text(
                "# 考虑滑移补偿的四足机器人雪坡全身控制\n\n"
                "## 摘要\n\n"
                "针对四足机器人在压实雪坡上的横向滑移问题，将滑移偏置估计嵌入全身模型预测控制框架，在 12° 雪坡仿真中横向跟踪均方根误差降低 34.2%。\n\n"
                "## 1 引言\n\n国内外学者开展了广泛研究[1-3]。\n\n"
                "## 2 动力学建模与控制设计\n\n"
                "### 2.1 球形足端沉陷与方向滑移本构\n\n正文。\n\n"
                "### 2.2 摩擦锥约束凸优化分配\n\n正文。\n",
                encoding="utf-8",
            )
            res_zh_ok = audit_zh.audit(zh_good, "ZH-Core")
            chk_zh_ok = find_check(res_zh_ok, "题名与各级标题规范")
            self.assertEqual(chk_zh_ok["status"], "PASS", msg=chk_zh_ok)

            zh_bad = td / "zh_bad.md"
            zh_bad.write_text(
                "# 关于一种新型高效四足机器人控制的研究。\n\n"
                "## 摘要\n\n"
                "横向跟踪均方根误差降低 10%。\n\n"
                "## 2 方法。\n\n"
                "### 3.1 结果\n\n正文。\n",
                encoding="utf-8",
            )
            res_zh_bad = audit_zh.audit(zh_bad, "ZH-Core")
            chk_zh_bad = find_check(res_zh_bad, "题名与各级标题规范")
            self.assertEqual(chk_zh_bad["status"], "WARN", msg=chk_zh_bad)
            for needle in ["题名弱起手", "题名含虚词/套话", "题名末尾含句号/感叹号", "标题末尾含标点", "空泛光杆小节名"]:
                self.assertIn(needle, chk_zh_bad["note"], msg=chk_zh_bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
