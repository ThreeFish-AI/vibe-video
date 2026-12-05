"""check_archify 结构门：素材帧率口径、未知 slug 与 rate 预演的失败形态。

夹具在 tmp_path 铺最小工程（manifest / views / 产物 / sidecar / scenes cue），
默认不给 audio manifest——rate 预演按设计跳过并 WARN，不影响受测判据；rate 预演
与 --stills 的用例另给 audio manifest（Fixture manifest.json × timing.json）。CLI 门
测试断言 (returncode, 输出子串)，同 test_check_archify_coverage 范式。
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from helpers import timing_constants

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_archify.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"

CHAPTER = {
    "id": "ch1",
    "label": "首章",
    "file": "demo--ch1.mp4",
    "endStill": "demo--ch1-end.png",
    "beats": 1,
    "leadSec": 2.0,
    "storySec": 3.0,
    "beatNodes": ["n1"],
}

#: 求和扩窗拼写（I-023 放行）：Fixture 时间轴上 p0-01 为 103 帧、p0-02 为 98 帧
SUM2 = "dur('p0-01') + dur('p0-02')"


def _scene(slug: str, cue_dur: str = "dur('p0-01')", fit: str | None = None) -> str:
    fit_lit = f", fit: '{fit}'" if fit else ""
    return (
        "export const P0X = () => (\n"
        f'  <ArchifyRecap slug="{slug}" caption="演示" variant="inset"\n'
        "    cues={[\n"
        "      {chapterId: 'ch1', at: at('p0-01') - bA.from, "
        f"durationInFrames: {cue_dur}{fit_lit}}},\n"
        "    ]}\n"
        "  />\n"
        ");\n"
    )


def build(
    tmp_path: Path,
    *,
    chapter_fps: dict,
    cue_slug: str = "demo",
    story_sec: float = 3.0,
    cue_dur: str = "dur('p0-01')",
    fit: str | None = None,
    audio: bool = False,
) -> Path:
    root = tmp_path / "fixture-check-archify"
    arch = root / "video" / "public" / "archify"
    (arch / "views").mkdir(parents=True)
    (arch / "views" / "demo.json").write_text(json.dumps([{"id": "ch1"}]), "utf-8")
    for name in (CHAPTER["file"], CHAPTER["endStill"]):
        (arch / name).write_bytes(b"x")
    # 顶层 measured_fps 取 CDP 档的 CFR 输出值（恒 25），真实采集帧率只在逐章 capture_fps
    (arch / "demo.json").write_text(
        json.dumps(
            {
                "slug": "demo",
                "measured_fps": 25.0,
                "chapters": [{"id": "ch1", **chapter_fps}],
            }
        ),
        "utf-8",
    )
    src = root / "video" / "src"
    (src / "scenes").mkdir(parents=True)
    (src / "archify.manifest.ts").write_text(
        "export const ARCHIFY = "
        + json.dumps(
            {"demo": {"slug": "demo", "chapters": [dict(CHAPTER, storySec=story_sec)]}},
            ensure_ascii=False,
        )
        + " as const satisfies Record<string, ArchifyDiagram>;\n",
        "utf-8",
    )
    (src / "scenes" / "P0X.tsx").write_text(_scene(cue_slug, cue_dur, fit), "utf-8")
    if audio:
        # rate 预演与 --stills 读的配音时间轴：Fixture manifest × 时序常数
        aud = root / "video" / "public" / "audio"
        aud.mkdir(parents=True)
        (aud / "manifest.json").write_bytes((FIXTURES / "manifest.json").read_bytes())
        (src / "timing.json").write_text(json.dumps(timing_constants()), "utf-8")
    return root


def run_archify_gate(root: Path, *extra: str) -> tuple[int, str]:
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", str(root), *extra],
        capture_output=True,
        text=True,
        check=False,
    )
    return r.returncode, r.stdout + r.stderr


def test_low_capture_fps_warns_despite_cfr_measured_fps(tmp_path):
    """CDP 档 measured_fps 恒 25：门须按逐章 capture_fps 判，否则 min_fps 形同虚设。"""
    rc, out = run_archify_gate(
        build(tmp_path, chapter_fps={"measured_fps": 25.0, "capture_fps": 12.0})
    )
    assert rc == 0 and "录制帧率 12.0 < 18.0" in out, out

    rc, out = run_archify_gate(
        build(tmp_path / "ok", chapter_fps={"measured_fps": 25.0, "capture_fps": 24.0})
    )
    assert rc == 0 and "录制帧率" not in out, out


def test_legacy_sidecar_falls_back_to_measured_fps(tmp_path):
    """playwright 档无 capture_fps：回退逐章 measured_fps（VFR 实测值）。"""
    rc, out = run_archify_gate(build(tmp_path, chapter_fps={"measured_fps": 15.0}))
    assert "录制帧率 15.0 < 18.0" in out, out


def test_cue_with_unknown_slug_fails_not_crashes(tmp_path):
    """cue 引用 manifest 外的图 → 点名 FAIL，而非 KeyError traceback。"""
    rc, out = run_archify_gate(
        build(tmp_path, chapter_fps={"capture_fps": 25.0}, cue_slug="ghost")
    )
    assert rc == 1 and "ghost" in out and "不存在的图" in out, out
    assert "Traceback" not in out, out


# ---------------- fps 口径边界（topology C11 特征加固：钉现状，非收编） ----------------


def _sidecar(root: Path) -> Path:
    return root / "video" / "public" / "archify" / "demo.json"


def test_zero_capture_fps_treated_as_missing_by_or_chain(tmp_path):
    """capture_fps=0.0 是 falsy——现状 `capture_fps or measured_fps` 把它当缺失
    回退 measured_fps=25.0，门放行。录制器 encode_frames 已构造性排除 0.0，该
    形态只在手改/损坏输入可达；本用例钉住现状语义，收编口径时不得静默变更。"""
    rc, out = run_archify_gate(
        build(tmp_path, chapter_fps={"capture_fps": 0.0, "measured_fps": 25.0})
    )
    assert rc == 0 and "录制帧率" not in out, out


def test_chapter_without_id_still_enters_fps_min(tmp_path):
    """章 dict 缺 `id` 键照常参与 min 判定——fps 提取不读章 id（id 只在
    manifest×views 一致性面消费），缺 id 不会把该章静默滤出帧率门。"""
    root = build(tmp_path, chapter_fps={"capture_fps": 25.0})
    d = json.loads(_sidecar(root).read_text("utf-8"))
    d["chapters"] = [{"id": "ch1", "capture_fps": 25.0}, {"measured_fps": 15.0}]
    _sidecar(root).write_text(json.dumps(d), "utf-8")
    rc, out = run_archify_gate(root)
    assert rc == 0 and "录制帧率 15.0 < 18.0" in out, out


def test_top_level_measured_fps_fallback_without_chapters(tmp_path):
    """sidecar 无 `chapters` 键 → 逐章列表为空，回退顶层 measured_fps=9.0 判门。"""
    root = build(tmp_path, chapter_fps={"capture_fps": 25.0})
    d = json.loads(_sidecar(root).read_text("utf-8"))
    d.pop("chapters")
    d["measured_fps"] = 9.0
    _sidecar(root).write_text(json.dumps(d), "utf-8")
    rc, out = run_archify_gate(root)
    assert rc == 0 and "录制帧率 9.0 < 18.0" in out, out


# ---------------- rate 预演与 K4 退场帧：求和扩窗 cue 按各段之和取窗（I-119） ----------------
# Fixture 时间轴（30fps）：p0-01 自第 18 帧起 103 帧（3.433s），p0-02 98 帧（3.267s），
# 求和窗 201 帧 = 6.7s。倍率 = 章 storySec ÷ 窗秒数，带 [0.7, 1.35]；显式 stretch
# 且越界才 FAIL，自动档越界只进冻结 / 裁切清单。


def _build_rate(
    tmp_path: Path, *, story_sec: float, cue_dur: str, fit: str | None = None
) -> Path:
    """rate 预演 / --stills 用工程：帧率达标，并给 audio manifest。"""
    return build(
        tmp_path,
        chapter_fps={"capture_fps": 25.0},
        story_sec=story_sec,
        cue_dur=cue_dur,
        fit=fit,
        audio=True,
    )


def test_sum_window_auto_fit_lands_in_hold_list(tmp_path):
    """章 3.0s + 求和窗 6.7s → 倍率 0.45 < 0.7：自动档落冻结补足并点名（修前按
    首段句窗算成 0.87，漏报）。"""
    rc, out = run_archify_gate(_build_rate(tmp_path, story_sec=3.0, cue_dur=SUM2))
    assert rc == 0, out
    assert "变速铺满 0 · 冻结补足 1 · 裁切 0" in out, out
    assert "demo/ch1@p0-01 章 3.0s < 窗 6.7s（2 段之和） → 播完冻结尾帧" in out, out
    assert "FAIL 0" in out, out


def test_sum_window_auto_fit_lands_in_trim_list(tmp_path):
    """章 12.0s + 求和窗 6.7s → 倍率 1.79 > 1.35：自动档落裁切清单，窗秒数按整窗写
    （不是首段的 3.4s）。"""
    rc, out = run_archify_gate(_build_rate(tmp_path, story_sec=12.0, cue_dur=SUM2))
    assert rc == 0, out
    assert "变速铺满 0 · 冻结补足 0 · 裁切 1" in out, out
    assert "demo/ch1@p0-01 章 12.0s > 窗 6.7s（2 段之和） → 原速播、父级裁切" in out, (
        out
    )
    assert "FAIL 0" in out, out


def test_sum_window_explicit_stretch_in_band_passes(tmp_path):
    """章 6.7s + 求和窗 6.7s → 倍率 1.00 在带内：合法的显式 stretch 不得被拦
    （修前按首段句窗算成 1.95，误拦）。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=6.7, cue_dur=SUM2, fit="stretch")
    )
    assert rc == 0, out
    assert "变速铺满 1 · 冻结补足 0 · 裁切 0" in out, out
    assert "FAIL 0" in out and "越界" not in out, out


