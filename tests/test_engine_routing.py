"""视频引擎路由协议（I-146）：决策表 × 流程图 × 声明门三处同源。

references/ENGINE-ROUTING.md 的决策表与 mermaid 流程图各写一遍规则 ID，engines.py
的一致性门再持有一份取值域；三处任一改了而其余没跟，测试即红。声明门的正反用例
钉住「存量 Remotion 集缺声明不报、HF 集缺声明即报、两处取值不一致点名双方」。
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import engines  # noqa: E402 - conftest 已注入 scripts/
import pipeline  # noqa: E402

REFERENCES = Path(__file__).resolve().parent.parent / "references"
ROUTING = REFERENCES / "ENGINE-ROUTING.md"


def _section(text: str, title: str) -> str:
    start = text.index(f"## {title}")
    end = text.find("\n## ", start + 1)
    return text[start : end if end != -1 else None]


def test_rule_ids_match_between_table_flowchart_and_gate():
    text = ROUTING.read_text(encoding="utf-8")
    table = set(re.findall(r"^\| (R\d+) ", _section(text, "二、决策表"), re.MULTILINE))
    chart = _section(text, "三、判定流程")
    chart = chart[
        chart.index("```mermaid") : chart.index("```", chart.index("```mermaid") + 3)
    ]
    flow = set(re.findall(r"\bR\d+\b", chart))
    assert table, "决策表没解析出规则行（表格形态变了？本门不得空转）"
    assert table == flow, (
        f"表有图无 {sorted(table - flow)}，图有表无 {sorted(flow - table)}"
    )
    assert table == set(engines.RULE_IDS), (
        f"engines.RULE_IDS 与决策表不一致：{sorted(table ^ set(engines.RULE_IDS))}"
    )


def test_rule_engine_map_matches_decision_table():
    """声明门的规则表 = 决策表的推荐引擎列（F0/F1 记 None，两种都认）与回退路径列里的引擎。"""
    rows = re.findall(
        r"^\| (R\d+) [^|]*\| [^|]*\| ([^|]+?) \| ([^|]+?) \|",
        _section(ROUTING.read_text(encoding="utf-8"), "二、决策表"),
        re.MULTILINE,
    )
    assert len(rows) == len(engines.RULE_IDS), rows
    table = {}
    for rule, rec, fallback in rows:
        m = re.match(r"(remotion|hyperframes)", fallback)
        table[rule] = engines.Rule(
            None if rec in ("F0", "F1") else rec, m[1] if m else None
        )
    assert table == engines.RULES


@pytest.mark.parametrize("doc", ["ENGINE-ROUTING.md", "02-planning.md"])
def test_documented_declaration_examples_parse(doc):
    """规格里给出的声明示例必须过门的解析器：文档教的格式就是门认的格式。"""
    text = (REFERENCES / doc).read_text(encoding="utf-8")
    examples = re.findall(
        r"`(渲染引擎: (?:remotion|hyperframes)（R\d+；[^`]+）)`", text
    )
    assert examples, f"{doc} 没有可解析的声明示例"
    for ex in examples:
        assert engines.DECLARATION_RE.match(ex), ex


def _episode(base: Path, engine: str | None, planning: str | None) -> Path:
    base.mkdir(parents=True)
    if engine is not None:
        (base / "pipeline.toml").write_text(
            f'[render]\nengine = "{engine}"\n', encoding="utf-8"
        )
    if planning is not None:
        (base / "script").mkdir()
        (base / "script" / "planning.md").write_text(planning, encoding="utf-8")
    return base


HEAD = "成本档位: 草集\n"
BODY = "\n## 一、定位表\n\n| 平台 | B 站 |\n"
#: 真实语料的头部形态：H1 标题与引用块在上，成本档位在其后（negentropy 30 份里 29 份）。
H1 = "# 策划案：示例集\n\n> 信源：示例论文；受众：泛科技。\n\n"


@pytest.mark.parametrize(
    ("engine", "planning"),
    [
        ("hyperframes", None),  # 还没到 ② 策划
        (None, HEAD + BODY),  # 存量 Remotion 集：缺声明不报
        ("remotion", HEAD + BODY),
        (None, HEAD + "渲染引擎: remotion（R9；回退 无）\n" + BODY),
        ("hyperframes", HEAD + "渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY),
        ("hyperframes", HEAD + "渲染引擎: hyperframes (R7; 回退 remotion)\n" + BODY),
        (
            None,
            HEAD
            + "渲染引擎：remotion（R0；回退 无）回退自 hyperframes，原因：字重不对\n"
            + BODY,
        ),
        # 第五章回退：规则不变、引擎换成该规则回退路径里的引擎、回退槽写「无」
        (
            None,
            HEAD
            + "渲染引擎: remotion（R8；回退 无）回退自 hyperframes，原因：图表镜头超时\n"
            + BODY,
        ),
        (
            None,
            HEAD
            + "渲染引擎: remotion（R7; 回退 无）回退自 hyperframes, 原因: DOM 太重\n"
            + BODY,
        ),
        (
            "hyperframes",
            HEAD
            + "渲染引擎: hyperframes（R5；回退 无）回退自 remotion，原因：owner 看帧确认字重\n"
            + BODY,
        ),
        # R0、R1 两种引擎都认，回退槽可写另一种
        ("hyperframes", HEAD + "渲染引擎: hyperframes（R0；回退 remotion）\n" + BODY),
        # H1 与引用块在上：改前遇 H1 即停，HF 集被误报缺声明
        (
            "hyperframes",
            H1 + HEAD + "渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY,
        ),
        (None, H1 + HEAD + BODY),
    ],
)
def test_declaration_gate_passes(tmp_path, engine, planning):
    assert engines.check_declaration(_episode(tmp_path / "ep", engine, planning)) == []


@pytest.mark.parametrize(
    ("engine", "planning", "needles"),
    [
        ("hyperframes", HEAD + BODY, ["缺渲染引擎声明"]),
        (
            None,
            HEAD + "渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY,
            ["声明 hyperframes", "生效值是 remotion"],
        ),
        (
            "hyperframes",
            HEAD + "渲染引擎: remotion（R9；回退 无）\n" + BODY,
            ["声明 remotion", "生效值是 hyperframes"],
        ),
        (None, HEAD + "渲染引擎: remotion\n" + BODY, ["格式不对"]),
        (None, HEAD + "渲染引擎: lottie（R9；回退 无）\n" + BODY, ["'lottie'"]),
        (None, HEAD + "渲染引擎: remotion（R12；回退 无）\n" + BODY, ["'R12'"]),
        (None, HEAD + "渲染引擎: remotion（R9；回退 canvas）\n" + BODY, ["'canvas'"]),
        # 标题之后的声明不算头部声明：HF 集照样按缺声明报
        (
            "hyperframes",
            HEAD + BODY + "渲染引擎: hyperframes（R8；回退 remotion）\n",
            ["缺渲染引擎声明"],
        ),
        # 真实头部形态下 Remotion 集误声明 hyperframes：改前遇 H1 即停、静默通过
        (
            None,
            H1 + HEAD + "渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY,
            ["声明 hyperframes", "生效值是 remotion"],
        ),
        (
            None,
            H1 + "> 渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY,
            ["声明 hyperframes", "生效值是 remotion"],
        ),
        # HF 只经 R0、R1、R7、R8 与 R5 的回退进入：改前只查 ID 在 R0 至 R9 之内
        (
            "hyperframes",
            HEAD + "渲染引擎: hyperframes（R9；回退 无）\n" + BODY,
            ["规则 R9 只能配 remotion"],
        ),
        (
            "hyperframes",
            HEAD + "渲染引擎: hyperframes（R3；回退 无）\n" + BODY,
            ["规则 R3 只能配 remotion"],
        ),
        # S1：引擎是该规则的回退引擎时，右括号后须写「回退自 <推荐引擎>，原因：…」
        (
            None,
            HEAD + "渲染引擎: remotion（R7；回退 无）\n" + BODY,
            ["回退自 hyperframes"],
        ),
        (
            None,
            HEAD + "渲染引擎: remotion（R8；回退 无）回退自 hyperframes\n" + BODY,
            ["原因"],
        ),
        (
            None,
            HEAD + "渲染引擎: remotion（R8；回退 无）回退自 remotion，原因：x\n" + BODY,
            ["回退自 hyperframes"],
        ),
        (
            "hyperframes",
            HEAD + "渲染引擎: hyperframes（R5；回退 remotion）\n" + BODY,
            ["回退自 remotion"],
        ),
        # S2：回退槽对表——不能是自己，回退后写「无」，推荐引擎只能写表里的回退引擎或「无」
        (
            "hyperframes",
            HEAD + "渲染引擎: hyperframes（R8；回退 hyperframes）\n" + BODY,
            ["回退槽"],
        ),
        (
            None,
            HEAD + "渲染引擎: remotion（R9；回退 hyperframes）\n" + BODY,
            ["回退槽"],
        ),
        (
            None,
            HEAD
            + "渲染引擎: remotion（R7；回退 hyperframes）回退自 hyperframes，原因：x\n"
            + BODY,
            ["回退槽"],
        ),
        (
            "hyperframes",
            HEAD + "渲染引擎: hyperframes（R1；回退 hyperframes）\n" + BODY,
            ["回退槽"],
        ),
    ],
)
def test_declaration_gate_fails(tmp_path, engine, planning, needles):
    problems = engines.check_declaration(_episode(tmp_path / "ep", engine, planning))
    assert len(problems) == 1, problems
    for needle in needles:
        assert needle in problems[0], problems[0]


def test_fallback_slot_message_has_no_stray_space(tmp_path):
    """第三轮评审 N5：「只能写 「无」」多一个空格，全角括号前不留空格。"""
    planning = HEAD + "渲染引擎: remotion（R9；回退 hyperframes）\n" + BODY
    problems = engines.check_declaration(_episode(tmp_path / "ep", None, planning))
    assert len(problems) == 1 and "回退槽只能写「无」" in problems[0], problems


def test_missing_declaration_message_names_both_scan_boundaries(tmp_path):
    """S3：扫描遇 `##` 节标题或表格行即停，缺声明的报错要把两种边界都说出来。"""
    planning = (
        HEAD + "| 平台 | B 站 |\n渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY
    )
    problems = engines.check_declaration(
        _episode(tmp_path / "ep", "hyperframes", planning)
    )
    assert len(problems) == 1 and "缺渲染引擎声明" in problems[0]
    assert "`##` 节标题" in problems[0] and "表格行" in problems[0], problems[0]


def test_fallback_chapter_sample_line_passes_the_gate(tmp_path):
    """第五章的回退样例行照抄进 planning.md 必须过门：文档教的回退写法就是门认的写法。"""
    chapter = _section(ROUTING.read_text(encoding="utf-8"), "五、回退与改判")
    samples = re.findall(
        r"`(渲染引擎: (remotion|hyperframes)（R\d+；[^`]*回退自[^`]+)`", chapter
    )
    assert samples, "第五章缺「回退自」样例行"
    for i, (line, engine) in enumerate(samples):
        root = _episode(tmp_path / f"ep{i}", engine, HEAD + line + "\n" + BODY)
        assert engines.check_declaration(root) == [], line


def test_check_runs_declaration_gate_before_content_gates(
    monkeypatch, tmp_path, capsys
):
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    bad = _episode(
        tmp_path / "bad",
        None,
        HEAD + "渲染引擎: hyperframes（R8；回退 remotion）\n" + BODY,
    )
    assert pipeline.cmd_check(bad, {}) == 1
    assert commands == []  # 内容门没跑
    out = capsys.readouterr().out
    assert "FAIL 渲染引擎声明" in out and "生效值是 remotion" in out

    good = _episode(tmp_path / "good", None, HEAD + BODY)
    assert pipeline.cmd_check(good, {}) == 0
    assert any("check_script.py" in " ".join(c) for c in commands)
