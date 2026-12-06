---
name: eng-paper-zh2en
description: Translate and structurally reconstruct Chinese engineering manuscripts into idiomatic IEEE, Elsevier, Copernicus, or Springer English prose for quadruped and wheel-legged robots, active suspension, multibody dynamics, and snow/deformable terramechanics. Use when translating Chinese abstracts, full sections, captions, tables, or rebuttal letters into publication-grade English while preserving exact numbers, units, and scope boundaries.
---

# Chinese-to-English Engineering Translation (`eng-paper-zh2en`)

Do not translate Chinese academic sentences word-by-word. Reconstruct clause order, grammatical subjects, and information boundaries to match English engineering conventions while keeping the source paper's numbers, physical claims, and scope qualifiers intact.

## Route by Translation Task

| Request | Read First |
| :--- | :--- |
| Abstract or sentence-structure splitting (ZH -> EN) | [Translation principles](references/translation_principles.md), [bilingual readings](references/bilingual_readings.md) |
| Legged robot, suspension, dynamics & snow terminology | [Domain glossary](references/domain_glossary_zh2en.md) |
| Fixing Chinglish drafts, calques, or long run-on sentences | [Chinglish rewrites](references/chinglish_rewrites.md) |
| Target-journal style, class, or formatting rules | Switch to companion skill `eng-paper-formats` or `eng-paper-en` |

For a paragraph, abstract, caption, or table translation, deliver the restructured English directly without unnecessary filler. For a full-paper translation, confirm the target English venue (`EN-Robotics` IEEE vs. `EN-Mechanics` Elsevier/Copernicus) before choosing citation macros, section tense, and caption style.

## Non-Negotiable Translation Guardrails

1. **Preserve Evidence & Scope Qualifiers**: Never inflate `仿真` into hardware claims, `平雪静态支撑` into general outdoor locomotion, `未标定机载估算` into 3D ground truth, or `仅限` / `受限于` caveats into unqualified superiority claims.
2. **Preserve Every Number & Unit**: Every percentage, frequency (`Hz`), angle (`deg`), pressure (`kPa`/`MPa`), speed (`m/s`), and sample count (`n`) in the Chinese source must appear with identical values and SI units in the English translation.
3. **Avoid False-Friend Mistranslations**: Do not translate dry-snow `压实率 / 密实度` as `saturation` (`saturation` denotes liquid water fraction), do not collapse `残余足印深` into `instantaneous sinkage`, and do not translate `留出验证组` as `brand-new blind test`.
4. **Restructure Clauses, Keep Labels Exact**: Split dense 50–90-character Chinese stacked modifiers (`基于……的……在……下的……`) into clean Subject-Verb-Object clauses or `method + via/under/using` phrases, while keeping equation, figure, table, and `[1]`/`\cite{...}` keys synced 1-to-1.
5. **Prevent AI Padding, Defensive Hedging & Casual Dilution**: Never translate concise Chinese into bloated LLM English (`utilize`, `facilitate`, `effectively mitigates`, `, thereby ensuring...`), defensive hedging (`It should be noted that`, `to some extent`, `may potentially`), or casual phrasing (`works well`, `a lot of`, `pretty fast`); match formal journal register using [Chinglish rewrites](references/chinglish_rewrites.md) and matched examples in `eng-paper-en`.

## Bilingual Verification Script

Run `scripts/audit_zh2en.py` (Python 3.10+) to audit a Chinese source draft against its English translation (`.md`, `.tex`, or `.docx`):

```bash
python scripts/audit_zh2en.py source_zh.md translated_en.md
```

The checker verifies numeric/unit preservation, scope-qualifier fidelity (`仿真`/`平雪`/`静站`/`未标定`/`仅限`), figure/table/reference parity, over-long run-on sentences, and common Chinglish or domain terminology traps.
