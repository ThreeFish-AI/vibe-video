"""edge 路径的缓存提交协议：终名 mp3 要么完整、要么不存在，绝不留半截（I-120）。

`synth_edge` 的命中判据只看 mp3 非空与 `.sha` 等于摘要。历史实现把 edge-tts 的流式输出
直写终名，同参数 `--force` 重写中途失败或被取消时旧 `.sha` 仍在场，半截 mp3 会在下次
续跑时被判成命中、不再合成（半截时长进 manifest，只能靠听发现）。现在合成本体委托
vibe-tts 的 `synth_text`（先写 `.part`、成功才 replace 成终名、失败 unlink）。

假 `edge_tts` 模块按 save() 拿到的路径写字节（复刻上游的落盘形态），音频用 soundfile
现生成 4 秒正弦波 MP3，全程无网络；重试退避的 `asyncio.sleep` 换成空操作，用例秒级。
"""

from __future__ import annotations

import asyncio
import functools
import io
import sys
import types
from pathlib import Path

import pytest

import tts  # noqa: E402 - tests/conftest.py 已把 scripts/ 注入 sys.path

VOICE, RATE = "zh-CN-YunxiNeural", "+4%"
#: 文本带破折号：钉住送合成前的变换（tts_text 把「——」换成「，」）仍由 synth_text 承担。
ITEM = {"id": "p0-01", "scene": "P0", "text": "第一句——第二句"}
ITEMS = [
    {"id": f"p0-0{n}", "scene": "P0", "text": t} for n, t in enumerate("一二三", 1)
]


@functools.cache
def _mp3_bytes() -> bytes:
    import numpy as np
    import soundfile as sf

    sr = 24000
    t = np.arange(4 * sr) / sr
    buf = io.BytesIO()
    sf.write(buf, np.sin(2 * np.pi * 220 * t).astype(np.float32), sr, format="MP3")
    return buf.getvalue()


@pytest.fixture
def edge(monkeypatch):
    """假 edge_tts：mode 控制落盘形态，attempts 记录每个 Communicate 的入参。

    ok    ：整段写完
    break ：写前一半后抛错（流式中断，每次重试都如此）
    stall ：写前一半后挂起，等外部 cancel
    storm ：首句等兄弟句都写到一半再断；兄弟句写到一半后挂起
    """
    state = types.SimpleNamespace(mode="ok", attempts=[], half_written=asyncio.Event())

    class Communicate:
        def __init__(self, text, voice, rate="+0%"):
            self.text = text
            state.attempts.append((text, voice, rate))

        async def save(self, path):
            data = _mp3_bytes()
            if state.mode == "break":
                _write(path, data, half=True)
                raise RuntimeError("stream broke midway")
            if state.mode == "stall":
                _write(path, data, half=True)
                state.half_written.set()
                await asyncio.Event().wait()
            if state.mode == "storm":
                if self.text == "一":
                    await state.half_written.wait()
                    _write(path, data, half=True)
                    raise RuntimeError("stream broke midway")
                _write(path, data, half=True)
                state.half_written.set()
                await asyncio.Event().wait()
            _write(path, data)

    mod = types.ModuleType("edge_tts")
    mod.Communicate = Communicate
    monkeypatch.setitem(sys.modules, "edge_tts", mod)

    async def _no_sleep(_seconds):
        return None

    monkeypatch.setattr(asyncio, "sleep", _no_sleep)
    return state


