"""qa_check 判据（PIL 合成图）与 WCAG 对比度计算。"""

from __future__ import annotations

import functools
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

import langs  # noqa: E402
import qa_frames  # noqa: E402
from qa_frames import (  # noqa: E402
    beat_head_samples,
    check_frames,
    check_theme,
    frame_diff,
    tail_row_has_fade,
    wcag_ratio,
)


def make_png(path: Path, mode: str, scale: float = 1.0) -> None:
    """合成测试帧。几何须与真实成片一致（见 qa_frames.SUBTITLE_BOX_H_PX）：

    字幕安全带 = 底部 160px；其中**下** 132px 是字幕框自身占位，只有**上** 28px
    （y ∈ [h-160, h-132)）是「不该有东西」的窄带 —— 侵入判据只看这一条。
    """
    w, h = round(1920 * scale), round(1080 * scale)
    arr = np.zeros((h, w), dtype=np.uint8)  # 深色底 #0E1116 ≈ 17
    arr[:] = 17
    if mode == "subtitle":  # 底部中央字幕条（落在框占位区内，不构成侵入）
        bw = round(600 * scale)
        x0 = (w - bw) // 2
        arr[h - round(80 * scale) : h - round(20 * scale), x0 : x0 + bw] = 235
    elif mode == "intrude":  # 压进框上方窄带的角标
        arr[
            h - round(158 * scale) : h - round(136 * scale),
            round(60 * scale) : round(220 * scale),
        ] = 210
    elif mode == "content":  # 正常帧：字幕 + 内容区中部一块亮矩形（I-020 用）
        arr[
            h - round(80 * scale) : h - round(20 * scale),
            (w - round(600 * scale)) // 2 : (w + round(600 * scale)) // 2,
        ] = 235
        arr[
            h // 3 : h // 3 + round(200 * scale),
            (w - round(500 * scale)) // 2 : (w - round(500 * scale)) // 2
            + round(500 * scale),
        ] = 200
    elif mode == "bright":
        arr[:] = 120
    path.write_bytes(b"")
    Image.fromarray(arr).save(path)


def run_check(tmp_path: Path, names: list[str], scale: float = 1.0) -> list[str]:
    out = tmp_path / "frames"
    out.mkdir(exist_ok=True)
    for n in names:
        make_png(
            out / f"{n}.png",
            n if n.startswith(("subtitle", "intrude", "bright")) else "subtitle",
            scale,
        )
    msgs: list[str] = []
    check_frames(out, names, scale, fade_exempt_last=False, msgs=msgs)
    return msgs


def test_black_frame_fails(tmp_path):
    msgs = run_check(tmp_path, ["bright", "subtitle"], scale=1.0)
    # 直接构造全黑帧再测
    out = tmp_path / "frames"
    Image.fromarray(np.zeros((1080, 1920), dtype=np.uint8)).save(out / "p9-99.png")
    msgs = []
    check_frames(out, ["p9-99"], 1.0, False, msgs)
    assert any("黑帧" in m and m.startswith("FAIL") for m in msgs)


def test_normal_subtitle_frame_clean(tmp_path):
    msgs = run_check(tmp_path, ["subtitle"])
    assert not any(m.startswith("FAIL") for m in msgs)
    assert not any("侵入" in m for m in msgs)