def test_sum_window_explicit_stretch_out_of_band_fails_with_window_hint(tmp_path):
    """章 12.0s + 求和窗 → 倍率 1.79 越界：仍 FAIL，倍率与建议文案按整窗陈述。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=12.0, cue_dur=SUM2, fit="stretch")
    )
    assert rc == 1, out
    assert (
        "demo/ch1 @ p0-01: 显式 fit='stretch' 但 playbackRate 1.79 越界 [0.7, 1.35]；"
        "该 cue 窗（2 段之和 6.7s）需落在 8.9–17.1s，或去掉显式 fit 让它自动降档" in out
    ), out


def test_single_sentence_window_output_unchanged(tmp_path):
    """单句窗对照：自动档两档（铺满 / 裁切）的汇总行与清单行同修前逐字一致，
    输出不出现「窗」。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=3.0, cue_dur="dur('p0-01')")
    )
    assert rc == 0, out
    assert "变速铺满 1 · 冻结补足 0 · 裁切 0" in out and "    · " not in out, out
    assert "窗" not in out, out

    rc, out = run_archify_gate(
        _build_rate(tmp_path / "trim", story_sec=6.7, cue_dur="dur('p0-01')")
    )
    assert rc == 0, out
    assert "变速铺满 0 · 冻结补足 0 · 裁切 1" in out, out
    assert "demo/ch1@p0-01 章 6.7s > 句 3.4s → 原速播、父级裁切" in out, out
    assert "窗" not in out, out


