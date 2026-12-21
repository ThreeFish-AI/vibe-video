"""CHANGELOG [0.0.3] › Added 节内条目次序的回归锚（I-141；两条随 0.0.3 发版，I-146 切版时从 [Unreleased] 移入）。

Added 节按登记先后逆序排（最新在上）。I-069（PR #51）与 I-066（PR #49）是
相邻合并的两条（#49 → #51），但 I-069 条目曾挂在 I-066 之下——次序倒挂使
台账复述与合并历史失同步，靠人眼对照 PR 号才能抓出。本文件只钉这一对被
修复的次序：按条目标题括注里的 PR 号定位，断言 #51 条目在 #49 条目之前。
整节的排序约定不在本条执法面（同段 preening 条目与 I-066 的存量失序另行
登记），PR 号括注断裂或条目移出该节时先以存在性断言响亮失败（防静默假绿）。
"""

from __future__ import annotations

import re

from paths import skill_root  # noqa: E402

CHANGELOG_MD = skill_root() / "CHANGELOG.md"

#: 条目标题括注里的 PR 号两种形态：`PR [#51](url)` 与 `PR #56`
PR_RE = re.compile(r"PR \[#?(\d+)\]")


#: 两条条目所在的版本节（标题前缀，日期不入锚）。
SECTION = "## [0.0.3]"


def _added_entries() -> list[str]:
    """→ SECTION › Added 节内逐条条目行（`- **` 开头；止于下一个 ### 或 ## 标题）。"""
    lines = CHANGELOG_MD.read_text(encoding="utf-8").splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith(SECTION))
    added = lines.index("### Added", start)
    end = next(
        i for i in range(added + 1, len(lines)) if lines[i].startswith(("### ", "## "))
    )
    return [ln for ln in lines[added + 1 : end] if ln.startswith("- **")]


def test_i069_entry_precedes_i066_in_added():
    """I-141：[0.0.3] › Added 节内 I-069（PR #51）须排在 I-066（PR #49）之前。

    两条 PR 相邻合并（#49 → #51），最新在上 ⇒ #51 条目应在 #49 条目之上；
    失序即本条修复回退（I-069 曾整体挂在 I-066 之下）。
    """
    entries = _added_entries()
    pos: dict[str, int] = {}
    for i, ln in enumerate(entries):
        m = PR_RE.search(ln)
        if m:
            pos.setdefault(m.group(1), i)
    assert {"51", "49"} <= pos.keys(), (
        f"{SECTION} › Added 节内未同时找到 PR #51（I-069）与 PR #49（I-066）"
        f"条目——条目被移出该节或 PR 号括注被改写，回归锚失锚：{sorted(pos)}"
    )
    assert pos["51"] < pos["49"], (
        "Added 节条目次序回退：I-069（PR #51）出现在 I-066（PR #49）之后——"
        "I-141 修复回退（两条相邻合并，最新在上，I-069 应排在该段 I-066 之上）"
    )