def test_intrusion_warns(tmp_path):
    """字幕框**上方**窄带（y∈[h-160,h-132)）出现亮块 = 角标压进安全区。"""
    out = tmp_path / "frames"
    out.mkdir(exist_ok=True)
    w, h = 1920, 1080
    arr = np.full((h, w), 17, dtype=np.uint8)
    arr[h - 80 : h - 20, (w - 600) // 2 : (w + 600) // 2] = 235  # 字幕（框占位区内）
    arr[h - 158 : h - 136, 60:220] = 210  # 角标压进框上方窄带
    Image.fromarray(arr).save(out / "p5-99.png")
    msgs: list[str] = []
    check_frames(out, ["p5-99"], 1.0, False, msgs)
    assert any("侵入" in m for m in msgs)


def test_translucent_subtitle_does_not_self_report(tmp_path):
    """回归 2026-08-21 假报：半透明字幕底（灰度 ≈0.12）+ 亮笔画，不得报侵入。

    旧判据「亮列连通段 + 最宽段=字幕框」会把每个汉字当独立亮段（14 字 → 14 段），
    于是字幕自己刷出十几条「侵入」——本集全片 500+ 条假 WARN 的根因。
    """
    out = tmp_path / "frames"
    out.mkdir(exist_ok=True)
    w, h = 1920, 1080
    arr = np.full((h, w), 17, dtype=np.uint8)
    box_x0, box_x1 = (w - 900) // 2, (w + 900) // 2
    arr[h - 120 : h - 54, box_x0:box_x1] = 30  # 半透明底：rgba(6,8,12,.68) 压深色底
    for k in range(14):  # 14 个字，每个 44px 宽、间隔 20px —— 笔画远亮于底
        x = box_x0 + 24 + k * 62
        arr[h - 108 : h - 66, x : x + 44] = 240
    Image.fromarray(arr).save(out / "p7-01.png")
    msgs: list[str] = []
    check_frames(out, ["p7-01"], 1.0, False, msgs)
    assert not any("侵入" in m for m in msgs), msgs


def test_frozen_frame_warns(tmp_path):
    out = tmp_path / "frames"
    out.mkdir(exist_ok=True)
    img = np.full((1080, 1920), 17, dtype=np.uint8)
    img[100:200, 100:400] = 200
    for n in ("p2-01", "p2-02"):
        Image.fromarray(img).save(out / f"{n}.png")
    msgs: list[str] = []
    check_frames(out, ["p2-01", "p2-02"], 1.0, False, msgs)
    assert any("冻帧" in m for m in msgs)


def _subtitle_strokes(n_chars: int, char_w: int, gap: int, static: str) -> np.ndarray:
    """静持幕帧：内容区形态由 static 选定（两帧逐位一致），字幕带稀疏笔画换字。

    几何对齐真实形态：笔画稀疏分布让 16×16 降采样后字幕行 cell 均值全部留在
    全局均值同侧——换字一位不翻，指纹必碰撞（I-085 复现前提）。
    装置区逐位一致 = stuck-beat 形态基底（I-088：装置区零差仅字幕推进 → WARN，
    见 test_stuck_beat_subtitle_only_warns）；「实差涉及装置区」的合法静持路径
    由调用方在装置区补超 JND 微动小块（见 test_static_hold_subtitle_change_
    not_frozen）。
    """
    w, h = 1920, 1080
    arr = np.full((h, w), 17, dtype=np.uint8)
    if static == "card":  # 署源卡静持幕（上游 ep14 P5 形态）
        arr[300:700, 500:1400] = 90
        arr[320:680, 520:1380] = 45
    else:  # 装置静持（上游 ep16/18/19 形态）
        arr[400:650, 700:1250] = 60
    x0 = (w - (n_chars * char_w + (n_chars - 1) * gap)) // 2
    for k in range(n_chars):
        x = x0 + k * (char_w + gap)
        arr[h - 108 : h - 66, x : x + char_w] = 240
    return arr


@pytest.mark.parametrize("static", ["card", "device"])
def test_static_hold_subtitle_change_not_frozen(tmp_path, static):
    """I-085：静持幕 + 仅字幕换字 → 指纹碰撞但像素复核有实差，不判冻帧。

    上游形态（claude-code-chapters ep14/16/18/19 四集 ≥8 处该 WARN 全误报，
    人工 ImageChops diff max 196–253）：16×16 均值哈希对同带稀疏笔画重排失明。
    修复 = 指纹相同帧对先做 frame_diff 像素级复核——字幕带有实差 = 烧录字幕
    推进 = 时间在走 → 降 INFO 留痕；真冻帧正控见 test_frozen_frame_warns 与
    test_freeze_recheck_sub_jnd_noise_still_warns。
    I-088 演进：INFO 判据收紧为「实差涉及装置区」（装置微动/ChapterProgress
    前沿推进 = 时间在走的证据），fixture 第二帧装置区补超 JND 微动小块锚定该
    路径；装置区逐位一致的 stuck-beat 形态拆至 test_stuck_beat_subtitle_only_
    warns（I-088 升 WARN）。
    """
    out = tmp_path / "frames"
    out.mkdir()
    Image.fromarray(_subtitle_strokes(14, 44, 20, static)).save(out / "p5-06.png")
    b = _subtitle_strokes(12, 50, 24, static)
    b[500:508, 600:608] += 180  # 装置区微动小块：|Δ|=180 > JND，不改 16×16 位
    Image.fromarray(b).save(out / "p5-07.png")
    # 复现前提自检：指纹确实碰撞——若 fixture 改动使其不再碰撞，测试须大声
    # 失败，否则退化成「哈希不同所以没 WARN」的空转正控
    ha = qa_frames.mean_hash(
        np.asarray(Image.open(out / "p5-06.png").convert("L").resize((16, 16)))
    )
    hb = qa_frames.mean_hash(
        np.asarray(Image.open(out / "p5-07.png").convert("L").resize((16, 16)))
    )
    assert ha == hb
    msgs: list[str] = []
    check_frames(out, ["p5-06", "p5-07"], 1.0, False, msgs)
    assert not any(m.startswith("WARN") and "帧指纹相同" in m for m in msgs), msgs
    assert any(m.startswith("INFO") and "不判冻帧" in m for m in msgs), msgs


def test_stuck_beat_subtitle_only_warns(tmp_path):
    """I-088：装置区逐位一致 + 仅字幕带差 = beat 错位嫌疑，恢复 WARN。

    I-085 两态判别把该形态连带降 INFO（PR #69 F4 留痕的方向级缺口，Context-
    Reviewer 合成 stuck-beat 实验证分支版报 INFO）。但装置区零差而时间仅在
    字幕层走恰是「句子未被分镜覆盖/采样窗错位」的信号——装置区冻结 = beat
    未切换。可证伪锚：本 fixture 即该实验形态，修复后须转 WARN。
    边界：无 ChapterProgress 的系列（chapters.json 为空时该全局层自渲染
    null），静止装置的合法静持与 stuck-beat 在像素上同形态——WARN 是复核
    信号非定罪（不影响退出码），文案已带 check_script --check-scenes 处置。
    """
    out = tmp_path / "frames"
    out.mkdir()
    Image.fromarray(_subtitle_strokes(14, 44, 20, "device")).save(out / "p5-06.png")
    Image.fromarray(_subtitle_strokes(12, 50, 24, "device")).save(out / "p5-07.png")
    ha = qa_frames.mean_hash(
        np.asarray(Image.open(out / "p5-06.png").convert("L").resize((16, 16)))
    )
    hb = qa_frames.mean_hash(
        np.asarray(Image.open(out / "p5-07.png").convert("L").resize((16, 16)))
    )
    assert ha == hb
    # 分带判据前提自检：差异全落字幕带（bbox.y0 ≥ h-SUBTITLE_BAND_PX）
    d = frame_diff(out / "p5-06.png", out / "p5-07.png")
    assert d["shape"] == (1080, 1920)
    assert d["bbox"][1] >= d["shape"][0] - qa_frames.SUBTITLE_BAND_PX
    msgs: list[str] = []
    check_frames(out, ["p5-06", "p5-07"], 1.0, False, msgs)
    assert any(m.startswith("WARN") and "装置区冻结仅字幕推进" in m for m in msgs), msgs
    assert not any(m.startswith("INFO") and "不判冻帧" in m for m in msgs), msgs


def test_freeze_recheck_sub_jnd_noise_still_warns(tmp_path):
    """真冻帧检出的硬约束正控：亚 JND 噪声（|Δ|=5 < 12）不构成「有实差」。

    若复核阈值低于 jpeg 噪声底，草渲压缩噪声会让真冻帧（内容全同、仅解码
    噪声微差）借 INFO 逃过 WARN——门为假阳收紧时不得顺手放走真冻帧。
    """
    out = tmp_path / "frames"
    out.mkdir()
    img = np.full((1080, 1920), 17, dtype=np.uint8)
    img[100:200, 100:400] = 200
    noisy = img.copy()
    noisy[500:504, 500:504] += 5  # 17 → 22，|Δ|=5 < DIFF_JND 12
    Image.fromarray(img).save(out / "p2-01.png")
    Image.fromarray(noisy).save(out / "p2-02.png")
    assert frame_diff(out / "p2-01.png", out / "p2-02.png")["frac"] == 0.0
    msgs: list[str] = []
    check_frames(out, ["p2-01", "p2-02"], 1.0, False, msgs)
    assert any(m.startswith("WARN") and "帧指纹相同" in m for m in msgs), msgs


def test_wcag_known_ratios():
    # WCAG 2.x 已知值：黑 vs 白 = 21:1；#F5C542 vs #0E1116 ≈ 11.66:1（与三集实测一致）
    assert abs(wcag_ratio((0, 0, 0), (255, 255, 255)) - 21.0) < 0.01
    assert abs(wcag_ratio((245, 197, 66), (14, 17, 22)) - 11.66) < 0.05


def test_theme_check_passes_and_fails(tmp_path):
    theme = tmp_path / "video/src/design/theme.ts"
    theme.parent.mkdir(parents=True)
    theme.write_text(
        "export const theme = {\n  bg: '#0E1116',\n  good: '#F5C542',\n  bad: '#5A6274',\n} as const;\n",
        encoding="utf-8",
    )
    msgs: list[str] = []
    check_theme(tmp_path, msgs)
    joined = "\n".join(msgs)
    assert "good" not in joined  # 4.5:1 以上不进 msgs
    assert any("bad" in m and m.startswith("FAIL") for m in msgs)


def _write_theme(tmp_path: Path, body: str) -> None:
    theme = tmp_path / "video/src/design/theme.ts"
    theme.parent.mkdir(parents=True, exist_ok=True)
    theme.write_text(f"export const theme = {{\n{body}}} as const;\n", encoding="utf-8")


def test_check_theme_surface_slots_exempted(tmp_path):
    """表面绑定色豁免（I-073）：paper*/terminal* 槽不落页面 bg，不判 FAIL。

    context-layer 集实证误报形态：paperInk/paperInkDim/terminalBg 是纸面墨与
    终端内底，语义上永不出现在页面 bg 上，对 bg 配对属门辖域外。
    """
    _write_theme(
        tmp_path,
        "  bg: '#0E1116',\n"
        "  text: '#F2F5FA',\n"
        "  concept: '#5B8DC9',\n"
        "  paper: '#F2F5FA',\n"
        "  paperInk: '#171C26',\n"
        "  paperInkDim: '#5a6472',\n"
        "  terminalBg: '#0B0E14',\n",
    )
    msgs: list[str] = []
    check_theme(tmp_path, msgs)
    assert [m for m in msgs if m.startswith("FAIL")] == []


def test_check_theme_still_fails_low_contrast_concept(tmp_path):
    """豁免不打开检出口子：真低对比概念色（非豁免前缀）必须仍 FAIL（I-073）。"""
    _write_theme(
        tmp_path,
        "  bg: '#0E1116',\n  muted: '#5A6274',\n  paper: '#171C26',\n",
    )
    msgs: list[str] = []
    check_theme(tmp_path, msgs)
    assert any("muted" in m and m.startswith("FAIL") for m in msgs)


def test_check_theme_surface_prefix_does_not_shadow_other_keys(tmp_path):
    """前缀豁免只遮蔽 paper*/terminal* 同前缀键，其余键逐一保留检查（I-073）。"""
    _write_theme(
        tmp_path,
        "  bg: '#0E1116',\n"
        "  paperInk: '#171C26',\n"
        "  paperline: '#5A6274',\n"  # paper 前缀 → 豁免
        "  muted: '#5A6274',\n"  # 非豁免 → 仍 FAIL
        "  terminalBg: '#0B0E14',\n"
        "  term: '#5A6274',\n",  # 非 terminal 前缀 → 仍 FAIL
    )
    msgs: list[str] = []
    check_theme(tmp_path, msgs)
    fails = [m for m in msgs if m.startswith("FAIL")]
    assert sorted(m.split()[1] for m in fails) == ["muted", "term"]
    assert not any("paperInk" in m for m in fails)
    assert not any("paperline" in m for m in fails)
    assert not any("terminalBg" in m for m in fails)


def test_tail_row_has_fade_ignores_trailing_prose(tmp_path):
    """渐黑行距文件末尾有散文节时（EP1/EP2 真实形态），豁免仍须命中。"""
    board = tmp_path / "storyboard.md"
    board.write_text(
        "| 6-F2 三条曲线 | p6-13c..13d | … | 三线描画 |\n"
        "| 6-G 原文卡 | p6-14..15 | …；渐黑 | 卡片停留 + 渐黑 |\n"
        "\n## 字幕规范\n\n- 单行字幕。\n\n## 实现映射\n\n每幕一个组件。\n",
        encoding="utf-8",
    )
    assert tail_row_has_fade(board)


def test_tail_row_has_fade_false_without_marker(tmp_path):
    board = tmp_path / "storyboard.md"
    board.write_text("| 6-G 原文卡 | p6-14..15 | … | 卡片停留 |\n", encoding="utf-8")
    assert not tail_row_has_fade(board)
    assert not tail_row_has_fade(tmp_path / "absent.md")  # 缺文件不炸、不豁免


def test_tail_row_fade_ignores_visual_lock_column(tmp_path):
    board = tmp_path / "storyboard.md"
    board.write_text(
        "| 6-G 原文卡 | p6-14..15 | … | 卡片停留 | 禁止：提前渐黑 |\n",
        encoding="utf-8",
    )
    assert not tail_row_has_fade(board)


def test_beat_heads_explicit_zero_fails_at_argparse_gate(monkeypatch, capsys):
    """显式 --beat-heads 0 必须参数闸硬失败：gate 用 is not None 后，0 若放行
    会被下游 truthy 消费吞成静默零抽帧 + 绿色体检（merge-base 上是硬错误）。"""
    monkeypatch.setattr(
        sys,
        "argv",
        ["qa_frames.py", "--beat-heads", "0", "draft.mp4"],
    )

    with pytest.raises(SystemExit) as exc:
        qa_frames.main()

    assert exc.value.code == 2
    assert "≥ 1" in capsys.readouterr().err


def test_fade_exempt_last_requires_final_sentence_window():
    """渐黑豁免按帧位判定：check_frames 只豁免列表末位，自定义请求不覆盖片尾时
    末位是普通边界帧，按位次豁免会把真实黑帧吞成绿色体检（I-041 评审加固）。"""
    tl = {"p0-01": (0.0, 1.0), "p1-01": (5.0, 1.0)}
    early = [("p0-02-t6-after", 1.2)]
    assert not qa_frames._fade_exempt_last(True, early, tl, 30, 0.0)
    tail = [("p1-01-t30-after", 6.0)]
    assert qa_frames._fade_exempt_last(True, tail, tl, 30, 0.0)
    loop_tail = [("p1-01-l-tail1", 179 / 30)]
    assert qa_frames._fade_exempt_last(True, loop_tail, tl, 30, 0.0)
    assert not qa_frames._fade_exempt_last(False, tail, tl, 30, 0.0)


def declared_action(script: str, flag: str) -> str | None:
    """→ 源码里 `add_argument("<flag>", …)` 声明的 action 字面量（无则 None）。

    parser 建在 `main()` 内、拿不到对象，判据只能落在源码上；用 AST 而非字符串
    匹配，是因为 ruff format 会改换行、正则必漂。找不到该 flag 直接炸——「检测器
    自己失效」必须是硬失败，不能退化成静默放行（此前那版 `hasattr(build_parser)`
    守卫恒为假、断言从不执行，等于没有门）。
    """
    import ast

    src = (Path(__file__).resolve().parents[1] / "scripts" / script).read_text(
        encoding="utf-8"
    )
    for node in ast.walk(ast.parse(src)):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "add_argument"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == flag
        ):
            for kw in node.keywords:
                if kw.arg == "action" and isinstance(kw.value, ast.Constant):
                    return kw.value.value
            return None
    raise AssertionError(f"{script} 里找不到 {flag} 的 add_argument——检测器该更新了")