def _write(path, data: bytes, half: bool = False) -> None:
    Path(path).write_bytes(data[: len(data) // 2] if half else data)


def _digest(text: str) -> str:
    return tts.digest_edge(VOICE, RATE, text)


def _synth(out_dir: Path, item: dict, force: bool, sem=None) -> dict:
    return tts.synth_edge(
        sem or asyncio.Semaphore(6), item, force, VOICE, RATE, out_dir, "ZH"
    )


async def _synth_all(out_dir: Path, items: list[dict], force: bool) -> list[dict]:
    """main 的接线形态：整集句子共用一把 Semaphore，gather 并发合成。"""
    sem = asyncio.Semaphore(6)
    return await asyncio.gather(*(_synth(out_dir, i, force, sem) for i in items))


def _prime(out_dir: Path, edge, items: list[dict]) -> dict[str, bytes]:
    """首次合成成功：每句落完整 mp3 与 .sha；返回完整字节作对照。"""
    rows = asyncio.run(_synth_all(out_dir, items, False))
    assert all(row["durationSec"] == 4.0 for row in rows)
    full = {i["id"]: (out_dir / f"{i['id']}.mp3").read_bytes() for i in items}
    assert all(len(data) > 1000 for data in full.values())
    for i in items:
        assert (out_dir / f"{i['id']}.sha").read_text() == _digest(i["text"])
    edge.attempts.clear()
    return full


def test_force_rewrite_interrupted_keeps_old_take(tmp_path, edge):
    """同参数 force 重写、流式中断重试耗尽：终名 mp3 仍是旧完整 take，中转文件已清。"""
    out_dir = tmp_path / "audio"
    out_dir.mkdir()
    full = _prime(out_dir, edge, [ITEM])
    edge.mode = "break"

    with pytest.raises(RuntimeError, match="p0-01 合成失败"):
        asyncio.run(_synth(out_dir, ITEM, True))

    assert edge.attempts == [("第一句，第二句", VOICE, RATE)] * 4, (
        "4 次尝试，文本变换不变"
    )
    assert (out_dir / "p0-01.mp3").read_bytes() == full["p0-01"], "重写中断留了半截 mp3"
    assert (out_dir / "p0-01.sha").read_text() == _digest(ITEM["text"])
    assert not (out_dir / ".p0-01.mp3.part").exists(), "失败路径须清掉中转文件"


@pytest.mark.parametrize("stale_take", ["old-take", "mp3-deleted"])
def test_rerun_after_interrupted_rewrite_serves_complete_audio(
    tmp_path, edge, stale_take
):
    """中断后不带 force 重跑，拿到的必须是完整音频。

    old-take    ：旧完整 take 仍在场，重跑命中它（不要求重新合成）。
    mp3-deleted ：mp3 被删、.sha 留着（台账登记的第二种触发形态），中断后终名
                  不该有半截文件，重跑必须重新合成。
    """
    out_dir = tmp_path / "audio"
    out_dir.mkdir()
    full = _prime(out_dir, edge, [ITEM])
    if stale_take == "mp3-deleted":
        (out_dir / "p0-01.mp3").unlink()
    edge.mode = "break"
    # old-take 须 force 才会重写；mp3-deleted 缺 mp3 自然不命中
    with pytest.raises(RuntimeError):
        asyncio.run(_synth(out_dir, ITEM, stale_take == "old-take"))
    edge.mode = "ok"
    edge.attempts.clear()

    row = asyncio.run(_synth(out_dir, ITEM, False))

    assert (out_dir / "p0-01.mp3").read_bytes() == full["p0-01"]
    assert row["durationSec"] == 4.0
    if stale_take == "mp3-deleted":
        assert edge.attempts == [("第一句，第二句", VOICE, RATE)], (
            "半截被当成命中，没有重新合成"
        )


def test_cancelled_rewrite_same_shape_as_failed_rewrite(tmp_path, edge):
    """重写任务写到一半被取消：终名 mp3 仍完整；续跑拿到的仍是完整音频。"""
    out_dir = tmp_path / "audio"
    out_dir.mkdir()
    full = _prime(out_dir, edge, [ITEM])
    edge.mode = "stall"

    async def rewrite_then_cancel():
        task = asyncio.create_task(_synth(out_dir, ITEM, True))
        await edge.half_written.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(rewrite_then_cancel())
    assert (out_dir / "p0-01.mp3").read_bytes() == full["p0-01"], "取消留了半截 mp3"
    assert [p.name for p in out_dir.glob("*.mp3")] == ["p0-01.mp3"], (
        "残留不得落进 mp3 枚举"
    )

    edge.mode = "ok"
    row = asyncio.run(_synth(out_dir, ITEM, False))
    assert (out_dir / "p0-01.mp3").read_bytes() == full["p0-01"]
    assert row["durationSec"] == 4.0


def test_one_failure_does_not_take_in_flight_siblings_down(tmp_path, edge):
    """main 的 gather 形态：同参数 --force 下一句重试耗尽抛错，在写的兄弟句被连带取消，
    取消点落在流式中途时，兄弟句的终名 mp3 同样不得留半截。"""
    out_dir = tmp_path / "audio"
    out_dir.mkdir()
    full = _prime(out_dir, edge, ITEMS)
    edge.mode = "storm"

    async def rewrite_all():
        with pytest.raises(RuntimeError, match="p0-01 合成失败"):
            await _synth_all(out_dir, ITEMS, True)

    asyncio.run(rewrite_all())
    for item in ITEMS:
        sid = item["id"]
        assert (out_dir / f"{sid}.mp3").read_bytes() == full[sid], f"{sid} 留了半截 mp3"
        assert (out_dir / f"{sid}.sha").read_text() == _digest(item["text"])
