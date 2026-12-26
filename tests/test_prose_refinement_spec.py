"""成文规格的回归锚：依据分层与事实订正（I-095）、用词两条与检查表计数（I-149）。

I-095 订正的是 Markdown 长行里的半句（一句依据分层与三处事实表述），纯文字
事实没有行为测试可执法，行锚是防回退的最低成本形态（写法同
test_directing_craft / test_voice_tiers 的文档级锚定执法）：
  1. 05 §八依据按来源性质分层；[18] 只是该文实验条件下的结论，不得回写成
     「清楚流畅的科普视频反而没有学习增益」的通则；
  2. story 档不是新集的默认配音（新集缺省引擎是 edge，story 档是克隆升档
     引擎的默认风格档，见 07 两档表），05 两处旧括注「新集终声档默认」读作
     新集默认走终声、与 07 两档表矛盾，不得回退；
  3. DIRECTING-CRAFT 的 13 CPS 是屏幕阅读速度的估值、未校准，限定语须留在
     含该数值的同一行；
  4. 研究文档写的检查表范围「Z1–Z<n>」与 05 第八节的表一致：n 从表里现数，不写死，
     以后加条目不用改这里的数字；
  5. 研究文档 docs/research/directing-craft.md「已知局限」②（read-time 公式常数）
     里 13 CPS 记「来源未核实」（I-102），不得回写成与有出处的常数并列的
     「来自文献」；「未经本仓校准，仅作人工判据参考」仍覆盖三个常数，且与
     DIRECTING-CRAFT 含 13 CPS 的行口径一致。

I-149 追加：05 第八节 Z15（生造词、网络黑话、方言）与 Z16（一样东西全片一个叫法）在表，
且开头写明这两条出现一处就改：等命中特征簇才动手的话，单个听不懂的词就会放过去。两条的
改法和例外钉整句，Z16 不许误伤 03 只上角标、不口播的英文专名。
"""

from __future__ import annotations

import re

import pytest
from helpers import lines_with, read_ref
from paths import skill_root

RESEARCH = skill_root() / "docs" / "research" / "prose-refinement.md"
DIRECTING_RESEARCH = skill_root() / "docs" / "research" / "directing-craft.md"

#: 05 第八节检查表的条目行 `| Z<n> | …`，与别处引用范围的写法 `Z1–Z<n>`。
Z_ROW_RE = re.compile(r"^\| Z(\d+) \|", re.MULTILINE)
Z_RANGE_RE = re.compile(r"Z1–Z(\d+)")


def test_evidence_tiering_and_fact_corrections():
    """I-095：05 依据分层与两处事实订正、13 CPS 未校准限定。"""
    spec = read_ref("05-prose-refinement.md")
    assert "反而没有学习增益" not in spec, (
        "05 回写了「反而没有学习增益」：[18] 只支持其实验条件下的结论，"
        "不支持「清楚流畅的科普视频没有学习增益」的通则（I-095）"
    )
    assert "新集终声档默认" not in spec, (
        "05 回写了「新集终声档默认」：新集缺省引擎是 edge，story 档是克隆升档"
        "引擎的默认风格档，旧串与 07 两档表矛盾（I-095）"
    )
    assert "依据按来源性质分层" in spec, (
        "05 §八缺「依据按来源性质分层」：依据列混用作者文论、英文广播从业者"
        "文章、社区/厂商清单与英文语料研究，不分层则读者无从判断可迁移性"
    )

    craft = read_ref("DIRECTING-CRAFT.md")
    assert lines_with(craft, "13 CPS", "未校准"), (
        "DIRECTING-CRAFT 含「13 CPS」的行缺「未校准」：13 CPS 是屏幕阅读速度的"
        "估值、暂无核实来源，限定语须与数值同行（I-095）"
    )