def test_single_sentence_window_explicit_stretch_hint_unchanged(tmp_path):
    """单句窗 + 显式 stretch 越界：FAIL 文案仍是「该句需落在」，同修前逐字一致。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=6.7, cue_dur="dur('p0-01')", fit="stretch")
    )
    assert rc == 1, out
    assert "playbackRate 1.95 越界 [0.7, 1.35]；该句需落在 5.0–9.6s" in out, out
    assert "窗" not in out, out


def test_sum_window_missing_segment_fails_by_name(tmp_path):
    """求和窗第二段不在 audio manifest → 点名 FAIL 并跳过该 cue：不回落首段
    （修前静默按首段句窗算倍率、rc 0），不计入分档。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=3.0, cue_dur="dur('p0-01') + dur('p9-99')")
    )
    assert rc == 1, out
    assert (
        "FAIL demo/ch1: 求和窗第 2 段句 p9-99 不在 narration/manifest"
        "（整窗须落在同一份 manifest 内）" in out
    ), out
    assert "变速铺满 0 · 冻结补足 0 · 裁切 0" in out and "    · " not in out, out


def test_sum_window_missing_middle_segment_names_its_position(tmp_path):
    """三段窗缺中间一段 → 点名的是缺失段自己的序号（第 2 段），不是段数（3）。"""
    rc, out = run_archify_gate(
        _build_rate(
            tmp_path,
            story_sec=3.0,
            cue_dur="dur('p0-01') + dur('p9-99') + dur('p0-02')",
        )
    )
    assert rc == 1, out
    assert (
        "FAIL demo/ch1: 求和窗第 2 段句 p9-99 不在 narration/manifest"
        "（整窗须落在同一份 manifest 内）" in out
    ), out
    assert "变速铺满 0 · 冻结补足 0 · 裁切 0" in out and "    · " not in out, out


