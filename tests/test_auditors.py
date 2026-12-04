# -*- coding: utf-8 -*-
"""
Automated end-to-end test suite (v2) for eng-paper-skills:
  1) Good EN .tex + auto-detected external .bib + Intro citations + figure/table labels
  2) Flawed EN .md manuscript (AI clichés, [VERIFY], [1] in abstract, code leak, copy-paste conclusion, orphan fig, terse caption, low-cite intro)
  3) Good ZH .docx binary manuscript (valid OOXML zip + bilingual Abstract + Intro citations + captioned fig)
  4) Flawed ZH .md manuscript (colon title, AI clichés, banned syntax, snow saturation trap, placeholder, orphan fig, terse caption, missing bilingual Abstract)
  5) Skill structural integrity (YAML frontmatter, <160 lines, valid relative links, zero private paths)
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


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit_en = load_module("audit_en", EN_SKILL / "scripts" / "audit_en.py")
audit_zh = load_module("audit_zh", ZH_SKILL / "scripts" / "audit_zh.py")


def build_minimal_docx(out_path: Path, paragraphs: list[str]) -> None:
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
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


class TestEngPaperSkillsV2(unittest.TestCase):
    def test_01_good_en_latex_with_external_bib_and_v2_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            bib_entries = []
            for i in range(1, 29):
                yr = 2023 if i <= 14 else 2018
                bib_entries.append(
                    f"@article{{ref{i},\n  author={{Author {i}}},\n  title={{Paper {i}}},\n  journal={{IEEE Trans. Robot.}},\n  year={{{yr}}}\n}}"
                )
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
                "The proposed controller lowers peak slip ratio from 0.42 to 0.14 on 12 deg snow (Fig.~\\ref{fig:slip}).\n"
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
            self.assertEqual(find_check(res, "Intro Citation Density")["status"], "PASS")
            self.assertEqual(find_check(res, "Orphan Figures/Tables")["status"], "PASS")
            self.assertEqual(find_check(res, "Caption Completeness (>=6 words)")["status"], "PASS")

    def test_02_flawed_en_markdown_catches_v1_and_v2_traps(self):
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

    def test_03_good_zh_docx_manuscript_v2(self):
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
                "引入滑移前馈补偿后，机器人横向速度跟踪误差峰值由 0.24 m/s 降至 0.08 m/s（图 1）。",
                "图 1 12°压实雪坡下三种控制器横向速度跟踪误差曲线（n=5）",
                "5 结论",
                "本文建立了球形足端雪地黏塑性接触耦合控制框架，揭示了压实密度与坡度梯度对足端切向极限牵引力的约束规律；受限于试验条件，实机验证目前限于水平雪面静态支撑，后续将开展低温密封防护下的斜坡动态实验。",
                "参考文献",
            ]
            for i in range(1, 16):
                yr = 2024 if i <= 9 else 2016
                paras.append(f"[{i}] 作者{i}. 四足机器人雪地接触建模与控制研究[J]. 机械工程学报, {yr}, 60(1): 10-20.")
            build_minimal_docx(docx_path, paras)

            res = audit_zh.audit(docx_path)
            self.assertEqual(res["fail"], 0, msg=res)
            self.assertEqual(res["warn"], 0, msg=res)
            self.assertEqual(find_check(res, "英文双语摘要完整性")["status"], "PASS")
            self.assertEqual(find_check(res, "引言引文密度")["status"], "PASS")
            self.assertEqual(find_check(res, "孤立图表交叉引用")["status"], "PASS")
            self.assertEqual(find_check(res, "图题信息量(>=8字)")["status"], "PASS")

    def test_04_flawed_zh_markdown_catches_v1_and_v2_traps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_zh.md"
            abs_zh = "随着科技的飞速发展，本文研究雪坡四足控制 [1]，见图 1。实测雪的饱和度与 bottom_hit 结果写在这里 [待补实验数据]，增幅[X%]。"
            long_intro = "四足机器人在复杂冰雪地面环境下的自主运动控制与稳定性研究已经成为当前机器人领域的重要热点方向之一，在极地科考、抢险救援以及极端寒区巡检等诸多应用场景中具有极其重要的研究价值[1]。" * 2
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
            res = audit_zh.audit(p)
            self.assertGreaterEqual(res["fail"], 4, msg=res)
            self.assertEqual(find_check(res, "英文双语摘要完整性")["status"], "WARN")
            self.assertEqual(find_check(res, "引言引文密度")["status"], "WARN")
            self.assertEqual(find_check(res, "孤立图表交叉引用")["status"], "WARN")
            self.assertEqual(find_check(res, "图题信息量(>=8字)")["status"], "WARN")
            self.assertEqual(find_check(res, "未清理占位符")["status"], "FAIL")

    def test_05_skill_integrity_and_privacy(self):
        for skill_dir, expected_name in [(EN_SKILL, "eng-paper-en"), (ZH_SKILL, "eng-paper-zh")]:
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.exists())
            txt = skill_md.read_text(encoding="utf-8")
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
                "The proposed controller lowers peak slip ratio by 40\\% on 12 deg snow (Fig.~\\ref{fig:slip_cmp}).\n"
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
            self.assertEqual(find_check(res, "Title Length")["value"], 10)
            self.assertEqual(find_check(res, "Intro Citation Density")["status"], "PASS")
            self.assertEqual(find_check(res, "Orphan Figures/Tables")["status"], "PASS")
            self.assertEqual(find_check(res, "Caption Completeness (>=6 words)")["status"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