def test_scene_selector_accumulates_multiple_scenes():
    """`--scene` 可重复传，且**不静默丢弃**先传的幕。

    回归：原先是单值 store，`--scene P0 --scene P6` 只查末幕却照样打
    `FAIL 0`——输出与「全幕通过」不可区分（EP2 交付前实际踩过）。
    """
    import argparse

    parser = argparse.ArgumentParser()
    # 与 qa_frames.main 的声明保持一致（此处只测选择器语义，不跑抽帧）
    parser.add_argument("--scene", action="append", metavar="Pn")
    args = parser.parse_args(["--scene", "P0", "--scene", "P6"])
    assert args.scene == ["P0", "P6"], "重复传 --scene 必须累积而非覆盖"

    # 真实声明面也必须是 append（防有人改回 store），两端各查一次：抽帧工具本体，
    # 与 pipeline.py 的转发面（后者若退回单值，多幕会在编排器这一层就被丢掉）
    assert declared_action("qa_frames.py", "--scene") == "append"
    assert declared_action("pipeline.py", "--scene") == "append"


def test_multi_scene_sampling_is_per_scene(tmp_path):
    """多幕抽样按**各幕自身**句数定步长，句少的幕不会被整幕跳过。

    若用合并后的总数算步长，短幕（如 2 句）在长幕（如 30 句）面前会被
    `[::N]` 直接跨过——又一次静默漏检。直调 qa_frames._select_ids，
    不在测试里复刻选择逻辑（第二事实源会与实现漂移）。
    """
    from types import SimpleNamespace

    # 模拟 timeline：P0 三句、P6 两句
    tl = {f"p0-{i:02d}": (float(i), 1.0) for i in range(1, 4)}
    tl |= {f"p6-{i:02d}": (float(10 + i), 1.0) for i in range(1, 3)}
    ids = qa_frames._select_ids(
        SimpleNamespace(scene=["P0", "P6"], last_n=None, ids=[]), tl
    )
    assert [i for i in ids if i.startswith("p0-")], "P0 必须有帧被抽到"
    assert [i for i in ids if i.startswith("p6-")], "P6 必须有帧被抽到"
    assert len(ids) == 5