def test_checklist_range_in_research_matches_the_table():
    """研究文档里每处「Z1–Z<n>」都等于 05 检查表的实际条数，条目从 Z1 起连续无缺。

    计数曾停在 Z1–Z13 没跟着表走（I-095）；写死数字的断言又让每次加条目都要改测试
    （I-149），改成从表里现数。
    """
    rows = [int(n) for n in Z_ROW_RE.findall(read_ref("05-prose-refinement.md"))]
    assert rows, "05 第八节没扫到 `| Z<n> |` 条目行（表的写法变了？本门不得空转）"
    assert rows == list(range(1, len(rows) + 1)), f"检查表编号有缺漏或重复：{rows}"
    ranges = [int(n) for n in Z_RANGE_RE.findall(RESEARCH.read_text(encoding="utf-8"))]
    assert ranges, "研究文档没写检查表范围「Z1–Z<n>」"
    assert set(ranges) == {len(rows)}, (
        f"研究文档的检查表计数须与 05 检查表一致：写到 Z{ranges}，表里有 {len(rows)} 条"
    )


@pytest.mark.parametrize(
    "needles",
    [
        pytest.param(("特征簇", "Z15、Z16 例外，出现一处就改"), id="single-hit"),
        pytest.param(
            (
                "| Z15 |",
                "生造词、网络黑话、方言",
                "换成外行一听就懂的普通说法",
                "不另造一个",
            ),
            id="plain-words",
        ),
        pytest.param(
            (
                "| Z16 |",
                "全片一个叫法，口播、画面文字、章节标题都用它",
                "一词多义的，按意思各换各的词",
            ),
            id="one-name",
        ),
        pytest.param(
            (
                "| Z16 |",
                "03-narration.md",
                "只上角标、不口播的英文专名，不算另一个叫法",
            ),
            id="english-badge",
        ),
    ],
)
def test_wording_rules_fire_on_a_single_hit(needles):
    """I-149：不用生造词、黑话和方言，一样东西一个叫法，两条都在检查表里，出现一处就改。

    「坏法」「牛马」这类词观众只听一遍就跟丢，单个出现也算问题；检查表的其余条目
    仍是命中特征簇才动手。英文专名只上角标是 03 的规定，不能按 Z16 判成换了叫法。
    """
    assert lines_with(read_ref("05-prose-refinement.md"), *needles), (
        f"05 第八节没有同时含 {needles} 的一行（I-149）"
    )


def test_on_screen_text_follows_the_wording_rules():
    """I-149：画面文字也过 Z15、Z16，叫法和逐字稿一致；06 定稿前那一遍的清单里带着这一项。"""
    assert lines_with(
        read_ref("05-prose-refinement.md"),
        "画面文字也过第八节的 Z15、Z16",
        "叫法和逐字稿一致",
    )
    assert lines_with(
        read_ref("06-storyboard.md"),
        "05-prose-refinement.md) 第七节过一遍",
        "画面文字过 Z15、Z16）",
    )


def test_read_time_constants_cps_source_unverified():
    """I-102：研究文档「已知局限」② 的 13 CPS 记「来源未核实」，三个常数的校准限定保留，且与 DIRECTING-CRAFT 含 13 CPS 的行口径一致。"""
    research = DIRECTING_RESEARCH.read_text(encoding="utf-8")
    limitation_line = ("已知局限", "read-time 公式常数")
    assert lines_with(research, *limitation_line, "13 CPS", "来源未核实"), (
        "研究文档「已知局限」② 的 read-time 公式常数行须对 13 CPS 写「来源未核实」："
        "13 CPS 暂无核实来源，不得与有 [3] 出处的 1.5s 基线、0.8–1.2s/元素"
        "并列写成「来自文献」（I-102）"
    )
    assert lines_with(
        research, *limitation_line, "来自文献", "未经本仓校准", "仅作人工判据参考"
    ), (
        "研究文档「已知局限」② 须保留「来自文献」与「未经本仓校准」「仅作人工判据参考」："
        "1.5s 基线与 0.8–1.2s/元素有文献出处 [3]，三者均未校准，"
        "订正 13 CPS 不得连带改动（I-102）"
    )
    craft = read_ref("DIRECTING-CRAFT.md")
    assert lines_with(craft, "13 CPS", "暂无核实来源", "未校准"), (
        "DIRECTING-CRAFT 含「13 CPS」的行须含「暂无核实来源」与「未校准」："
        "规格与研究文档「已知局限」② 的口径须一致（I-102）"
    )
