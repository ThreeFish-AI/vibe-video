"""入库的 archify finalize 回执要能复现入库产物（I-146 第三轮评审 N2）。

B 档图在 docs/diagrams/<slug>/ 入库 finalize 回执时：回执钉住的 sha256 与入库的 candidate、HTML 一致；
回执里不留本机绝对路径；HTML 去掉了更新提示条时，回执记录的 deliver 命令必须带 --no-update-notice，
否则照回执重出会把提示条加回去（archify 3.3.5 的 finalize 记录子命令时不带这个开关，入库前手补）。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from paths import skill_root  # noqa: E402 - conftest 已注入 scripts/

RECEIPTS = sorted((skill_root() / "docs" / "diagrams").glob("*/*.finalize.json"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_committed_receipts_are_found():
    assert RECEIPTS, "docs/diagrams 下应至少有 pipeline-layers 的 finalize 回执"


@pytest.mark.parametrize("path", RECEIPTS, ids=lambda p: p.parent.name)
def test_receipt_pins_the_committed_artifacts(path):
    receipt = _load(path)
    assert receipt["status"] == "pass", path
    for key in ("artifact", "specification"):
        pinned = receipt[key]
        assert _sha256(skill_root() / pinned["path"]) == pinned["sha256"], key
    text = path.read_text(encoding="utf-8")
    assert "/Users/" not in text and "/home/" not in text, "回执残留本机绝对路径"


@pytest.mark.parametrize("path", RECEIPTS, ids=lambda p: p.parent.name)
def test_recorded_deliver_command_carries_no_update_notice_flag(path):
    """只查开关在不在，不真跑 archify（要装 archify 与浏览器，超出单测预算）；照回执真重出、
    与入库 HTML 逐字节对拍是人工步骤，做法见 docs/.agents/knowledge-map.md 的 docs/diagrams 行。"""
    receipt = _load(path)
    html = (skill_root() / receipt["artifact"]["path"]).read_text(encoding="utf-8")
    commands = [
        stage["command"]
        for stage in receipt["stages"].values()
        if "deliver" in stage.get("command", [])
    ]
    assert commands, "回执没记录 deliver 命令"
    if "archify-update-notice" not in html:
        for command in commands:
            assert "--no-update-notice" in command, command