# ── beat 头部采样 + A/B 帧差（纯函数） ────────────────────────────────────


def test_beat_head_samples_covers_every_beat_head():
    """每 beat 首句起点连抽 N 帧，帧号 = start*fps + i（与句中点采样互补的盲区面）。"""

    beats = [
        ("0-A", "p0-01", "p0-02", "p0-01..02"),
        ("0-B", "p0-03", "p0-04", "p0-03..04"),
        ("1-A", "p1-01", "p1-03", "p1-01..03"),
    ]
    tl = {
        "p0-01": (0.6, 3.0),
        "p0-02": (3.6, 3.0),
        "p0-03": (6.6, 3.0),
        "p0-04": (9.6, 3.0),
        "p1-01": (12.6, 4.0),
    }
    got = beat_head_samples(beats, tl, fps=30, n=3)
    names = [n for n, _ in got]
    assert names == [
        "0-A-h0",
        "0-A-h1",
        "0-A-h2",
        "0-B-h0",
        "0-B-h1",
        "0-B-h2",
        "1-A-h0",
        "1-A-h1",
        "1-A-h2",
    ]
    # 第一帧恰在 beat 起点（0.6s），其后按 1/fps 递增
    assert got[0][1] == 0.6
    assert abs(got[1][1] - (0.6 + 1 / 30)) < 1e-9
    assert abs(got[6][1] - 12.6) < 1e-9


def test_beat_head_samples_scene_filter_and_stale_beats():
    beats = [("0-A", "p0-01", "p0-02", ""), ("4-A", "p4-01", "p4-02", "")]
    tl = {"p0-01": (0.6, 3.0), "p4-01": (99.0, 3.0)}
    only4 = beat_head_samples(beats, tl, fps=30, n=1, scene_filter=["P4"])
    assert [n for n, _ in only4] == ["4-A-h0"]
    # 区间首句不在 manifest（分镜陈旧）→ 该 beat 整体跳过，不静默错位
    stale = beat_head_samples([("2-A", "p2-99", "p2-99", "")], tl, fps=30, n=2)
    assert stale == []


def test_frame_diff_quantifies_and_localizes(tmp_path):
    same = tmp_path / "same.png"
    make_png(same, "subtitle")  # make_png 返回 None，路径自持
    d = frame_diff(same, same)
    assert d["frac"] == 0.0 and d["bbox"] is None

    # 右下角一块 40×40 的差异：frac ≈ 1600/总像素，bbox 指向差异区
    img = Image.open(same).convert("RGB")
    arr = np.array(img)
    arr[-40:, -40:] = [255, 255, 255]
    other = tmp_path / "other.png"
    Image.fromarray(arr).save(other)
    d = frame_diff(same, other)
    assert 0 < d["frac"] < 0.05
    x0, y0, x1, y1 = d["bbox"]
    assert x1 - x0 < 45 and y1 - y0 < 45  # bbox 紧贴差异块而非全图


def test_compare_keeps_first_positional_id(project, monkeypatch):
    extracted: list[str] = []

    def fake_extract(_ffmpeg, _video, _cwd, _ts, dst):
        extracted.append(dst.name)

    monkeypatch.setattr(qa_frames, "extract_frame", fake_extract)
    monkeypatch.setattr(
        qa_frames,
        "frame_diff",
        lambda _a, _b: {"mean": 0.0, "frac": 0.0, "bbox": None},
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "--compare",
            "baseline.mp4",
            "draft.mp4",
            "p0-01",
            "p0-02",
        ],
    )

    qa_frames.main()

    assert extracted == [
        "p0-01.a.png",
        "p0-01.b.png",
        "p0-02.a.png",
        "p0-02.b.png",
    ]


