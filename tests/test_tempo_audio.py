"""tempo_audio（后期提速链）的纯函数契约。

背景：`tts` 产物恒为 1.0× raw take，整集提速是独立的 atempo 后处理——速率 SSOT =
timing.json 的 `narrationTempo`，源恒为 tts-store 的 raw take，结果回写 manifest 的
durationSec。此处钉死：速率读数与校验、raw 缺失整体拒绝（不留半成品）、幂等跳过、换速率
从 raw 重算、manifest 回写、--check 的两道容差判定（manifest↔实测 DUR_TOL、实测↔raw/rate
RAW_TOL，后者即编码器首尾填充口径）、坏的缺的一次列全，且照报错做一遍真能修好。

mp3/ffmpeg 边界缺省注入（apply_tempo/check_tempo 的 stretch_fn / duration_fn 接缝）：
音频文件用占位文本字节（内容编码时长秒数），同 tests/test_tts_store.py 的 `_mk` 先例——
store 只按字节与 .sha 校验、不解析音频。例外两处：坏 mp3 的用例走真 mutagen（照做的那几条
连 `tts.main()` 也是真的，只把 HTTP 换成桩），变速不变调的用例走 VIBE_VIDEO_FFMPEG 指向的真
ffmpeg（没设就跳过）。tts.py 恢复分支的提示串用源码扫描钉住（防未来恢复路径改动时提示被静默删丢）。
"""

from __future__ import annotations

import asyncio
import base64
import json
import os
import re
import shutil
from pathlib import Path

import pytest

