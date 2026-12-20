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
    ],
)
def test_declaration_gate_fails(tmp_path, engine, planning, needles):
    problems = engines.check_declaration(_episode(tmp_path / "ep", engine, planning))
    assert len(problems) == 1, problems
    for needle in needles:
        assert needle in problems[0], problems[0]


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