@pytest.mark.parametrize(
    "selection",
    [["zz-99"], ["zz-98", "zz-99"], ["--scene", "P99"]],
    ids=["句id不认识", "几个都不认识", "没有这一幕"],
)
@pytest.mark.parametrize("check", [["--check"], []], ids=["带check", "不带check"])
def test_default_qa_fails_when_no_frame_was_extracted(
    project, monkeypatch, capsys, selection, check
):
    """I-163：一帧没抽到时曾照打「自动体检 · FAIL 0」并退出 0，句 id 打错一位就等于
    整集没查。现在报错退出，并列出本集有哪些幕。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_content())
    monkeypatch.setattr(
        sys,
        "argv",
        ["qa_frames.py", "--project", str(project), "draft.mp4", *selection, *check],
    )
    with pytest.raises(SystemExit) as exc:
        qa_frames.main()
    out, err = capsys.readouterr()
    assert exc.value.code not in (0, None)
    assert "自动体检" not in out and "一帧都没抽到" in err and "P0、P1" in err


def test_default_qa_keeps_going_when_some_ids_are_unknown(project, monkeypatch, capsys):
    """I-163 的边界：点的几句里有一句抽得到，就照常体检那一句，其余点名跳过。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_content())
    monkeypatch.setattr(
        sys,
        "argv",
        ["qa_frames.py", "--project", str(project), "draft.mp4"]
        + ["p0-01", "zz-99", "--check"],
    )
    with pytest.raises(SystemExit) as exc:
        qa_frames.main()
    out = capsys.readouterr().out
    assert exc.value.code == 0
    assert "跳过未知句 id: zz-99" in out and ">> 自动体检 · FAIL 0" in out


@pytest.mark.parametrize(
    "mode",
    [
        ["draft.mp4", "--beat-heads", "1", "--scene", "P99"],
        ["--compare", "baseline.mp4", "draft.mp4", "--scene", "P99"],
    ],
)
def test_qa_modes_fail_when_selection_is_empty(project, monkeypatch, mode):
    monkeypatch.setattr(
        sys,
        "argv",
        ["qa_frames.py", "--project", str(project), *mode],
    )

    with pytest.raises(SystemExit) as exc:
        qa_frames.main()

    assert exc.value.code != 0


# ── 纯底色段（I-020）：跨帧时序判据 ────────────────────────────────────


def test_blank_scene_run_fails(tmp_path):
    """I-020 回归：整幕仅字幕无画面（内容区无内容像素）持续 ≥ 阈值 → FAIL。

    上游形态（五集系列 ep4）：场景分片代理在文件头声称另一半场由另一文件承担
    而该文件不存在，52.8s/55.5s 两段纯黑+字幕——帧均值被字幕带抬高（黑帧门放行）、
    相邻帧字幕文本不同（冻帧门放行），帧内判据全数失明，只能跨帧看时长。
    """
    out = tmp_path / "frames"
    out.mkdir()
    # 时间轴带一个未抽帧的 p5 尾幕：末幕豁免按**全集时间轴**的最后一幕判定，
    # 被测的 p4 必须不是末幕（真实事故形态：p4 空段、p5 片尾正常渐黑）。
    tl = {f"p4-{i:02d}": (float(i) * 10, 10.0) for i in range(1, 5)}  # 整幕 40s
    tl["p5-01"] = (40.0, 10.0)
    for n in ("p4-01", "p4-02", "p4-03", "p4-04"):
        make_png(out / f"{n}.png", "subtitle")  # 底色 + 字幕条 = 事故帧形态
    msgs: list[str] = []
    check_frames(
        out, [k for k in tl if k.startswith("p4-")], 1.0, False, msgs, timeline=tl
    )
    assert any(m.startswith("FAIL") and "纯底色段" in m for m in msgs), msgs


def test_blank_run_clean_frames_stay_clean(tmp_path):
    """已知干净帧零报警（ISSUE-167 上架纪律）：有内容的段过、短于阈值的暗段过、
    末幕（片尾渐黑合法形态）豁免——三条正控同测，防判据上架即刷假报。"""
    out = tmp_path / "frames"
    out.mkdir()
    tl = {
        "p1-01": (0.0, 3.0),  # 单句 3s 空段 < 8s：幕间淡出的合法瞬态形态
        "p1-02": (3.0, 8.0),  # 有内容
        "p6-01": (11.0, 30.0),  # 末幕 30s 全黑（渐黑收尾）——末幕豁免
    }
    make_png(out / "p1-01.png", "subtitle")
    make_png(out / "p1-02.png", "content")
    Image.fromarray(np.zeros((1080, 1920), dtype=np.uint8)).save(out / "p6-01.png")
    msgs: list[str] = []
    check_frames(out, list(tl), 1.0, True, msgs, timeline=tl)
    assert not any("纯底色段" in m for m in msgs), msgs


def test_blank_run_threshold_is_configurable(tmp_path):
    """阈值可配（SCHEMA 默认 8s；显式传参/ toml 覆写路径；0 = 关门）。"""
    out = tmp_path / "frames"
    out.mkdir()
    tl = {"p2-01": (0.0, 5.0), "p3-01": (5.0, 10.0)}  # p3 尾幕不抽帧
    ids = ["p2-01"]
    make_png(out / "p2-01.png", "subtitle")
    msgs: list[str] = []
    check_frames(out, ids, 1.0, False, msgs, timeline=tl, max_dark_sec=2.0)
    assert any("纯底色段" in m for m in msgs), msgs  # 5s ≥ 2s
    msgs = []
    check_frames(out, ids, 1.0, False, msgs, timeline=tl, max_dark_sec=0)
    assert not any("纯底色段" in m for m in msgs), msgs  # 0 = 关闭
    # 不传 timeline（--beat-heads 形态）判据自然不参与
    msgs = []
    check_frames(out, ids, 1.0, False, msgs, max_dark_sec=2.0)
    assert not any("纯底色段" in m for m in msgs), msgs


def test_blank_run_does_not_join_across_scenes(tmp_path):
    """run 不跨幕：幕两侧短暗段（SceneFade 淡出/淡入尾）不得拼接成假空段。"""
    out = tmp_path / "frames"
    out.mkdir()
    tl = {
        "p1-01": (0.0, 4.0),  # P1 末 4s 暗
        "p2-01": (4.0, 4.0),  # P2 首 4s 暗——跨幕合计 8s 也不许 FAIL
        "p3-01": (8.0, 4.0),  # p3 尾幕不抽帧（p2 不因末幕豁免逃过判定）
    }
    for n in ("p1-01", "p2-01"):
        make_png(out / f"{n}.png", "subtitle")
    msgs: list[str] = []
    check_frames(out, ["p1-01", "p2-01"], 1.0, False, msgs, timeline=tl)
    assert not any("纯底色段" in m for m in msgs), msgs