STILLS_HEAD = "./node_modules/.bin/remotion still src/index.ts Main out/k/demo--ch1-"
STILLS_TAIL = " --scale=0.5 --log=error   # 期望：首章 · 首拍 n1 / 末拍 n1 · 字幕="


def test_stills_k4_frame_follows_sum_window(tmp_path):
    """--stills：K4 退场帧取整窗末尾（18 + 103 + 98 − 4 = 215，修前是 117），
    行尾注释点出末段句。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=3.0, cue_dur=SUM2), "--stills"
    )
    assert rc == 0, out
    assert out == (
        "# archify 对位抽帧（工程根 video/ 下执行）\n"
        + STILLS_HEAD
        + "K1入场-21.png --frame=21"
        + STILLS_TAIL
        + "p0-01..p0-02\n"
        + STILLS_HEAD
        + "K4退场-215.png --frame=215"
        + STILLS_TAIL
        + "p0-01..p0-02\n"
    ), out


def test_stills_single_sentence_window_k4_unchanged(tmp_path):
    """--stills 单句窗对照：K4 = 18 + 103 − 4 = 117，输出全文同修前逐字一致。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=3.0, cue_dur="dur('p0-01')"), "--stills"
    )
    assert rc == 0, out
    assert out == (
        "# archify 对位抽帧（工程根 video/ 下执行）\n"
        + STILLS_HEAD
        + "K1入场-21.png --frame=21"
        + STILLS_TAIL
        + "p0-01\n"
        + STILLS_HEAD
        + "K4退场-117.png --frame=117"
        + STILLS_TAIL
        + "p0-01\n"
    ), out


def test_stills_sum_window_missing_segment_warns_and_skips(tmp_path):
    """--stills：求和窗有段不在 audio manifest → 点名 WARN 并跳过该 cue 的抽帧
    命令（退场点不可知；修前照常给出按首段句窗算的 K4）。"""
    rc, out = run_archify_gate(
        _build_rate(tmp_path, story_sec=3.0, cue_dur="dur('p0-01') + dur('p9-99')"),
        "--stills",
    )
    assert rc == 0, out
    assert out == (
        "# archify 对位抽帧（工程根 video/ 下执行）\n"
        "  WARN demo/ch1@p0-01: 求和窗有句不在 manifest，K4 退场帧待重跑 tts\n"
    ), out