import tts
from helpers import approve_as_is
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
#: 假 ffmpeg：取 -i 后面源文件的前 4/5 写到末位输出，等于加速 1.25×
FAKE_FFMPEG = """#!/bin/sh
for out; do :; done
while [ "$1" != -i ]; do shift; done
head -c $(($(wc -c < "$2") / 260 * 208)) "$2" > "$out"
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
    with pytest.raises(TempoError, match=f"缺了：{store}/.*p4-02"):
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


# ---------------- 坏的、缺的：一次列全，动手前就停，照报错做一遍真能修好 ----------------


class Episode:
    """一集的来回：真 `tts.main()`（只把 HTTP 换成桩）配音、本脚本提速，弄坏后照报错里写的修。

    帧数就是录音的身份：头一遍配的 100 帧，重录的 120 帧，加速一次剩 80 和 96；要是已加速的
    被当成 raw 存进库、又加速一遍，会变成 64。
    """

    def __init__(self, tmp_path, monkeypatch, capsys, style="neutral", sped=True):
        self.project = _mk_episode(tmp_path, timing={"narrationTempo": RATE})
        self.audio = self.project / "video" / "public" / "audio"
        self.store = tmp_path / "store"
        self.shelf = self.store / self.project.name
        self.monkeypatch, self.capsys = monkeypatch, capsys
        self.length, self.asked = 100, 0
        self.ffmpeg = tmp_path / "ffmpeg"
        self.ffmpeg.write_text(FAKE_FFMPEG, encoding="utf-8")
        self.ffmpeg.chmod(0o755)
        ref = tmp_path / "me.wav"
        ref.write_bytes(b"RIFF")
        self.argv = ["tts.py", "--project", str(self.project), "--engine", "indextts"]
        self.argv += ["--ref", str(ref), "--style", style]
        # 第 4 幕三句，story 档正好一个故事块；第 5 幕一句，自成一块
        ids = ("p4-01", "p4-02", "p4-03", "p5-01")
        items = [{"id": i, "scene": i[:2].upper(), "text": f"{i}。"} for i in ids]
        (self.project / "script").mkdir()
        (self.project / "script" / "narration.json").write_text(json.dumps(items))
        approve_as_is(self.project)  # tts 要文案点过头才配音（I-147）
        monkeypatch.setenv("VIBE_VIDEO_TTS_STORE", str(self.store))
        health = {"ok": True, "supports_seed": True, "supports_blocks": True}
        monkeypatch.setattr(tts, "http_json", lambda *_a, **_k: health)
        monkeypatch.setattr(
            tts, "http_synthesize", lambda *_a, **_k: (self._new(), "mp3")
        )
        monkeypatch.setattr(tts, "http_synthesize_block", self._new_block)
        self.tts()
        if sped:
            assert self.tempo() == self.tempo("--check") == ""
        self.length, self.asked = 120, 0

    def _new(self) -> bytes:
        self.asked += 1
        return GOOD_MP3[:208] * self.length

    def _new_block(
        self, _server, _text, _ref, _vec, _alpha, _df, _lang, _beams, weights, *_a
    ):
        audio = [base64.b64encode(self._new()).decode() for _ in weights]
        return {"split": "ok", "clips": [{"format": "mp3", "audio": a} for a in audio]}

    def tts(self, flag="--final-voice") -> str:
        self.monkeypatch.setattr("sys.argv", [*self.argv, flag])
        asyncio.run(tts.main())
        return self.capsys.readouterr().out

    def tempo(self, *flags) -> str:
        """跑一次本脚本，回 stderr；有报错退出码必须是 1。"""
        argv = ["--project", str(self.project), "--ffmpeg", str(self.ffmpeg), *flags]
        code = main(argv)
        err = self.capsys.readouterr().err
        assert code == bool(err), err
        return err

    def file(self, key: str) -> Path:
        """raw:句 id、raw.sha:句 id 是库里的，mp3:句 id、sha:句 id 是集里的。"""
        kind, sid = key.split(":")
        if not kind.startswith("raw"):
            return self.audio / f"{sid}.{kind}"
        digest = (self.audio / f"{sid}.sha").read_text()[:12]
        return self.shelf / f"{sid}.{digest}{kind[3:] or '.mp3'}"

    def harm(self, harm: dict[str, bytes | None]) -> dict[str, Path]:
        """None 是删掉，其余是换成这串字节。"""
        files = {key: self.file(key) for key in harm}
        for key, content in harm.items():
            files[key].unlink() if content is None else files[key].write_bytes(content)
        return files

    def refused(self) -> str:
        """提速和 --check 报同一份错，public/audio 和库都不动。"""
        roots = (self.audio, self.store)
        snap = lambda: {p: p.read_bytes() for r in roots for p in r.rglob("*.*")}  # noqa: E731
        before = snap()
        err = self.tempo()
        assert self.tempo("--check") == err != ""
        assert snap() == before
        assert all(line.startswith("ERROR ") for line in err.splitlines()), err
        return err

    def follow(self, err: str) -> None:
        """报错里写什么就做什么，多一个文件也不删；做完 --check 要通过。"""
        for line in err.splitlines():
            it = re.match(r"ERROR (?:坏了|缺了)：(.+?\.(?:mp3|sha))(?=（|。|$)", line)
            for what in re.findall(r"删掉([^。，]+)", line):
                named = re.findall(r"public/audio/\S+\.mp3", what)
                doomed = [self.project / "video" / name for name in named]
                doomed += [Path(it[1])] if "它" in what else []
                doomed += self.audio.glob("*.tempo") if "全部 .tempo" in what else []
                assert doomed or ".tempo" in what, line
                for path in doomed:
                    path.unlink()
            for sha in re.findall(r"把 (public/audio/\S+\.sha) 抄过去", line):
                shutil.copyfile(self.project / "video" / sha, it[1])
        if "重跑 tts" in err:
            self.tts()
        assert self.tempo() == self.tempo("--check") == ""

    def frames(self) -> tuple[list[int], list[int]]:
        """(库里的, 集里的) 各句帧数，按句 id 排。"""
        raw, now = (sorted(d.glob("*.mp3")) for d in (self.shelf, self.audio))
        return [p.stat().st_size // 208 for p in raw], [
            p.stat().st_size // 208 for p in now
        ]


EVERY_RAW = ("raw:p4-01", "raw:p4-02", "raw:p4-03", "raw:p5-01")


@pytest.mark.parametrize("style", ["neutral", "story"])
@pytest.mark.parametrize(
    ("harm", "redo"),
    [
        ({"raw:p4-01": BROKEN_MP3, "raw:p4-03": BROKEN_MP3}, {1, 3}),
        ({"raw:p4-01": None, "raw:p4-03": BROKEN_MP3}, {1, 3}),
        ({"raw:p4-01": BROKEN_MP3, "raw:p4-03": None}, {1, 3}),
        ({"raw:p4-01": b"", "raw:p4-03": BROKEN_MP3}, {1, 3}),
        (dict.fromkeys(EVERY_RAW, BROKEN_MP3), {1, 2, 3, 4}),
        ({"raw:p4-02": BROKEN_MP3}, {2}),
        ({"raw:p4-02": BROKEN_MP3, "mp3:p5-01": BROKEN_MP3}, {2}),
        ({"raw:p4-02": BROKEN_MP3, "sha:p4-02": None}, {2}),
        ({"raw:p4-02": BROKEN_MP3, "sha:p4-02": b"\xff"}, {2}),
        ({"raw.sha:p4-01": None, "raw.sha:p4-03": b"0" * 40}, set()),
        ({"mp3:p4-01": BROKEN_MP3, "mp3:p4-03": b""}, set()),
        (
            {"raw:p4-02": None}
            | dict.fromkeys(("sha:p4-01", "sha:p4-03", "sha:p5-01")),
            {2},
        ),
    ],
    ids=[
        "junk+junk",
        "missing+junk",
        "junk+missing",
        "empty+junk",
        "all-junk",
        "one-junk",
        "junk+local-junk",
        "junk+no-sha",
        "junk+junk-sha",
        "two-sidecars",
        "two-local",
        "missing+rest-no-sha",
    ],
)
def test_following_the_advice_recovers(
    tmp_path, monkeypatch, capsys, harm, redo, style
):
    """坏几句都一次列全，照报错做一遍就好（I-151：原先只报头一句，照做完 `tts` 崩在后一句、
    不带文件名，再跑又只报头一句）。story 档重录的是整块，同块别的句子也要重新加速。
    """
    ep = Episode(tmp_path, monkeypatch, capsys, style)
    files = ep.harm(harm)
    err = ep.refused()
    lines = err.splitlines()
    for key, content in harm.items():  # 每个文件一行，坏了还是缺了
        head = f"ERROR {'缺了' if content is None else '坏了'}：{files[key]}"
        assert sum(line.startswith(head) for line in lines) == 1, err
    raw_hit = any(key.startswith("raw:") for key in harm)  # 先确认、先找备份，再说删
    assert ("先确认不是找错了地方" in lines[0]) == raw_hit, err
    assert len(lines) == len(harm) + (2 if raw_hit else len(harm) > 1), err

    ep.follow(err)
    if style == "story" and redo:
        redo = redo | {1, 2, 3}
    raw = [120 if n in redo else 100 for n in (1, 2, 3, 4)]
    assert ep.frames() == (raw, [n * 4 // 5 for n in raw])
    assert ep.asked == len(redo)  # 没坏的不重录


@pytest.mark.parametrize("state", ["not-sped", "restored", "all-wiped", "two-wiped"])
def test_mp3_without_marker_is_kept_only_when_still_raw(
    tmp_path, monkeypatch, capsys, state
):
    """没有 .tempo 的句子分两种。还没加过速的，集里这份是仅存的好录音，留给 `tts` 补库就不用
    重录；标记被人删掉的，那份已经加过速，留着会被当成 raw 存进库。
    """
    ep = Episode(tmp_path, monkeypatch, capsys, sped=state != "not-sped")
    if state == "restored":  # `tts` 从库里拿回来的两句，别的句子都加过速
        for sid in ("p4-01", "p4-02"):
            ep.file(f"mp3:{sid}").unlink()
            ep.file(f"tempo:{sid}").unlink()
        ep.tts()
    elif state != "not-sped":
        for mark in ep.audio.glob(
            "*.tempo" if state == "all-wiped" else "p4-0[12].tempo"
        ):
            mark.unlink()
    ep.harm({"raw:p4-01": BROKEN_MP3, "raw:p4-02": None, "mp3:p5-01": BROKEN_MP3})
    err = ep.refused()
    keep = state in ("not-sped", "restored")
    assert err.count("还是 1.0×，留着") == (2 if keep else 0), err
    assert ("全部 .tempo" in err) == state.startswith(("restored", "two")), err
    ep.follow(err)
    raw = [100] * 4 if keep else [120, 120, 100, 100]
    assert ep.frames() == (raw, [n * 4 // 5 for n in raw])


def test_good_raws_copied_back_need_no_redub(tmp_path, monkeypatch, capsys):
    """搬库时盘满，整片 raw 成了空文件，旧盘上那份还好好的：先叫人拷回来，照做一句都不重录
    （原先空文件算坏了，直接叫人删）。
    """
    ep = Episode(tmp_path, monkeypatch, capsys)
    shutil.copytree(ep.shelf, tmp_path / "old-disk")
    ep.harm(dict.fromkeys(EVERY_RAW, b""))
    first, *rest = ep.refused().splitlines()
    assert "先拷回来再重跑本脚本" in first and "删掉" not in first, first
    assert sum("（空文件）" in line for line in rest) == 4, rest

    shutil.copytree(tmp_path / "old-disk", ep.shelf, dirs_exist_ok=True)
    assert ep.tempo() == ep.tempo("--check") == ""
    assert (ep.frames(), ep.asked) == (([100] * 4, [80] * 4), 0)


def test_junk_marker_counts_as_mismatch(tmp_path, monkeypatch, capsys):
    """`.tempo` 是乱码：当成对不上的标记，重算时盖掉；raw 也坏了时照样判得出集里那份加过速。"""
    ep = Episode(tmp_path, monkeypatch, capsys)
    ep.file("tempo:p4-02").write_bytes(b"\xff\xfe")
    err = ep.tempo("--check")
    assert err.startswith("FAIL p4-02: 标记 ") and err.count("\n") == 1, err
    assert ep.tempo() == ep.tempo("--check") == ""

    ep.file("tempo:p4-02").write_bytes(b"\xff\xfe")
    ep.harm({"raw:p4-02": BROKEN_MP3})
    ep.follow(ep.refused())
    assert ep.frames() == ([100, 120, 100, 100], [80, 96, 80, 80])


def test_edge_episode_is_sent_to_rate(tmp_path, monkeypatch, capsys):
    """edge 配的不进素材库，叫人「跑一遍 tts 就会补上」会一直绕：直说语速在合成时调，不用本脚本。"""
    ep = Episode(tmp_path, monkeypatch, capsys)

    async def synth_text(_text, _voice, _rate, mp3, **_kw):
        mp3.write_bytes(GOOD_MP3)

    monkeypatch.setattr(tts, "synth_text", synth_text)
    ep.argv = ["tts.py", "--project", str(ep.project), "--engine", "edge"]
    ep.tts("--allow-voice-switch")
    err = ep.refused()
    assert len(err.splitlines()) == 1 and "edge" in err and "--rate" in err, err
    assert "跑一遍 tts" not in err and "删" not in err


#: 整集都摸不到的几种由来，和报错里该有的那句
WHOLE_MISSING = {
    "renamed": "目录不存在",
    "env-unset": "现在没设，用的是默认目录",
    "unreadable": "读不了：[Errno 13]",
    "no-enter": "读不了：[Errno 13]",
    "never-stored": "跑一遍 tts 就会补上",
    "no-sha": "目录不存在",
    "junk-sha": "目录不存在",
    "root-shut": "读不了：[Errno 13]",
    "new-worktree": "目录不存在",
    "empty-shelf": "4 句一份都没有",
}


@pytest.mark.parametrize("why", WHOLE_MISSING)
def test_whole_episode_missing_never_advises_deleting(
    tmp_path, monkeypatch, capsys, why
):
    """整集的 raw 都摸不到，多半是找错了地方：只叫人核对，一句删文件的话都没有（I-151：原先叫人
    删光整集已加速的配音再重配）。找对地方就好，一句都不重录。
    """
    ep = Episode(tmp_path, monkeypatch, capsys, sped=why != "never-stored")
    shas = {p: p.read_bytes() for p in ep.audio.glob("*.sha")}
    shut = {"root-shut": ep.store}.get(why, ep.shelf)
    mode = {"unreadable": 0o000, "root-shut": 0o000, "no-enter": 0o400}.get(why)
    if why == "env-unset":  # 退回默认目录，那里没有这一集
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("VIBE_VIDEO_TTS_STORE")
    elif why == "never-stored":  # 比如带 --no-store 配的
        shutil.rmtree(ep.store)
    elif mode is None:  # 库里还是旧叶名
        ep.shelf.rename(ep.store / "old-name")
    # 没有 .sha 就没有摘要可查，照样要认得出是整集找不到
    if why == "new-worktree":  # 集里什么都没有，只剩入了库的 manifest
        for path in ep.audio.glob("p*"):
            path.unlink()
    elif why == "empty-shelf":
        ep.shelf.mkdir()
    if why in ("no-sha", "root-shut", "empty-shelf"):
        for path in shas if why != "root-shut" else [ep.audio / "p4-02.sha"]:
            path.unlink()
    elif why == "junk-sha":
        for path in shas:
            path.write_bytes(b"\xff")
    if mode is not None:
        shut.chmod(mode)
        if os.access(shut, os.R_OK | os.X_OK):
            pytest.skip("root 不受目录权限约束")
    try:
        if why in ("renamed", "env-unset", "unreadable", "no-enter"):
            # 集里的 mp3 和 .sha 都在，--plan 不查库：没修好它也说没事，不能拿它对账
            assert "待合成合计 0 句" in ep.tts("--plan")
        err = [ep.tempo(), ep.tempo("--check")]
    finally:
        if mode is not None:
            shut.chmod(0o755)
    lines = err[0].splitlines()
    assert err[0] == err[1] and len(lines) == (4 if why == "junk-sha" else 3), err
    assert "删" not in err[0]
    for word in ("VIBE_VIDEO_TTS_STORE", ep.project.name, WHOLE_MISSING[why]):
        assert word in err[0], err[0]
    doc, title = re.search(r"照 (references/\S+\.md) 的「(.+?)」", err[0]).groups()
    assert title in (SCRIPTS.parent / doc).read_text(encoding="utf-8")
    sped = why not in ("never-stored", "new-worktree")
    assert ("核对完直接重跑本脚本" in lines[-1]) == sped
    assert ("别拿 tts --plan 当准" in lines[-1]) == sped
    assert ("先跑 tts --plan 对账" in err[0]) == (not sped)
    assert ("跑一遍 tts 就会补上" in err[0]) == (not sped)

    if (ep.store / "old-name").is_dir():  # 07 那一段：库内目录改键
        shutil.rmtree(ep.shelf, ignore_errors=True)
        (ep.store / "old-name").rename(ep.shelf)
    monkeypatch.setenv("VIBE_VIDEO_TTS_STORE", str(ep.store))
    if why == "junk-sha":  # 点了名的先挪开，不然 `tts` 读到就崩
        named = re.search(r"集里的 (\S+) 读不出", lines[2])[1].split("、")
        assert named == sorted(p.name for p in shas)
        for name in named:
            (ep.audio / name).rename(tmp_path / name)
    if not sped:  # 对上账：要合成的都能从库里直收
        plan = ep.tts("--plan")
        todo = re.search(r"待合成合计 (\d+) 句(?:（其中 (\d+) 句由版本库直收)?", plan)
        assert todo[1] == (todo[2] or "0"), plan
    if why == "never-stored":  # 报错里说的：没存进去过，跑一遍 tts 就会补上
        ep.tts()
    if err := ep.tempo():  # 地方对了，剩下没有 .sha 的照新报错修
        assert why in ("no-sha", "junk-sha", "root-shut", "new-worktree", "empty-shelf")
        ep.follow(err)
    assert ep.tempo() == ep.tempo("--check") == ""
    assert (ep.frames(), ep.asked) == (([100] * 4, [80] * 4), 0)


def test_episode_never_dubbed_is_one_line(tmp_path, monkeypatch, capsys):
    """整集都没有 .sha（换了 worktree 还没跑 `tts`）：合成一行，不逐句刷屏。"""
    ep = Episode(tmp_path, monkeypatch, capsys)
    for path in [*ep.audio.glob("p*")]:
        path.unlink()
    err = ep.refused()
    assert len(err.splitlines()) == 1 and "4 句一个都没有" in err, err
    ep.follow(err)
    assert (ep.frames(), ep.asked) == (([100] * 4, [80] * 4), 0)


def test_system_error_does_not_advise_deleting(tmp_path, monkeypatch, capsys):
    """打不开不等于坏了：系统不让读时，哪怕别的句子真坏了，也先叫人查权限和磁盘，不叫人删。
    拿目录冒充文件，root 下也打不开。"""
    ep = Episode(tmp_path, monkeypatch, capsys)
    files = ep.harm({"raw:p4-01": BROKEN_MP3, "raw:p4-03": None})
    files["raw:p4-03"].mkdir()
    denied = ep.file("raw:p4-02")
    denied.chmod(0o000)
    root = os.access(denied, os.R_OK)
    err = ep.tempo()
    assert ep.tempo("--check") == err
    denied.chmod(0o644)
    assert f"ERROR 打不开：{files['raw:p4-03']}" in err and "坏了：" in err
    assert root or f"ERROR 打不开：{denied}" in err
    assert "先查权限和磁盘" in err and "删" not in err

    files["raw:p4-03"].rmdir()  # 打得开了，剩下的照新报错修
    files["raw:p4-03"].write_bytes(GOOD_MP3)
    ep.follow(ep.refused())
    assert ep.frames()[0] == [120, 100, 100, 100]


def test_pick_kbps_names_the_broken_source(tmp_path):
    src = tmp_path / "p4-01.mp3"
    for broken in (BROKEN_MP3, BROKEN_TAG):
        src.write_bytes(broken)
        with pytest.raises(TempoError, match="坏了：.*p4-01.mp3"):
            pick_kbps(src)
    src.write_bytes(GOOD_MP3)
    assert pick_kbps(src) == 64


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