@pytest.mark.parametrize(
    ("toml_body", "must_mention"),
    [
        ('[qa]\nmax_dark_sec = "8"\n', "类型应为 float"),
        ("[qa]\nmax_dark_sec = -1\n", "应 ≥ 0"),
    ],
)
def test_check_rejects_invalid_qa_config_loudly(
    project, monkeypatch, toml_body, must_mention
):
    """带病 [qa] 拒跑（I-020 评审加固）：validate FAIL 不许被静默丢弃。

    修复前的两种病理形态：字符串值在阈值比较处 ``threshold <= 0`` 裸
    TypeError traceback；负值借「0=关闭」分支**无声关门假绿**（exit 0，上游
    ep4 型 52.8s 空段照旧放行）——独立直调 --check 正是 09 ⑨ 必做路径。
    """
    (project / "pipeline.toml").write_text(toml_body, encoding="utf-8")
    monkeypatch.setattr(qa_frames, "extract_frame", lambda *a, **k: None)
    monkeypatch.setattr(
        "sys.argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "draft.mp4",
            "--last-n",
            "1",
            "--check",
        ],
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    # sys.exit(str) → code 即文案：点名病键与病因，而非笼统拒绝或裸 traceback
    assert isinstance(e.value.code, str), e.value.code
    assert "qa.max_dark_sec" in e.value.code and must_mention in e.value.code


# ── main 路径特征化（C9 拆分前置护栏：两个无需视频面 + 三条 --check 的输出合同） ──


def _mock_extract_solid(color: int):
    """extract_frame 替身：向 dst 写纯色 1080p PNG（黑帧/普通帧两态可用）。"""

    def fake_extract(_ffmpeg, _video, _cwd, _ts, dst, precise=False):
        arr = np.full((1080, 1920), color, dtype=np.uint8)
        dst.write_bytes(b"")
        Image.fromarray(arr).save(dst)

    return fake_extract


def _mock_extract_content():
    """extract_frame 替身：底色 + 字幕条 + 内容区亮块（句中点采样的全绿帧形态，
    字幕带内有文字亮度像素，不触发字幕缺失 WARN）。"""

    def fake_extract(_ffmpeg, _video, _cwd, _ts, dst, precise=False):
        arr = np.full((1080, 1920), 17, dtype=np.uint8)
        arr[1080 - 80 : 1080 - 20, (1920 - 600) // 2 : (1920 + 600) // 2] = 235
        arr[360:560, (1920 - 500) // 2 : (1920 + 500) // 2] = 200
        dst.write_bytes(b"")
        Image.fromarray(arr).save(dst)

    return fake_extract


def test_stills_plan_golden_output(project, monkeypatch, capsys):
    """--stills-plan 无需视频面：逐镜中点 remotion still 命令（frame 号由实测时长
    × timing.json 决定；Fixture（预先构造的固定输入集）只有 manifest、没有 mp3，
    四句全部回落 manifest，输出全文即黄金合同）。"""
    monkeypatch.setattr(
        sys, "argv", ["qa_frames.py", "--project", str(project), "--stills-plan"]
    )
    qa_frames.main()
    assert capsys.readouterr().out == (
        ">> 抽帧计划 · fixture-video · 2 镜 · 实测 4/4 句（其余按 5 字/秒外推）\n"
        "    在 video/ 目录下执行（首帧含打包 ~100s，之后每帧 4–5s）：\n"
        "    ./node_modules/.bin/remotion still Main out/still-0-A.png --frame=69"
        " --scale=0.4   # 镜 0-A（p0-01..p0-02）\n"
        "    ./node_modules/.bin/remotion still Main out/still-1-A.png --frame=295"
        " --scale=0.4   # 镜 1-A（p1-01..p1-02）\n"
    )


def test_check_theme_golden_output(project, monkeypatch, capsys):
    """--check-theme 零依赖面：逐概念色 WCAG 行 + 汇总头，全文黄金合同、rc 0。"""
    monkeypatch.setattr(
        sys, "argv", ["qa_frames.py", "--project", str(project), "--check-theme"]
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    assert e.value.code == 0
    assert capsys.readouterr().out == (
        ">> 主题对比度 · 基准 bg #0E1116\n"
        "  ✅ text       #F2F5FA  对 bg 对比度 17.31:1\n"
        "  ✅ dim        #9AA7B8  对 bg 对比度 7.74:1\n"
        "  ✅ exp        #F5C542  对 bg 对比度 11.66:1\n"
        "  ✅ harness    #2DD4BF  对 bg 对比度 10.16:1\n"
        "  ✅ params     #B78CFF  对 bg 对比度 7.39:1\n"
        "  ✅ danger     #FF5C5C  对 bg 对比度 6.25:1\n"
        "  ✅ ok         #7ED321  对 bg 对比度 10.11:1\n"
        ">> --check-theme · FAIL 0\n"
    )


def test_transition_check_golden_output(project, monkeypatch, capsys):
    """--transition --check 全绿形态：5 个边界帧 + 汇总行，退出码 0。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_solid(17))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "draft.mp4",
            "--transition",
            "p0-01:3",
            "--check",
        ],
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    assert e.value.code == 0
    assert capsys.readouterr().out == (
        "p0-01-t3-before @ 0.57s -> out/frames/p0-01-t3-before.png\n"
        "p0-01-t3-start @ 0.60s -> out/frames/p0-01-t3-start.png\n"
        "p0-01-t3-mid @ 0.63s -> out/frames/p0-01-t3-mid.png\n"
        "p0-01-t3-end @ 0.67s -> out/frames/p0-01-t3-end.png\n"
        "p0-01-t3-after @ 0.70s -> out/frames/p0-01-t3-after.png\n"
        ">> 过渡/loop 抽帧体检 · FAIL 0 · WARN 0"
        "（仅检查黑帧与字幕安全区；morph/loop 连续性须人工验收）\n"
    )


def test_transition_check_black_frames_fail_exit_1(project, monkeypatch, capsys):
    """--transition --check 黑帧形态：五帧全黑 → FAIL 5，退出码 1（黑帧门）。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_solid(0))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "draft.mp4",
            "--transition",
            "p0-01:3",
            "--check",
        ],
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    assert e.value.code == 1
    out = capsys.readouterr().out
    assert ">> 过渡/loop 抽帧体检 · FAIL 5 · WARN 0" in out
    assert "（黑帧/渐黑过早）" in out


def test_beat_heads_check_golden_output(project, monkeypatch, capsys):
    """--beat-heads --check 全绿形态：beat 头帧抽帧行 + 汇总行（冻帧判定已关闭）。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_solid(17))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "draft.mp4",
            "--beat-heads",
            "1",
            "--scene",
            "P0",
            "--check",
        ],
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    assert e.value.code == 0
    assert capsys.readouterr().out == (
        "0-A-h0 @ 0.60s -> out/frames/0-A-h0.png\n"
        ">> beat 头部体检 · FAIL 0 · WARN 0（冻帧判定已关闭）\n"
    )


def test_default_check_golden_output(project, monkeypatch, capsys):
    """默认句中点采样 + --check 全绿形态：抽帧行 + `>> 自动体检` 汇总行。

    此路径 subtitle_check=True，帧须带字幕条（无字幕帧会 WARN 字幕缺失，
    见 test_subtitle_missing_warns_in_default_check）。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_content())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "draft.mp4",
            "--last-n",
            "1",
            "--check",
        ],
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    assert e.value.code == 0
    assert capsys.readouterr().out == (
        "p1-02 @ 13.07s -> out/frames/p1-02.png\n>> 自动体检 · FAIL 0 · WARN 0\n"
    )


