"""tempo_audio（后期提速链）的纯函数契约。

背景：`tts` 产物恒为 1.0× raw take，整集提速是独立的 atempo 后处理——速率 SSOT =
timing.json 的 `narrationTempo`，源恒为 tts-store 的 raw take，结果回写 manifest 的
durationSec。此处钉死：速率读数与校验、raw 缺失整体拒绝（不留半成品）、幂等跳过、换速率
从 raw 重算、manifest 回写、--check 的两道容差判定（manifest↔实测 DUR_TOL、实测↔raw/rate
RAW_TOL，后者即编码器首尾填充口径）、坏 mp3 的一行 ERROR。

mp3/ffmpeg 边界缺省注入（apply_tempo/check_tempo 的 stretch_fn / duration_fn 接缝）：
音频文件用占位文本字节（内容编码时长秒数），同 tests/test_tts_store.py 的 `_mk` 先例——
store 只按字节与 .sha 校验、不解析音频。例外两处：坏 mp3 的用例走真 mutagen，变速不变调
的用例走 VIBE_VIDEO_FFMPEG 指向的真 ffmpeg（没设就跳过）。tts.py 恢复分支的提示串用源码
扫描钉住（防未来恢复路径改动时提示被静默删丢）。
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

import pytest

import tts
from tempo_audio import (
    DUR_TOL,
    RAW_TOL,
    TempoError,
    apply_tempo,
    check_tempo,
    main,
    marker_text,
    mp3_duration,
    pick_kbps,
    read_rate,
    stretch,
)

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"

FAKE_DIGEST = "0123456789abcdef" * 2 + "01234567"
RATE = 1.25
#: 真 ffmpeg 的可执行文件；没装可借分集的 `node_modules/.bin/remotion ffmpeg` 包一层脚本
FFMPEG = os.environ.get("VIBE_VIDEO_FFMPEG", "")
#: 真 mp3 字节：MPEG-2 Layer III 静音，64 kbps、22.05 kHz、单声道，100 帧 2.6 秒
GOOD_MP3 = (b"\xff\xf3\x80\xc0" + b"\0" * 204) * 100
BROKEN_MP3 = b"not an mp3 " * 40
#: 坏在开头的 ID3 标签（RVA2 帧短了一截）：mutagen 抛的是 struct.error，不是它自己的异常
BROKEN_TAG = b"ID3\3\0\0\0\0\0\x0dRVA2\0\0\0\3\0\0\0\0\0" + GOOD_MP3
#: 假 ffmpeg：把 -i 后面的源文件原样拷到末位输出
FAKE_FFMPEG = """#!/bin/sh
for out; do :; done
while [ "$1" != -i ]; do shift; done
cp "$2" "$out"
"""


def _mk_episode(tmp_path: Path, timing: dict | None = None) -> Path:
    """集目录骨架：video/src/timing.json + video/public/audio/manifest.json。"""
    project = tmp_path / "ep-clone"
    (project / "video" / "src").mkdir(parents=True)
    timing_full = {
        "fps": 30,
        "sentenceGapSec": 0.32,
        "sceneGapSec": 0.9,
        "leadInSec": 0.6,
        "tailSec": 2.0,
        "sceneCrossFadeSec": 0.4,
        **(timing or {}),
    }
    (project / "video" / "src" / "timing.json").write_text(
        json.dumps(timing_full), encoding="utf-8"
    )
    (project / "video" / "public" / "audio").mkdir(parents=True)
    return project


def _mk_audio(
    project: Path,
    raw_dur: dict[str, float],
    *,
    manifest_durs: dict[str, float] | None = None,
    marks: dict[str, str] | None = None,
) -> None:
    """audio/ 侧：占位 mp3（内容编码时长）+ .sha + .tempo 标记 + manifest。"""
    audio = project / "video" / "public" / "audio"
    items = []
    for sid, dur in raw_dur.items():
        (audio / f"{sid}.mp3").write_text(f"{dur:.6f}", encoding="utf-8")
        (audio / f"{sid}.sha").write_text(FAKE_DIGEST, encoding="utf-8")
        if marks and sid in marks:
            (audio / f"{sid}.tempo").write_text(marks[sid], encoding="utf-8")
        items.append({"id": sid, "scene": "P1", "text": "句。", "durationSec": dur})
    if manifest_durs:
        for it in items:
            it["durationSec"] = manifest_durs[it["id"]]
    (audio / "manifest.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


def _mk_store(tmp_path: Path, slug: str, raw_dur: dict[str, float]) -> Path:
    """tts-store 侧：raw take（内容编码 raw 时长）+ 全量 digest 的 .sha 邻档。"""
    store = tmp_path / "store"
    for sid, dur in raw_dur.items():
        entry = store / slug / f"{sid}.{FAKE_DIGEST[:12]}.mp3"
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text(f"{dur:.6f}", encoding="utf-8")
        entry.with_suffix(".sha").write_text(FAKE_DIGEST, encoding="utf-8")
    return store


def _fake_stretch_calls(calls: list[tuple[str, float]]):
    """注入版 stretch：按 raw/rate 写结果，并记录 (src 名, rate) 调用序列。"""

    def stretch(src: Path, dst: Path, rate: float, _ffmpeg: list[str]) -> None:
        calls.append((src.name, rate))
        dst.write_text(f"{float(src.read_text()) / rate:.6f}", encoding="utf-8")

    return stretch


def _fake_duration(p: Path) -> float:
    return float(Path(p).read_text())


# ---------------- read_rate：速率 SSOT 读写 ----------------


def test_read_rate_defaults_to_one(tmp_path):
    project = _mk_episode(tmp_path)
    assert read_rate(project) == 1.0


def test_read_rate_accepts_number(tmp_path):
    project = _mk_episode(tmp_path, timing={"narrationTempo": 1.25})
    assert read_rate(project) == 1.25


@pytest.mark.parametrize("bad", [True, "1.2", 0.0, 2.5, -1.0])
def test_read_rate_rejects_non_number_or_out_of_range(tmp_path, bad):
    project = _mk_episode(tmp_path, timing={"narrationTempo": bad})
    with pytest.raises(TempoError, match="narrationTempo"):
        read_rate(project)


# ---------------- apply_tempo：加速、回写、幂等、raw 缺失拒绝 ----------------


def test_apply_stretches_and_rewrites_manifest(tmp_path):
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0, "p4-02": 8.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    calls: list[tuple[str, float]] = []
    stats = apply_tempo(
        project,
        RATE,
        store,
        [],
        stretch_fn=_fake_stretch_calls(calls),
        duration_fn=_fake_duration,
    )
    assert stats["sentences"] == 2 and stats["stretched"] == 2 and stats["skipped"] == 0
    assert stats["raw_sec"] == pytest.approx(18.0, abs=1e-6)
    assert stats["new_sec"] == pytest.approx(18.0 / RATE, abs=1e-6)
    audio = project / "video" / "public" / "audio"
    items = json.loads((audio / "manifest.json").read_text(encoding="utf-8"))
    assert [i["durationSec"] for i in items] == [
        pytest.approx(d / RATE, abs=1e-3) for d in (10.0, 8.0)
    ]
    for it in items:  # 标记＝速率:digest12，幂等判定的锚
        mark = (audio / f"{it['id']}.tempo").read_text(encoding="utf-8")
        assert mark == marker_text(RATE, FAKE_DIGEST)
    assert {name for name, _ in calls} == {
        f"p4-01.{FAKE_DIGEST[:12]}.mp3",
        f"p4-02.{FAKE_DIGEST[:12]}.mp3",
    }  # 变速源恒为 store 的 raw take 条目，不是 public/audio 当前内容


def test_apply_is_idempotent_second_run_skips(tmp_path):
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    calls: list[tuple[str, float]] = []
    kw = dict(stretch_fn=_fake_stretch_calls(calls), duration_fn=_fake_duration)
    apply_tempo(project, RATE, store, [], **kw)
    assert len(calls) == 1
    stats = apply_tempo(project, RATE, store, [], **kw)
    assert stats["skipped"] == 1 and stats["stretched"] == 0
    assert len(calls) == 1  # 幂等：标记匹配即不再变速


def test_apply_rejects_when_one_raw_missing_leaves_no_half_state(tmp_path):
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0, "p4-02": 8.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    (store / project.name / f"p4-02.{FAKE_DIGEST[:12]}.mp3").unlink()
    calls: list[tuple[str, float]] = []
    with pytest.raises(TempoError, match="缺 raw take"):
        apply_tempo(
            project,
            RATE,
            store,
            [],
            stretch_fn=_fake_stretch_calls(calls),
            duration_fn=_fake_duration,
        )
    assert calls == []  # 全量预检：任何一句缺失即整体拒绝、不产生半成品


def test_rate_change_recomputes_from_raw(tmp_path):
    """换速率要重算，且从 raw 算：接着已加速的那份算，2.0 会变成 1.25×2.0。"""
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    audio = project / "video" / "public" / "audio"
    calls: list[tuple[str, float]] = []
    kw = dict(stretch_fn=_fake_stretch_calls(calls), duration_fn=_fake_duration)
    rates = (RATE, 1.2, 2.0, 1.0)  # 1.25 与 1.2 只差在第二位小数，标记不能混
    for rate in rates:
        stats = apply_tempo(project, rate, store, [], **kw)
        assert stats["stretched"] == 1, f"速率改成 {rate} 没重算"
        assert _fake_duration(audio / "p4-01.mp3") == pytest.approx(10.0 / rate)
        assert check_tempo(project, rate, store, duration_fn=_fake_duration) == []
    assert calls == [(f"p4-01.{FAKE_DIGEST[:12]}.mp3", rate) for rate in rates]


def test_apply_keeps_other_manifest_fields_and_layout(tmp_path):
    """只改 durationSec：别的字段和顺序原样留着，中文不转义，排版固定 indent=1（同 tts.py）。"""
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0, "p4-02": 8.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    manifest = project / "video" / "public" / "audio" / "manifest.json"
    items = json.loads(manifest.read_text(encoding="utf-8"))
    items[0] |= {"cue": {"emo": "calm", "alpha": 0.3}, "blockSplit": "fallback"}
    manifest.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    apply_tempo(
        project,
        RATE,
        store,
        [],
        stretch_fn=_fake_stretch_calls([]),
        duration_fn=_fake_duration,
    )
    want = [it | {"durationSec": raw[it["id"]] / RATE} for it in items]
    assert manifest.read_text(encoding="utf-8") == (
        json.dumps(want, ensure_ascii=False, indent=1) + "\n"
    )


@pytest.mark.parametrize("error", [TempoError("ffmpeg 失败"), KeyboardInterrupt()])
def test_failed_stretch_leaves_no_temp_file(tmp_path, error):
    """第二句写到一半失败或被 Ctrl-C：不留临时文件，它原来的 mp3 还在，也没打上「已加速」标记。"""
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0, "p4-02": 8.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    audio = project / "video" / "public" / "audio"
    before = {p.name for p in audio.iterdir()}

    def fails_halfway(src: Path, dst: Path, rate: float, _ffmpeg: list[str]) -> None:
        dst.write_text(f"{float(src.read_text()) / rate:.6f}", encoding="utf-8")
        if src.name.startswith("p4-02"):
            raise error

    with pytest.raises(type(error)):
        apply_tempo(
            project,
            RATE,
            store,
            [],
            stretch_fn=fails_halfway,
            duration_fn=_fake_duration,
        )
    assert {p.name for p in audio.iterdir()} == before | {"p4-01.tempo"}
    assert _fake_duration(audio / "p4-02.mp3") == 8.0


def test_rate_one_copies_raw_verbatim(tmp_path):
    """rate=1.0 直拷 raw（真实 stretch 的无 ffmpeg 分支）。"""
    src = tmp_path / "raw.mp3"
    src.write_bytes(b"\x00\x01\x02raw-bytes")
    dst = tmp_path / "out.mp3"
    stretch(src, dst, 1.0, [])  # ffmpeg 参数不会被触碰
    assert dst.read_bytes() == src.read_bytes()


@pytest.mark.skipif(
    not Path(FFMPEG).is_file(), reason="VIBE_VIDEO_FFMPEG 没设，或指的不是文件"
)
def test_real_ffmpeg_speeds_up_without_pitch_shift(tmp_path):
    """440 Hz 加速 1.25 倍：时长按速率缩短，听到的还是 440 Hz（重采样式的加速会到 550 Hz）。"""
    import numpy as np
    import soundfile as sf

    sr = 22050
    tone = 0.4 * np.sin(2 * np.pi * 440 * np.arange(4 * sr) / sr)
    src, dst = tmp_path / "raw.mp3", tmp_path / "out.mp3"
    sf.write(src, tone, sr, format="MP3")
    stretch(src, dst, RATE, [FFMPEG])
    assert mp3_duration(dst) == pytest.approx(mp3_duration(src) / RATE, abs=RAW_TOL)
    heard, sr = sf.read(dst)
    peak = np.abs(np.fft.rfft(heard)).argmax() * sr / len(heard)
    assert peak == pytest.approx(440, abs=5)


# ---------------- check_tempo：--check 两道容差 ----------------


def test_check_passes_when_all_consistent(tmp_path):
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0, "p4-02": 8.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    apply_tempo(
        project,
        RATE,
        store,
        [],
        stretch_fn=_fake_stretch_calls([]),
        duration_fn=_fake_duration,
    )
    assert check_tempo(project, RATE, store, duration_fn=_fake_duration) == []


def test_check_tolerates_encoder_padding_within_raw_tol(tmp_path):
    raw = {"p4-01": 10.0}
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)

    def stretch(src: Path, dst: Path, rate: float, _ffmpeg: list[str]) -> None:
        dst.write_text(
            f"{float(src.read_text()) / rate + RAW_TOL * 0.5:.6f}", encoding="utf-8"
        )

    apply_tempo(
        project, RATE, store, [], stretch_fn=stretch, duration_fn=_fake_duration
    )
    assert check_tempo(project, RATE, store, duration_fn=_fake_duration) == []


def test_check_flags_padding_beyond_raw_tol(tmp_path):
    raw = {"p4-01": 10.0}
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)

    def stretch(src: Path, dst: Path, rate: float, _ffmpeg: list[str]) -> None:
        dst.write_text(
            f"{float(src.read_text()) / rate + RAW_TOL * 2:.6f}", encoding="utf-8"
        )

    apply_tempo(
        project, RATE, store, [], stretch_fn=stretch, duration_fn=_fake_duration
    )
    problems = check_tempo(project, RATE, store, duration_fn=_fake_duration)
    assert len(problems) == 1 and "偏离" in problems[0]


def test_check_flags_manifest_duration_drift(tmp_path):
    """manifest 与实测不一致（如手工改过或被其他工具覆写）：DUR_TOL 必须点名。"""
    raw = {"p4-01": 10.0}
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    _mk_audio(
        project,
        raw,
        manifest_durs={"p4-01": 99.0},
        marks={"p4-01": marker_text(RATE, FAKE_DIGEST)},  # 标记匹配，只查时长口径
    )
    # mp3 是加速后的 take（10/1.25=8.0），单独覆写：只让 manifest 一项失配
    (project / "video" / "public" / "audio" / "p4-01.mp3").write_text(
        f"{10.0 / RATE:.6f}", encoding="utf-8"
    )
    store = _mk_store(tmp_path, project.name, raw)
    problems = check_tempo(project, RATE, store, duration_fn=_fake_duration)
    assert len(problems) == 1 and "manifest" in problems[0]
    assert DUR_TOL < RAW_TOL  # 两道容差量级关系钉住（manifest 精度更紧）


def test_check_flags_missing_marker(tmp_path):
    """标记没了：音频和 manifest 都对也要报，没有标记就说不清它是按哪个速率、哪份 raw 算的。"""
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0, "p4-02": 8.0}
    _mk_audio(project, raw)
    store = _mk_store(tmp_path, project.name, raw)
    apply_tempo(
        project,
        RATE,
        store,
        [],
        stretch_fn=_fake_stretch_calls([]),
        duration_fn=_fake_duration,
    )
    (project / "video" / "public" / "audio" / "p4-02.tempo").unlink()
    problems = check_tempo(project, RATE, store, duration_fn=_fake_duration)
    assert len(problems) == 1
    assert problems[0].startswith("p4-02: ") and "重跑本脚本" in problems[0]


def test_check_flags_stale_marker_as_rerun(tmp_path):
    """速率已变：--check 必须点名重跑，而不是拿旧标记蒙混。"""
    raw = {"p4-01": 10.0}
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    _mk_audio(project, raw, marks={"p4-01": marker_text(1.1, FAKE_DIGEST)})
    store = _mk_store(tmp_path, project.name, raw)
    problems = check_tempo(project, RATE, store, duration_fn=_fake_duration)
    assert len(problems) == 1 and "重跑本脚本" in problems[0]


# ---------------- 坏 mp3：一行 ERROR 点名文件，动手前就停 ----------------


@pytest.mark.parametrize("mode", ["check", "apply"])
@pytest.mark.parametrize(
    ("where", "content"),
    [("audio", BROKEN_MP3), ("store", BROKEN_MP3), ("store", b"")],
    ids=["audio", "store", "store-empty"],
)
def test_unreadable_mp3_is_one_error_line_and_touches_nothing(
    tmp_path, monkeypatch, capsys, where, content, mode
):
    """坏一句：一行 ERROR 说出哪个文件、怎么办，退出码 1（I-151：原先抛 20 多行 traceback，
    不带文件名）。p4-01 还没加速、排在坏句前面：提速要是边做边查，它会先被改掉。
    """
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 2.6, "p4-02": 2.6}
    _mk_audio(project, raw, marks={"p4-02": marker_text(RATE, FAKE_DIGEST)})
    store = _mk_store(tmp_path, project.name, raw)
    audio = project / "video" / "public" / "audio"
    for mp3 in [*audio.glob("*.mp3"), *store.rglob("*.mp3")]:
        mp3.write_bytes(GOOD_MP3)
    entry = store / project.name / f"p4-02.{FAKE_DIGEST[:12]}.mp3"
    broken, fix = {
        "audio": (audio / "p4-02.mp3", "会从 raw take 重算"),
        "store": (entry, "全部 .tempo 和同名的 mp3，重跑 tts，再重跑本脚本"),
    }[where]
    broken.write_bytes(content)
    ffmpeg = tmp_path / "ffmpeg"
    ffmpeg.write_text(FAKE_FFMPEG, encoding="utf-8")
    ffmpeg.chmod(0o755)
    monkeypatch.setenv("VIBE_VIDEO_TTS_STORE", str(store))
    argv = ["--project", str(project)]
    before = {p.name: p.read_bytes() for p in audio.iterdir()}

    extra = ["--check"] if mode == "check" else ["--ffmpeg", str(ffmpeg)]
    assert main(argv + extra) == 1
    err = capsys.readouterr().err.splitlines()
    assert len(err) == 1 and err[0].startswith("ERROR "), err
    assert str(broken) in err[0] and fix in err[0], err
    assert {p.name: p.read_bytes() for p in audio.iterdir()} == before

    if where == "audio":  # 照提示删掉它再跑一次，真能重算回来
        broken.unlink()
        assert main([*argv, "--ffmpeg", str(ffmpeg)]) == 0
        assert broken.read_bytes() == GOOD_MP3


def test_pick_kbps_names_the_broken_source(tmp_path):
    src = tmp_path / "p4-01.mp3"
    for broken in (BROKEN_MP3, BROKEN_TAG):
        src.write_bytes(broken)
        with pytest.raises(TempoError, match="多半坏了：.*p4-01.mp3"):
            pick_kbps(src)
    src.write_bytes(GOOD_MP3)
    assert pick_kbps(src) == 64


def test_system_error_does_not_advise_deleting(tmp_path):
    """打不开不等于坏了：没有读权限时，不能叫人删掉一份好的。拿目录冒充文件，root 下也打不开。"""
    src = tmp_path / "p4-01.mp3"
    src.mkdir()
    with pytest.raises(TempoError, match="打不开：.*p4-01.mp3") as e:
        pick_kbps(src)
    assert "删" not in str(e.value)


def test_following_the_broken_raw_advice_recovers(tmp_path, monkeypatch):
    """raw 坏了，照报错做一遍真能修好。一句读不出、另一句是空文件时最险：集里已加速的 mp3 没删掉，
    `tts` 会把它当 raw 回填，再加速就成了两次，--check 也看不出来。
    """
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    audio, store = project / "video" / "public" / "audio", tmp_path / "store"
    monkeypatch.setattr(tts, "http_synthesize", lambda *_a, **_k: (GOOD_MP3, "mp3"))

    def run_tts() -> None:
        async def synth() -> list[dict]:
            return [
                await tts.synth_indextts(
                    asyncio.Semaphore(1),
                    {"id": sid, "scene": "P4", "text": "句。"},
                    False,
                    "ref",
                    "0" * 40,
                    "neutral",
                    None,
                    1.0,
                    1.0,
                    "ZH",
                    "indextts",
                    "http://localhost",
                    audio,
                    store=store,
                    slug=project.name,
                )
                for sid in ("p4-01", "p4-02", "p4-03")
            ]

        items = asyncio.run(synth())
        (audio / "manifest.json").write_text(json.dumps(items), encoding="utf-8")

    def frames(root: Path) -> list[int]:
        return [p.stat().st_size // 208 for p in sorted(root.rglob("*.mp3"))]

    def stretch(src: Path, dst: Path, rate: float, _ffmpeg: list[str]) -> None:
        data = src.read_bytes()
        dst.write_bytes(data[: round(len(data) / 208 / rate) * 208])

    run_tts()
    apply_tempo(project, RATE, store, [], stretch_fn=stretch)
    assert (frames(store), frames(audio)) == ([100] * 3, [80] * 3)

    broken, empty, _ = sorted(store.rglob("*.mp3"))
    broken.write_bytes(BROKEN_MP3)
    empty.write_bytes(b"")
    with pytest.raises(TempoError) as e:
        apply_tempo(project, RATE, store, [], stretch_fn=stretch)
    assert f"{broken}（" in str(e.value) and "删掉它，再删 public/audio 里" in str(
        e.value
    )
    broken.unlink()
    for mark in audio.glob("*.tempo"):
        mark.with_suffix(".mp3").unlink()
        mark.unlink()
    run_tts()
    apply_tempo(project, RATE, store, [], stretch_fn=stretch)
    assert (frames(store), frames(audio)) == ([100] * 3, [80] * 3)
    assert check_tempo(project, RATE, store) == []


# ---------------- 输入卫生：路径越界与非法 id ----------------


def test_manifest_rejects_illegal_sentence_id(tmp_path):
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    audio = project / "video" / "public" / "audio"
    (audio / "manifest.json").write_text(
        json.dumps([{"id": "../evil", "durationSec": 1.0}]), encoding="utf-8"
    )
    store = _mk_store(tmp_path, project.name, {})
    with pytest.raises(TempoError, match="非法句 id"):
        check_tempo(project, RATE, store, duration_fn=_fake_duration)


@pytest.mark.parametrize("mode", ["check", "apply"])
@pytest.mark.parametrize("suffix", ["mp3", "sha", "tempo"])
def test_symlink_out_of_audio_dir_is_refused(tmp_path, suffix, mode):
    """句 id 合法、文件却是指到集外的软链：拒绝，不顺着链接去读写集外的文件。"""
    project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
    raw = {"p4-01": 10.0}
    _mk_audio(project, raw, marks={"p4-01": marker_text(RATE, FAKE_DIGEST)})
    store = _mk_store(tmp_path, project.name, raw)
    link = project / "video" / "public" / "audio" / f"p4-01.{suffix}"
    outside = link.rename(tmp_path / link.name)
    link.symlink_to(outside)
    before = outside.read_bytes()
    with pytest.raises(TempoError, match=f"路径越界：p4-01.{suffix}"):
        if mode == "check":
            check_tempo(project, RATE, store, duration_fn=_fake_duration)
        else:
            apply_tempo(
                project,
                RATE,
                store,
                [],
                stretch_fn=_fake_stretch_calls([]),
                duration_fn=_fake_duration,
            )
    assert outside.read_bytes() == before


# ---------------- tts.py 恢复分支提示（源码扫描防静默删丢） ----------------


def test_tts_restore_branches_carry_tempo_hint():
    """两处 store_restore 调用点（逐句 / 块）附近必须带重跑 tempo 提示。

    tts 恢复带回 1.0× raw 是节奏回退的主通道：提示若被静默删除，用户在运行现场
    失去唯一信号面（守门由 tempo_audio --check 承担，此处只钉提示在场）。
    """
    src = (SCRIPTS / "tts.py").read_text(encoding="utf-8")
    lines = src.splitlines()
    call_idx = [
        i
        for i, ln in enumerate(lines)
        if "store_restore(" in ln and "def " not in ln and "import" not in ln
    ]
    assert len(call_idx) == 2, f"store_restore 调用点应为逐句+块两处，实际 {call_idx}"
    hint_idx = [i for i, ln in enumerate(lines) if "重跑 tempo_audio.py" in ln]
    assert len(hint_idx) >= 2, "提示串应覆盖逐句与块两处恢复分支"
    for ci in call_idx:
        # 块路径提示打在恢复聚合块（循环后），窗口放宽到 12 行；逐句路径 ≤4 行
        assert any(abs(ci - hi) <= 12 for hi in hint_idx), (
            f"store_restore 调用（第 {ci + 1} 行）附近缺 tempo 提示"
        )