def test_subtitle_missing_warns_in_default_check(project, monkeypatch, capsys):
    """默认路径的 subtitle_check=True 面：字幕带零文字亮度像素 → WARN（不影响退出码）。"""
    monkeypatch.setattr(qa_frames, "extract_frame", _mock_extract_solid(17))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "qa_frames.py",
            "--project",
            str(project),
            "draft.mp4",
            "--last-n",
            "1",
            "--check",
        ],
    )
    with pytest.raises(SystemExit) as e:
        qa_frames.main()
    assert e.value.code == 0
    out = capsys.readouterr().out
    assert "字幕缺失？" in out and ">> 自动体检 · FAIL 0 · WARN 1" in out


# ── I-121：--stills-plan 实测口径以盘上逐句 mp3 为准（references/09 ★节步骤 1） ──

_FOUR_MP3 = {"p0-01": 6.0, "p0-02": 6.0, "p1-01": 6.0, "p1-02": 6.0}


@functools.cache
def _mp3_sec(sec: float) -> bytes:
    """真 MP3 字节（soundfile 现场编码）：mutagen 读得出时长的 Fixture 文件，不用占字节的假文件。"""
    import soundfile as sf

    sr = 24000
    t = np.arange(int(sec * sr)) / sr
    buf = io.BytesIO()
    sf.write(
        buf, (0.2 * np.sin(2 * np.pi * 440 * t)).astype(np.float32), sr, format="MP3"
    )
    return buf.getvalue()


def _audio(project: Path, lang: str = "zh") -> Path:
    """该语言的逐句音频目录（zh 在 audio/，en 在 audio/en/）。"""
    return langs.audio_dir(project, lang)


def _put_mp3(project: Path, seconds: dict[str, float], lang: str = "zh") -> None:
    audio = _audio(project, lang)
    audio.mkdir(parents=True, exist_ok=True)
    for sid, sec in seconds.items():
        (audio / f"{sid}.mp3").write_bytes(_mp3_sec(sec))


def _drop_manifest_rows(project: Path, *drop: str, lang: str = "zh") -> None:
    p = langs.manifest(project, lang)
    rows = json.loads(p.read_text(encoding="utf-8"))
    p.write_text(
        json.dumps([r for r in rows if r["id"] not in drop], ensure_ascii=False),
        encoding="utf-8",
    )


def _rewrite_manifest_from_mp3(project: Path, lang: str = "zh") -> None:
    """manifest 改成与盘上 mp3 一致：tts 收尾写 manifest 的形态（同一个 mutagen 读数）。"""
    from mutagen.mp3 import MP3

    p = langs.manifest(project, lang)
    rows = json.loads(p.read_text(encoding="utf-8"))
    for r in rows:
        mp3 = _audio(project, lang) / f"{r['id']}.mp3"
        r["durationSec"] = round(MP3(str(mp3)).info.length, 3)
    p.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")


def _plan(project: Path, monkeypatch, capsys, *extra: str) -> str:
    """跑 --stills-plan，返回标准输出全文（命令行截到 --scale= 之前，只留句 id 与帧号）。"""
    monkeypatch.setattr(
        sys,
        "argv",
        ["qa_frames.py", "--project", str(project), "--stills-plan", *extra],
    )
    qa_frames.main()
    out = capsys.readouterr().out
    return "\n".join(
        line.split("--scale=")[0].rstrip() if "remotion still" in line else line
        for line in out.splitlines()
    )


def test_stills_plan_reads_stale_manifest_but_fresh_mp3(project, monkeypatch, capsys):
    """mp3 比 manifest 新（长跑中途，manifest 是上一版）：帧号按 mp3 实测排，不按旧时长。"""
    _put_mp3(project, _FOUR_MP3)
    out = _plan(project, monkeypatch, capsys)
    assert "--frame=113" in out and "--frame=520" in out, out
    assert "实测 4/4 句（mp3 4）" in out


def test_stills_plan_reads_mp3_when_manifest_missing(project, monkeypatch, capsys):
    """manifest 缺失而 mp3 已落盘：不再全句外推，并点名 remotion still 会拒渲。"""
    langs.manifest(project, "zh").unlink()
    _put_mp3(project, _FOUR_MP3)
    out = _plan(project, monkeypatch, capsys)
    assert "实测 4/4 句（mp3 4）" in out, out
    assert "--frame=113" in out and "--frame=520" in out, out
    assert "提示：manifest.json 不在，remotion still 会拒渲" in out


def test_stills_plan_names_manifest_fallback_sentences(project, monkeypatch, capsys):
    """长跑中途一半：已合成的句读 mp3，其余回落 manifest 并逐句点名。"""
    _put_mp3(project, {"p0-01": 6.0, "p0-02": 6.0})
    out = _plan(project, monkeypatch, capsys)
    assert "实测 4/4 句（mp3 2 · manifest 2）" in out, out
    assert "--frame=113" in out and "--frame=501" in out, out
    assert (
        "逐句 mp3 不全，这些句按 manifest 时长：p1-01（mp3 缺失）、p1-02（mp3 缺失）"
        in out
    ), out


def test_stills_plan_unreadable_mp3_falls_back_and_is_not_counted(
    project, monkeypatch, capsys
):
    """读不出时长的 mp3（零字节）：不计入 mp3 实测，回落 manifest 并点名原因；
    现稿 mp3 全部读不出时同样点名，不因没有一句读自 mp3 而静默。"""
    _put_mp3(project, {"p0-01": 6.0, "p0-02": 6.0, "p1-01": 6.0})
    (_audio(project) / "p1-02.mp3").write_bytes(b"")
    out = _plan(project, monkeypatch, capsys)
    assert "实测 4/4 句（mp3 3 · manifest 1）" in out, out
    assert "p1-02（读不出时长）" in out
    # 全部读不出：帧号回到 manifest 口径，点名行照打
    for sid in ("p0-01", "p0-02", "p1-01"):
        (_audio(project) / f"{sid}.mp3").write_bytes(b"")
    out = _plan(project, monkeypatch, capsys)
    assert "实测 4/4 句（其余按 5 字/秒外推）" in out, out
    assert "--frame=69" in out and "--frame=295" in out, out
    assert out.count("（读不出时长）") == 4, out


def test_stills_plan_extrapolates_when_neither_mp3_nor_manifest_row(
    project, monkeypatch, capsys
):
    """mp3 读不出且 manifest 也无该句：外推，并在表头与点名行里如实计数。"""
    _put_mp3(project, {"p0-01": 6.0, "p0-02": 6.0, "p1-01": 6.0})
    _drop_manifest_rows(project, "p1-02")
    (_audio(project) / "p1-02.mp3").write_bytes(b"\x00" * 4096)
    out = _plan(project, monkeypatch, capsys)
    assert "实测 3/4 句（mp3 3），其余 1 句按 5 字/秒外推" in out, out
    assert "--frame=113" in out and "--frame=520" in out, out
    assert "尚无音频、按语速外推的句：p1-02" in out


def test_stills_plan_en_reads_en_audio_dir(project, monkeypatch, capsys):
    """en 路径读 audio/en/ 下的 mp3，与 zh 目录互不串。"""
    en_items = [
        {"id": "p0-01", "scene": "P0", "text": "one two three four"},
        {"id": "p0-02", "scene": "P0", "text": "one two three four"},
        {"id": "p1-01", "scene": "P1", "text": "one two three four"},
        {"id": "p1-02", "scene": "P1", "text": "one two three four"},
    ]
    (project / "script" / "narration.en.json").write_text(
        json.dumps(en_items, ensure_ascii=False), encoding="utf-8"
    )
    _put_mp3(project, _FOUR_MP3, "en")
    # zh 目录里另放一份时长不同的 mp3：en 计划不得读它
    _put_mp3(project, {"p0-01": 1.0}, "zh")
    out = _plan(project, monkeypatch, capsys, "--lang", "en")
    assert "实测 4/4 句（mp3 4）" in out, out
    assert "--frame=113" in out and "--frame=520" in out, out


def test_stills_plan_ignores_leftover_mp3_of_removed_sentence(
    project, monkeypatch, capsys
):
    """历史残留 mp3（句 id 不在现稿）不算进度，与 tts_progress 同口径。"""
    _put_mp3(project, {**_FOUR_MP3, "p9-99": 1.0})
    out = _plan(project, monkeypatch, capsys)
    assert "实测 4/4 句（mp3 4）" in out, out
    assert "--frame=113" in out and "--frame=520" in out, out


def test_stills_plan_without_mutagen_exits_loudly_when_mp3_present(
    project, monkeypatch, capsys
):
    """有 mp3 却缺 mutagen：点名退出，不静默回落 manifest（回落即回到缺陷形态）。"""
    import builtins

    _put_mp3(project, {"p0-01": 6.0})
    real_import = builtins.__import__

    def no_mutagen(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "mutagen" or name.startswith("mutagen."):
            raise ModuleNotFoundError("No module named 'mutagen' (test)")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", no_mutagen)
    with pytest.raises(SystemExit) as e:
        qa_frames.stills_plan(project, None, "zh")
    msg = str(e.value.code)
    assert "--with mutagen" in msg and "p0-01" in msg, msg
    assert "抽帧计划" not in capsys.readouterr().out


def test_stills_plan_manifest_only_needs_no_mutagen(project, monkeypatch, capsys):
    """没有 mp3 就不触发导入：check_series.py 顶层 import 本模块，零依赖路径不能坏。

    屏蔽 mutagen（sys.modules 置 None，先自检挡得住导入）后按源文件再装一份
    qa_frames，模块顶层也在屏蔽下重跑；对只有 manifest 的工程跑 --stills-plan，
    输出与黄金合同 test_stills_plan_golden_output 的全文逐字相同（未屏蔽时的全文
    由那条黄金测试钉住，这里取它作对照）。"""
    monkeypatch.setattr(
        sys, "argv", ["qa_frames.py", "--project", str(project), "--stills-plan"]
    )
    qa_frames.main()
    plain = capsys.readouterr().out
    monkeypatch.setitem(sys.modules, "mutagen", None)
    with pytest.raises(ModuleNotFoundError):  # 对照：屏蔽挡得住导入
        importlib.import_module("mutagen")
    spec = importlib.util.spec_from_file_location(
        "qa_frames_blocked", qa_frames.__file__
    )
    fresh = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, fresh)
    # 模块顶层的 sys.path.insert 会重跑一次，换一份列表让收尾能还原
    monkeypatch.setattr(sys, "path", sys.path[:])
    spec.loader.exec_module(fresh)  # 顶层若 import mutagen，到这里就红
    fresh.main()
    assert capsys.readouterr().out == plain


def test_stills_plan_warns_when_mp3_disagrees_with_manifest(
    project, monkeypatch, capsys
):
    """mp3 与 manifest 时长不一致：多打一行说明（渲染侧仍按 manifest 排轴）；
    manifest 与 mp3 一致（tts 收尾后）时不打。"""
    _put_mp3(project, _FOUR_MP3)
    out = _plan(project, monkeypatch, capsys)
    assert "4 句的 mp3 时长与 manifest.json 不一致" in out, out
    assert (
        "按盘上 manifest 排轴，这里的帧号按盘上音频实测，mp3 缺失的句仍是估计值，"
        "以 tts 收尾重写 manifest 之后为准" in out
    ), out
    _rewrite_manifest_from_mp3(project)
    out = _plan(project, monkeypatch, capsys)
    assert "实测 4/4 句（mp3 4）" in out, out
    assert "--frame=113" in out and "--frame=520" in out, out
    assert "不一致" not in out and "拒渲" not in out, out
