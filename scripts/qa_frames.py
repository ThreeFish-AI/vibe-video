#!/usr/bin/env python3
"""按句 id 从渲染产物中抽帧 + 自动视觉体检——公共管线版本。

时序常数直读 <工程>/video/src/timing.json（单一事实源，与 timing.ts / captions.py
同源），镜像常量已删除——工程改节奏只动 timing.json，本脚本自动跟随。

抽帧选择器（三选一）：
    <video.mp4> <句id>…            指定句（句中点帧）
    <video.mp4> --scene P1         该幕抽样至多 ~8 帧
    <video.mp4> --last-n 6         末 N 句——直指「末句短于 beat → 渐黑提前 → 长黑尾」
                                   上线 bug 的抽样盲区（尾幕必查）
    <video.mp4> --beat-heads N [--scene P4]
                                   每 beat 头部连抽 N 帧（0..N-1）——ISSUE-170 的机械
                                   补盲：句中点采样结构性错过亚秒入场瞬态。可与 --scene
                                   组合过滤幕。此模式 --check 关闭冻帧判定（静止 beat
                                   的头帧指纹相同是合法态）
A/B 对拍（有帧时 advisory；零匹配帧硬失败，供重制/重构回归归因）：
    --compare A.mp4 B.mp4 --scene P4|<句id>…
                                   同帧号抽 A/B 两版逐帧差异（meanΔ / 差异像素占比 /
                                   变化区域 bbox），按占比降序——「不外溢的意图变更」
                                   之外的一切差异都应被归因后再接受

自动体检（--check，惰性依赖 pillow+numpy）：
    黑帧/早渐黑    帧平均相对亮度 < 0.02 → FAIL（仅末 beat 且分镜末行前 4 列写「渐黑」时豁免）
    字幕区侵入     字幕框**上方**的安全带（y∈[H-160, H-132)）内出现宽度 ≥24px 的亮块
                   → WARN（对应 references/08 渲染缺陷清单第 2 条「角标 bottom ≥ 150」）
    冻帧           同幕相邻采样帧 16×16 灰度均值哈希 Hamming 距离 0 → 像素级复核
                   （frame_diff，JND=12）两帧仍全同才 WARN（beat 窗口错位/未覆盖
                   句区间渲染空白）；复核有实差降 INFO——静持幕跨句/仅字幕换字形态
                   指纹必碰撞而时间在走（烧录字幕推进即证据，I-085）；实差仅落
                   字幕带（bbox 在底部 SUBTITLE_BAND_PX 带内、装置区零差）= 装置
                   区冻结而时间仅在字幕层走，beat 错位嫌疑恢复 WARN（I-088——
                   只收严不放宽：全同仍 WARN、实差涉及装置区仍 INFO）
    字幕缺失       字幕带内无任何像素达文字亮度 → WARN（单句字幕渲染失败）
    纯底色段       画面内容区（顶部安全带 y<56 之下、字幕带之上）无内容像素持续
                   ≥ qa.max_dark_sec 秒（默认 8s，toml 可覆写；末幕豁免防片尾渐黑）
                   → FAIL——跨帧时序判据（I-020）：场景组件整段渲染为空（仅字幕
                   无画面）时帧均值被字幕带抬高、相邻帧字幕不同指纹也不同，帧内
                   判据全数放行；须句中点采样形态（--beat-heads 头帧落在淡入瞬态，不查）

主题对比度（--check-theme，零依赖、不需要视频）：
    解析 video/src/design/theme.ts 的 #RRGGBB，按 WCAG 2.x 相对亮度对比
    theme.bg；概念色 < 4.5:1 → FAIL（此前只能肉眼估，见 references/08 清单）。
    容器/描边与表面绑定色（bg 基准 / panel 系 / *Deep / paper* / terminal*）豁免——
    门只查「概念色 on bg」可读性，表面槽语义上不落页面 bg（I-073）。

抽帧计划（--stills-plan，不需要视频；有逐句 mp3 时读时长要 mutagen）：
    TTS 长跑中途的分幕复检排期器（references/09 ★节步骤 1–3 的机械化）：逐句 mp3
    实测（缺失或读不出时长的句回落 manifest）+ narration.json + storyboard beats，
    混合时间轴（timeline.blend）后按每镜中点帧号，逐行打印 `remotion still` 命令，
    无需先有 draft.mp4（`still` 直接渲帧，首帧打包 ~100s、后续 4–5s/帧）。
    `still` 仍按盘上 manifest 排轴：帧号按盘上音频实测，mp3 缺失的句仍是估计值，
    以 tts 收尾重写 manifest 之后为准；manifest.json 不在时拒渲。

用法：uv run --no-project [--with pillow --with numpy] $T/scripts/qa_frames.py \
          --project $P [--lang zh|en] <video.mp4> [--scene P2|--last-n 6|句id…] [--check]
     uv run --no-project $T/scripts/qa_frames.py --project $P --check-theme
     uv run --no-project --with mutagen $T/scripts/qa_frames.py --project $P \
          --stills-plan [--chars-per-sec 5]
输出：抽帧 <工程>/out/frames[.en]/{句id}.png；体检结果打屏，FAIL 使退出码非零。
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import engines  # noqa: E402
import langs  # noqa: E402
from storyboard import (  # noqa: E402 - 分镜行文法唯一实现；第二解析器即 split-brain
    parse_storyboard,
)
from timeline import blend, compute, js_round, load_constants  # noqa: E402

#: theme.ts 中颜色令牌（'#RRGGBB' 字面量）；bg 单独作为对比基准
THEME_COLOR_RE = re.compile(
    r"^\s{2}(?P<key>\w+):\s*'(?P<val>#[0-9A-Fa-f]{6})'", re.MULTILINE
)
#: HyperFrames 集 theme.css 的颜色令牌（`--panel-border: #2A3242;`）；注释掉的行不命中
THEME_CSS_COLOR_RE = re.compile(
    r"^\s*--(?P<key>[a-z][a-z0-9-]*):\s*(?P<val>#[0-9A-Fa-f]{6})\s*;", re.MULTILINE
)


def theme_path(root: Path) -> Path:
    """本集主题令牌文件：按引擎事实表取（Remotion theme.ts，HyperFrames theme.css），不看哪份文件在场。"""
    return root / engines.spec(root).theme


def theme_colors(path: Path) -> dict[str, str]:
    """→ {令牌名: '#RRGGBB'}。CSS 变量名转驼峰（--panel-border → panelBorder），与 theme.ts 同名比对。"""
    src = path.read_text(encoding="utf-8")
    if path.suffix == ".css":
        return {
            re.sub(
                r"-([a-z0-9])", lambda m: m.group(1).upper(), m.group("key")
            ): m.group("val")
            for m in THEME_CSS_COLOR_RE.finditer(src)
        }
    return {m.group("key"): m.group("val") for m in THEME_COLOR_RE.finditer(src)}


def resolve_timeline(
    root: Path, lang: str = langs.PRIMARY
) -> dict[str, tuple[float, float]]:
    """读 manifest + timing.json，返回 {句id: (startSec, spanSec)}。"""
    manifest = langs.manifest(root, lang)
    if not manifest.is_file():
        sys.exit(
            f"{manifest.relative_to(root)} 不存在"
            f" —— 先运行 scripts/tts.py --narration-lang {lang} 合成配音"
        )
    items = json.loads(manifest.read_text(encoding="utf-8"))
    c = load_constants(root)
    return {r["id"]: (r["startSec"], r["spanSec"]) for r in compute(items, c)}


def length_fn_for(lang: str):
    """外推的长度口径（timeline.blend 的 length_fn 接线）：zh 用缺省 len（字符，
    既有黄金行为——blend 缺省即 len，等价不传）；非主语言用 langs.length（词）。"""
    return len if lang == langs.PRIMARY else (lambda text: langs.length(text, lang))


#: --stills-plan 未显式给 --chars-per-sec 时按语言取注册表起步值（语言相关
#: 常数住在 langs.LangSpec.stills_rate，消费者内联属 I-004 明令禁止的形态）。
_DEF_CHARS_PER_SEC = {lang: spec.stills_rate for lang, spec in langs.LANGS.items()}


def _mp3_seconds(path: Path) -> float | None:
    """盘上 mp3 的实测时长（秒）；零字节、非 MP3 这类读不出的文件返回 None。

    截断的半截文件 mutagen 照常报数（VBR 报全长、CBR 报短），识别不了。mutagen
    惰性导入：本模块顶层不得有重依赖（check_series / pipeline 顶层 import 本模块），
    只有盘上确有现稿 mp3 才需要它。缺它时点名退出而不回落 manifest：回落即回到
    缺陷形态（表头照写「实测」，帧号却按上一版排）。
    """
    try:
        import mutagen
        from mutagen.mp3 import MP3
    except ModuleNotFoundError:
        sys.exit(
            f"{path.name} 在但读不了时长：缺少 mutagen，请以"
            " uv run --no-project --with mutagen 执行"
            "（不回落 manifest：长跑中途它是上一版，帧号会按旧时长排）"
        )
    try:
        return MP3(str(path)).info.length
    except (mutagen.MutagenError, OSError, EOFError):
        return None


def measured_from_mp3(
    items: list[dict], by_manifest: dict[str, float], root: Path, lang: str
) -> tuple[dict[str, float], list[tuple[str, str]], bool]:
    """逐句读盘上 mp3 的实测时长，缺失或读不出的句回落 manifest 同句时长。

    → (measured, from_manifest, mp3_on_disk)：measured 是 `{句 id: 时长}`；回落了
    manifest 的句以 (句 id, 原因) 记进 from_manifest；manifest 也没有的句不进
    measured，交给 blend 外推。mp3_on_disk 说现稿是否有 mp3 落盘，读没读得出都算。

    实测口径以盘上音频为准（references/09 ★节步骤 1）：mp3 逐句落盘，manifest 只在
    tts 收尾写一次，长跑中途它是上一版甚至不在。只认现稿句 id，历史残留 mp3 不算；
    时长保留三位小数，与 tts 写 manifest 同口径（同一个 mutagen `info.length`）。
    """
    audio = langs.audio_dir(root, lang)
    measured: dict[str, float] = {}
    from_manifest: list[tuple[str, str]] = []
    mp3_on_disk = False
    for item in items:
        sid = item["id"]
        path = audio / f"{sid}.mp3"
        if not path.is_file():
            why = "mp3 缺失"
        else:
            mp3_on_disk = True
            seconds = _mp3_seconds(path)
            if seconds is not None:
                measured[sid] = round(seconds, 3)
                continue
            why = "读不出时长"
        if sid in by_manifest:  # 兜底：同句的 manifest 时长（上一轮收尾的读数）
            measured[sid] = by_manifest[sid]
            from_manifest.append((sid, why))
    return measured, from_manifest, mp3_on_disk


def stills_plan(root: Path, chars_per_sec: float | None, lang: str) -> None:
    """按分镜每镜中点打印 `remotion still` 命令行（混合时间轴：逐句 mp3 实测，缺失回落 manifest）。

    分镜解析复用 storyboard 模块的行文法唯一实现——两个消费者读同一个
    storyboard.md，解析规则分叉即 split-brain。
    """
    if not engines.spec(root).stills:
        sys.exit(
            f"{engines.engine_of(root)} 集没有逐帧 still 渲染，--stills-plan 不适用：先"
            " `pipeline.py render` 草渲（HF 草渲即 1080p），再"
            " `pipeline.py qa --video out/draft.mp4 --scene <幕> --check` 分幕复检"
            "（references/08b-hyperframes-implementation.md 第五章）"
        )
    board = root / "script" / "storyboard.md"
    if not board.is_file():
        sys.exit(f"storyboard.md 不存在: {board} —— 分镜复检的前置是分镜本身")
    beats = parse_storyboard(board)
    if not beats:
        sys.exit(f"未能从 {board} 解析出任何 beat 行（格式变化？）")

    # 显式 --chars-per-sec 恒优先；未给时按语言取起步值（en 未标定，仅量级参考）
    explicit = chars_per_sec is not None
    rate = chars_per_sec if explicit else _DEF_CHARS_PER_SEC[lang]
    manifest = langs.manifest(root, lang)
    narration = langs.narration_json(root, lang)
    # 实测口径以盘上逐句 mp3 为准：mp3 逐句落盘，manifest 只在 tts 收尾写一次，
    # 长跑中途它是上一版甚至不在。缺失或读不出时长的句回落 manifest，再缺才按
    # 语速外推（blend 的 length_fn 按语言取口径）。
    m_items = (
        json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else []
    )
    by_manifest = {i["id"]: i["durationSec"] for i in m_items}
    items = json.loads(narration.read_text(encoding="utf-8"))
    measured, from_manifest, mp3_on_disk = measured_from_mp3(
        items, by_manifest, root, lang
    )
    rows = compute(
        blend(items, measured, rate, length_fn_for(lang)), load_constants(root)
    )
    by_id = {r["id"]: r for r in rows}
    ids = [r["id"] for r in rows]

    unit = langs.LANGS[lang].unit
    note = "" if explicit or lang == langs.PRIMARY else "，未标定仅量级参考"
    props = "" if lang == langs.PRIMARY else f' --props \'{{"lang":"{lang}"}}\''
    n_mp3 = len(measured) - len(from_manifest)
    if n_mp3 == 0:  # 没有一句读自 mp3：表头沿用只有 manifest 时的原样
        head = f"实测 {len(measured)}/{len(items)} 句（其余按 {rate:g} {unit}/秒外推{note}）"
    else:
        rest = len(items) - len(measured)
        head = f"实测 {len(measured)}/{len(items)} 句（mp3 {n_mp3}"
        if from_manifest:
            head += f" · manifest {len(from_manifest)}"
        head += "）"
        if rest:
            head += f"，其余 {rest} 句按 {rate:g} {unit}/秒外推{note}"
    print(
        f">> 抽帧计划 · {root.name} · {len(beats)} 镜 · {head}\n"
        f"    在 video/ 目录下执行（首帧含打包 ~100s，之后每帧 4–5s）："
    )
    # 只有 manifest、没有 mp3 时没有可点名的回落句，这一行不打；表头与这一行沿用
    # 原样，其余提示行各有各的条件
    if from_manifest and mp3_on_disk:
        named = "、".join(f"{sid}（{why}）" for sid, why in from_manifest)
        print(f"    逐句 mp3 不全，这些句按 manifest 时长：{named}")
    missing = [i["id"] for i in items if i["id"] not in measured]
    if missing:
        print(f"    尚无音频、按语速外推的句：{' '.join(missing)}")
    fell_back = {sid for sid, _ in from_manifest}
    # 读自 mp3 的句里与 manifest 对不上的（manifest 无该行也算）：排期与渲染不同轴
    drifted = [
        sid
        for sid, dur in measured.items()
        if sid not in fell_back and by_manifest.get(sid) != dur
    ]
    if not manifest.is_file():
        print(
            "    提示：manifest.json 不在，remotion still 会拒渲，tts 收尾写出后才可执行"
        )
    elif drifted:
        print(
            f"    提示：{len(drifted)} 句的 mp3 时长与 manifest.json 不一致：渲染侧"
            "（remotion still）按盘上 manifest 排轴，这里的帧号按盘上音频实测，"
            "mp3 缺失的句仍是估计值，以 tts 收尾重写 manifest 之后为准"
        )
    for beat_id, left, right, _cell in beats:
        if left not in by_id or right not in by_id:
            print(
                f"    # 镜 {beat_id}：句区间 {left}..{right} 不在 narration{langs.suffix(lang)}.json，跳过"
            )
            continue
        a, b = ids.index(left), ids.index(right)
        mid = rows[(a + b) // 2]  # 镜中点：区间内句的时长加权中位近似——取中段句中点
        frame = mid["fromFrame"] + mid["durationInFrames"] // 2
        out = f"out/still-{beat_id}.png"
        print(
            f"    ./node_modules/.bin/remotion still Main {out} "
            f"--frame={frame} --scale=0.4{props}   # 镜 {beat_id}（{left}..{right}）"
        )


def beat_head_samples(
    beats: list[tuple[str, str, str, str]],
    tl: dict[str, tuple[float, float]],
    fps: int,
    n: int,
    offset: float = 0.0,
    scene_filter: list[str] | None = None,
) -> list[tuple[str, float]]:
    """每 beat 头部连抽 N 帧的 (帧名, 时间戳)。beat 起点 = 其首句 start。

    纯函数（tests/test_qa_checks 对拍黄金帧号）。scene_filter 形如 ['P4']：按
    镜号数字前缀过滤（0-A → P0）。区间首句不在 manifest 时跳过该 beat（分镜陈旧）。
    """
    samples: list[tuple[str, float]] = []
    for beat_id, left, _right, _cell in beats:
        if scene_filter and beat_id.split("-")[0] not in {
            sf.upper().lstrip("P") for sf in scene_filter
        }:
            continue
        if left not in tl:
            continue
        start = tl[left][0]
        for i in range(max(1, n)):
            samples.append((f"{beat_id}-h{i}", start + i / fps - offset))
    return samples


def _scene_key(sentence_id: str) -> str:
    return sentence_id.rsplit("-", 1)[0].lower()


def _source_frame(timestamp: float, fps: int) -> int:
    # 帧号与 Remotion 帧栅格逐位一致的不变量收敛在 js_round（JS Math.round 语义），
    # 抽帧坐标属同一契约面，不另写一份 floor(x+0.5)。
    return js_round(timestamp * fps)


def _timeline_end_frame_with_tail(
    tl: dict[str, tuple[float, float]], fps: int, tail_frames: int
) -> int:
    return max(
        (_source_frame(start + span, fps) for start, span in tl.values()),
        default=0,
    ) + max(0, tail_frames)


def _frame_samples(
    candidates: list[tuple[str, int]],
    fps: int,
    offset: float,
    lower_frame: int,
    upper_frame: int,
) -> list[tuple[str, float]]:
    if lower_frame > upper_frame:
        return []
    samples: list[tuple[str, float]] = []
    seen_frames: set[int] = set()
    for name, frame in candidates:
        clipped_frame = min(max(frame, lower_frame), upper_frame)
        if clipped_frame / fps < offset - 1e-9:
            continue
        if clipped_frame in seen_frames:
            continue
        seen_frames.add(clipped_frame)
        samples.append((name, max(0.0, clipped_frame / fps - offset)))
    return samples


def transition_samples(
    tl: dict[str, tuple[float, float]],
    anchor_id: str,
    frames: int,
    fps: int,
    offset: float = 0.0,
    tail_frames: int = 0,
) -> list[tuple[str, float]]:
    """返回句起点过渡窗口的边界样本，使用 timeline 的帧坐标。"""
    if anchor_id not in tl or frames <= 0 or fps <= 0:
        return []
    start_frame = _source_frame(tl[anchor_id][0], fps)
    total_frames = _timeline_end_frame_with_tail(tl, fps, tail_frames)
    candidates = [
        (f"{anchor_id}-t{frames}-before", start_frame - 1),
        (f"{anchor_id}-t{frames}-start", start_frame),
        (f"{anchor_id}-t{frames}-mid", start_frame + frames // 2),
        (f"{anchor_id}-t{frames}-end", start_frame + frames - 1),
        (f"{anchor_id}-t{frames}-after", start_frame + frames),
    ]
    return _frame_samples(candidates, fps, offset, 0, total_frames - 1)


def loop_samples(
    tl: dict[str, tuple[float, float]],
    from_id: str,
    to_id: str,
    fps: int,
    offset: float = 0.0,
) -> list[tuple[str, float]]:
    """返回同幕 manifest 区间的首两帧与末两帧样本。"""
    sentence_ids = list(tl)
    if (
        fps <= 0
        or from_id not in tl
        or to_id not in tl
        or _scene_key(from_id) != _scene_key(to_id)
    ):
        return []
    from_index = sentence_ids.index(from_id)
    to_index = sentence_ids.index(to_id)
    if from_index > to_index:
        return []
    start_frame = _source_frame(tl[from_id][0], fps)
    end_frame = _source_frame(tl[to_id][0] + tl[to_id][1], fps)
    candidates = [
        (f"{from_id}-l-head0", start_frame),
        (f"{from_id}-l-head1", start_frame + 1),
        (f"{to_id}-l-tail0", end_frame - 2),
        (f"{to_id}-l-tail1", end_frame - 1),
    ]
    return _frame_samples(candidates, fps, offset, start_frame, end_frame - 1)


#: transition/loop 的 CLI 格式契约唯一实现；pipeline.py 子命令转发复用同源解析，
#: 两层各写一份正则即「解析规则分叉即 split-brain」。
def parse_transition(value: str) -> tuple[str, int]:
    match = re.fullmatch(r"(.+):([1-9][0-9]*)", value)
    if not match:
        raise argparse.ArgumentTypeError("--transition 格式必须为 SID:N，N 为正整数")
    return match.group(1), int(match.group(2))


def parse_loop(value: str) -> tuple[str, str]:
    parts = value.split("..")
    if len(parts) != 2 or not all(parts):
        raise argparse.ArgumentTypeError("--loop 格式必须为 FROM..TO")
    return parts[0], parts[1]


def _custom_samples(
    tl: dict[str, tuple[float, float]],
    transitions: list[tuple[str, int]],
    loops: list[tuple[str, str]],
    scenes: list[str] | None,
    fps: int,
    offset: float,
    parser: argparse.ArgumentParser,
    tail_frames: int = 0,
) -> list[tuple[str, float]]:
    sentence_ids = list(tl)
    total_frames = _timeline_end_frame_with_tail(tl, fps, tail_frames)
    scene_keys = {scene.lower() for scene in scenes or []}
    offset_frame = max(0, math.ceil(offset * fps - 1e-9))
    for anchor_id, frames in transitions:
        if anchor_id not in tl:
            parser.error(f"--transition 未知句 id: {anchor_id}")
        start_frame = _source_frame(tl[anchor_id][0], fps)
        if start_frame + frames >= total_frames:
            parser.error(f"--transition {anchor_id}:{frames} 超出时间轴范围")
        candidate_frames = [
            max(0, start_frame - 1),
            start_frame,
            start_frame + frames // 2,
            start_frame + frames - 1,
            start_frame + frames,
        ]
        if any(frame < offset_frame for frame in candidate_frames):
            parser.error(
                f"--transition {anchor_id}:{frames} 被 --offset 裁掉边界帧，"
                "请降低 offset 或改用对应视频时间轴"
            )
    for from_id, to_id in loops:
        if from_id not in tl:
            parser.error(f"--loop 未知句 id: {from_id}")
        if to_id not in tl:
            parser.error(f"--loop 未知句 id: {to_id}")
        if _scene_key(from_id) != _scene_key(to_id):
            parser.error(f"--loop 必须位于同一幕: {from_id}..{to_id}")
        if sentence_ids.index(from_id) > sentence_ids.index(to_id):
            parser.error(f"--loop 区间反序: {from_id}..{to_id}")
        start_frame = _source_frame(tl[from_id][0], fps)
        end_frame = _source_frame(tl[to_id][0] + tl[to_id][1], fps)
        loop_frames = [start_frame, start_frame + 1, end_frame - 2, end_frame - 1]
        if any(frame < offset_frame for frame in loop_frames):
            parser.error(
                f"--loop {from_id}..{to_id} 被 --offset 裁掉边界帧，"
                "请降低 offset 或改用对应视频时间轴"
            )

    samples: list[tuple[str, float]] = []
    for anchor_id, frames in transitions:
        if scene_keys and _scene_key(anchor_id) not in scene_keys:
            parser.error(f"--transition {anchor_id}:{frames} 不属于 --scene 过滤范围")
        request_samples = transition_samples(
            tl, anchor_id, frames, fps, offset, tail_frames
        )
        if not request_samples:
            parser.error(f"--transition {anchor_id}:{frames} 在当前 offset 下没有样本")
        samples.extend(request_samples)
    for from_id, to_id in loops:
        if scene_keys and _scene_key(from_id) not in scene_keys:
            parser.error(f"--loop {from_id}..{to_id} 不属于 --scene 过滤范围")
        request_samples = loop_samples(tl, from_id, to_id, fps, offset)
        if not request_samples:
            parser.error(f"--loop {from_id}..{to_id} 在当前 offset 下没有样本")
        samples.extend(request_samples)

    unique_samples: list[tuple[str, float]] = []
    seen_frames: set[int] = set()
    for name, timestamp in samples:
        source_frame = _source_frame(timestamp + offset, fps)
        if source_frame in seen_frames:
            continue
        seen_frames.add(source_frame)
        unique_samples.append((name, timestamp))
    # 时间序规范序（请求序下末位不一定是时间轴末样本）：check_frames 的渐黑豁免
    # 只认列表末位，豁免是否成立由 _fade_exempt_last 按帧位另判。
    unique_samples.sort(key=lambda item: item[1])
    if not unique_samples:
        parser.error("过渡/loop 请求在 --scene 过滤后没有可抽取样本")
    return unique_samples


def _fade_exempt_last(
    board_fade: bool,
    samples: list[tuple[str, float]],
    tl: dict[str, tuple[float, float]],
    fps: int,
    offset: float,
) -> bool:
    """渐黑豁免按帧位判定：末位样本落入末句窗口（渐黑的作用域）才豁免。

    check_frames 的豁免只认列表末位；自定义请求不覆盖片尾时末位只是普通边界帧，
    按位次豁免会把真实黑帧吞成绿色体检。作用域与普通路径对齐——其末位采样本就
    是末句中点。
    """
    if not board_fade or not samples or fps <= 0 or not tl:
        return False
    last_frame = _source_frame(samples[-1][1] + offset, fps)
    final_start = _source_frame(list(tl.values())[-1][0], fps)
    return last_frame >= final_start


def frame_diff(a: Path, b: Path) -> dict:
    """两帧的差异摘要（纯函数，供 --compare 与单测）。

    mean：RGB 三通道平均绝对差（0-255）；frac：任一通道差 > DIFF_JND 的像素占比；
    bbox：差异像素的包围盒 (x0, y0, x1, y1)，全同帧为 None；shape：帧几何
    (h, w)——供调用侧做分带判别（bbox.y0 ≥ h-带高 ⟺ 差异全落底部带内，I-088）。
    JND 取 12——抗 jpeg 压缩噪声的经验下限，非感知模型。
    """
    import numpy as np
    from PIL import Image

    A = np.asarray(Image.open(a).convert("RGB"), dtype=np.float32)
    B = np.asarray(Image.open(b).convert("RGB"), dtype=np.float32)
    if A.shape != B.shape:
        return {
            "mean": 255.0,
            "frac": 1.0,
            "bbox": None,
            "shape_mismatch": True,
            "shape": None,
        }
    d = np.abs(A - B).max(axis=2)
    mask = d > DIFF_JND
    if not mask.any():
        return {
            "mean": float(np.abs(A - B).mean()),
            "frac": 0.0,
            "bbox": None,
            "shape": (int(A.shape[0]), int(A.shape[1])),
        }
    ys, xs = np.nonzero(mask)
    return {
        "mean": float(np.abs(A - B).mean()),
        "frac": float(mask.mean()),
        "bbox": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())),
        "shape": (int(A.shape[0]), int(A.shape[1])),
    }


def extract_frame(
    ffmpeg: list[str],
    video: Path,
    cwd: Path,
    ts: float,
    dst: Path,
    *,
    precise: bool = False,
) -> None:
    """单帧抽取。两个非显然的怪癖都刻在参数上（remotion 内置 ffmpeg 的编译裁剪所致）：

    - `video` 由调用方 ``.resolve()`` 成绝对路径再进来：内置 ffmpeg 对相对路径的
      解析随 cwd 漂移，同一条命令换个目录就抽不到帧；
    - ``-update 1`` 必带：单帧输出时 ffmpeg 默认沿用首个输出文件名且**跳过已
      存在目标的写入**——不加它，反复抽同一名目标会静默返回旧图（对拍/复检直接
      失真）。
    """
    try:
        subprocess.run(
            [
                *ffmpeg,
                "-y",
                "-ss",
                (
                    f"{math.floor(ts * 1_000_000) / 1_000_000:.6f}"
                    if precise
                    else f"{ts:.3f}"
                ),
                "-i",
                str(video),
                "-frames:v",
                "1",
                "-update",
                "1",
                str(dst),
            ],
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"ffmpeg 失败({dst.stem}): {(e.stderr or '')[-500:]}")
        raise


# ---------------- 自动体检（--check / --check-theme） ----------------

#: 亮度/对比阈值（经验值：深色底 #0E1116 的相对亮度 ≈ 0.006）
BLACK_MEAN_LIMIT = 0.02
SUBTITLE_BAND_PX = 160  # 字幕安全带高度（对应「bottom ≥ 150」清单位）
TEXT_BRIGHTNESS = 0.45
#: 字幕框占据安全带底部的高度（全分辨率像素）。来自 Subtitle.tsx 的**已知几何**：
#: 框顶距画底 = marginBottom 54 + 上下 padding 各 12 + 行高 fontSize(≤44)×1.35 = 137.4；
#: 墨水顶距画底实测 ≈118（44px 满字号，CJK em box 顶在行盒内还有半行距余量）。
#: 检查线取 132——在框顶 137.4 之下、墨水顶 118 之上，即窄带下缘只探进框顶 padding
#: （无墨水区），既不漏检框顶附近的侵入物，也不被字幕笔画误报。
#: 侵入检测只看**框上方**这条窄带——「角标/图形是否压进字幕安全区」本就是这个问题。
#:
#: 为什么不用「亮列连通段 + 最宽段=字幕框」的老判据（2026-08-21 废弃）：Subtitle.tsx
#: 的底是半透明 rgba(6,8,12,0.68) 压在 #0E1116 上，实测灰度仅 ≈0.10–0.14，而文字笔画
#: 0.45+。用文字阈值找框 → 每个汉字成一段（14 字字幕 → 14 段，最宽段 20px）→ 每帧刷
#: 十几条假报（本集全片 500+ 条 WARN，逐帧目检画面完全干净）；改用低阈值找框也不稳：
#: 抗锯齿会把框切碎，而放宽到能连成片时又与页面底色（0.045）区分不开。几何法无这些
#: 自由度，且与「bottom ≥ 150」这条清单位是同一口径。
SUBTITLE_BOX_H_PX = 132
#: 侵入物最小宽度（全分辨率像素，随 scale 折算）：窄于此的多是抗锯齿碎片
INTRUSION_MIN_W_PX = 24
CONTRAST_MIN = 4.5
#: A/B 对拍的逐像素刚可辨差异（just-noticeable diff 的经验值）
DIFF_JND = 12
#: 纯底色段判据（I-020）的几何：画面内容区 = 顶部安全带（y<56，章节条零碰撞
#: 带，几何 SSOT 见 ChapterProgress.tsx 注释）之下、字幕安全带（底部 160px）之上
#: ——场景内容按设计契约全部落在这条带内，空段判定只看它。
CONTENT_TOP_PX = 56
#: 「内容区有内容」的信号 = 亮像素占比：底色 #0E1116 灰度 ≈0.065、JPEG q60 平底
#: 噪声 <0.09，而设计系统最弱的结构元素 panelBorder #2A3242 ≈0.19——阈值取中，
#: 两侧都不贴边（ISSUE-167：亮度阈值须在已知干净帧零报警，几何量优先）。
BLANK_CONTENT_BRIGHTNESS = 0.15
#: 内容区亮像素占比低于此值判「无内容」：抗 JPEG 斑点与抗锯齿碎屑（一条 40px 高
#: 的文字行的墨水占比已高出它一个数量级以上）
BLANK_CONTENT_FRAC_FLOOR = 0.0005


def bright_segments(col, threshold: float) -> list[tuple[int, int]]:
    """列向亮度投影中，超过 threshold 的连通段 [(起, 止), …]（闭区间）。

    `col` 是 numpy 1-D 数组，但**刻意不加类型标注**：numpy 在本模块是
    `check_frames` 内的惰性导入（`--check` 才需要，`--check-theme` 零依赖），
    模块级没有 `np` 这个名字，标注会触发 F821。
    """
    bright = col > threshold
    segments: list[tuple[int, int]] = []
    i = 0
    while i < len(col):
        if bright[i]:
            j = i
            while j < len(col) and bright[j]:
                j += 1
            segments.append((i, j - 1))
            i = j
        else:
            i += 1
    return segments


def rel_luminance(r: int, g: int, b: int) -> float:
    def ch(v: float) -> float:
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * ch(r / 255) + 0.7152 * ch(g / 255) + 0.0722 * ch(b / 255)


def wcag_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    l1, l2 = rel_luminance(*fg), rel_luminance(*bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_theme(root: Path, msgs: list[str]) -> None:
    theme = theme_path(root)
    if not theme.is_file():
        sys.exit(f"{theme.name} 不存在: {theme}")
    colors = theme_colors(theme)
    if "bg" not in colors:
        sys.exit(f"{theme} 未解析出 bg 颜色令牌")

    def hex_rgb(h: str) -> tuple[int, int, int]:
        return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)

    bg = hex_rgb(colors["bg"])
    print(f">> 主题对比度 · 基准 bg {colors['bg']}")
    for key, val in colors.items():
        if (
            key in ("bg", "panel", "panelBorder")
            or key.endswith("Deep")
            or key.startswith(("paper", "terminal"))
        ):
            continue  # 容器/描边与表面绑定色（paper*/terminal* 纸面/终端槽）不落
            # 页面 bg——门只管概念色 on bg 可读性，对 bg 配对是辖域外误报（I-073）
        ratio = wcag_ratio(hex_rgb(val), bg)
        mark = "✅" if ratio >= CONTRAST_MIN else "❌"
        print(f"  {mark} {key:<10} {val}  对 bg 对比度 {ratio:.2f}:1")
        if ratio < CONTRAST_MIN:
            msgs.append(
                f"FAIL {key} {val} 对 bg 对比度 {ratio:.2f}:1 < {CONTRAST_MIN}（references/08 视觉契约：概念色须 ≥4.5:1）"
            )


def mean_hash(gray) -> int:
    """16×16 灰度均值哈希（dHash 简化版）：以均值为阈值的位图指纹。

    已知失明面：同带稀疏笔画重排（换字幕文字）让 cell 均值全部留在阈值同侧、
    一位不翻——冻帧判定对指纹相同帧对另做像素级复核（I-085），勿单独加密指纹。
    """
    bits = 0
    avg = float(gray.mean())
    for v in gray.flatten():
        bits = (bits << 1) | (1 if float(v) > avg else 0)
    return bits


def tail_row_has_fade(board: Path) -> bool:
    """分镜表**末两个表格行**（`| … |`）**前 4 列**（镜/句区间/画面/动效）含「渐黑」——末 beat 渐黑豁免判据。

    只认前 4 列：可选 Visual Lock 散文列的「禁止：提前渐黑」是约束不是事实声明，
    全行匹配会误开豁免（test_tail_row_fade_ignores_visual_lock_column 钉住）。
    按表格行而非文件末行：分镜表末尾常跟「字幕规范/实现映射」散文节，
    文件末 5 行判定会让豁免永不命中（EP1/EP2 实测如此，渐黑行距文件末约 10 行）。
    """
    if not board.is_file():
        return False
    rows = [
        ln
        for ln in board.read_text(encoding="utf-8").splitlines()
        if ln.strip().startswith("|")
    ]
    recent_cells = [
        [cell.strip() for cell in row.strip().strip("|").split("|")[:4]]
        for row in rows[-2:]
    ]
    return bool(rows) and any("渐黑" in " | ".join(cells) for cells in recent_cells)


def check_frames(
    out: Path,
    ids: list[str],
    scale: float,
    fade_exempt_last: bool,
    msgs: list[str],
    freeze_check: bool = True,
    subtitle_check: bool = True,
    timeline: dict[str, tuple[float, float]] | None = None,
    max_dark_sec: float | None = None,
) -> None:
    """逐帧体检（黑帧/侵入/字幕/冻帧）+ 纯底色段跨帧时序门（I-020）。

    `timeline`（{句id: (startSec, spanSec)}，qa_frames.resolve_timeline() 的产物）给到时
    才启用纯底色段判定——须句中点采样形态；--beat-heads 的头帧名不在时间轴里，
    自然不参与。`max_dark_sec` 缺省取 SCHEMA 默认（qa.max_dark_sec），调用方传入
    toml 覆写值。
    """
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        sys.exit(
            "--check 需要 pillow 与 numpy：uv run --no-project --with pillow --with numpy …"
        )

    band_px = round(SUBTITLE_BAND_PX * scale)
    min_w_px = round(INTRUSION_MIN_W_PX * scale)  # 侵入物最小宽度，同口径折算
    box_h_px = round(SUBTITLE_BOX_H_PX * scale)  # 字幕框高度，同口径折算
    top_px = round(CONTENT_TOP_PX * scale)  # 画面内容区上缘，同口径折算
    hashes: dict[str, int] = {}
    ordered: list[tuple[str, Path]] = []
    # (句id, startSec, spanSec, 内容区是否无内容) —— 纯底色段判定的逐帧证据
    blank_rows: list[tuple[str, float, float, bool]] = []
    for sid in ids:
        png = out / f"{sid}.png"
        if not png.is_file():
            continue
        ordered.append((sid, png))
        img = np.asarray(Image.open(png).convert("L"), dtype=np.float32) / 255.0
        mean = float(img.mean())
        is_last = ordered.index((sid, png)) == len(ids) - 1
        if mean < BLACK_MEAN_LIMIT and not (fade_exempt_last and is_last):
            msgs.append(
                f"FAIL {sid}: 帧平均亮度 {mean:.4f} < {BLACK_MEAN_LIMIT}（黑帧/渐黑过早）"
            )
        band = img[img.shape[0] - band_px :, :] if band_px else img
        bright_px = float((band > TEXT_BRIGHTNESS).mean())
        # 字幕缺失只在句中点采样下有意义：beat 头帧落在句首淡入与句间空隙，
        # 无字幕是合法态（--beat-heads 传 subtitle_check=False）
        if subtitle_check and bright_px == 0:
            msgs.append(f"WARN {sid}: 字幕带内无文字亮度像素（字幕缺失？）")
        elif band_px > box_h_px:
            # 侵入检测按**几何**做（见 SUBTITLE_BOX_H_PX 注释）：只看字幕框上方那条窄带，
            # 里面出现宽于 min_w_px 的亮块 = 角标/图形压进了字幕安全区。
            above = band[: band_px - box_h_px, :]
            for a, b in bright_segments(above.max(axis=0), TEXT_BRIGHTNESS):
                if (b - a + 1) >= min_w_px:  # 闭区间：真实宽度 = b - a + 1
                    msgs.append(
                        f"WARN {sid}: 字幕框上方安全带内有亮块 x{a}–{b}"
                        f"（角标/图形侵入 bottom≥{SUBTITLE_BAND_PX}px 安全区）"
                    )
        if timeline is not None and sid in timeline:
            content = img[top_px : img.shape[0] - band_px, :]
            frac = (
                float((content > BLANK_CONTENT_BRIGHTNESS).mean())
                if content.size
                else 1.0
            )
            blank_rows.append(
                (
                    sid,
                    timeline[sid][0],
                    timeline[sid][1],
                    frac < BLANK_CONTENT_FRAC_FLOOR,
                )
            )
        hashes[sid] = mean_hash(
            np.asarray(Image.open(png).convert("L").resize((16, 16)))
        )

    if freeze_check:
        for (a, pa), (b, pb) in zip(ordered, ordered[1:], strict=False):
            if a.rsplit("-", 1)[0][:2] == b.rsplit("-", 1)[0][:2]:  # 同幕前缀
                if hashes[a] == hashes[b]:
                    # 指纹相同不定罪：16×16 均值哈希对「装置静持 + 仅字幕换字」
                    # 系统性失明（I-085），而静持幕跨句是合法形态（--beat-heads
                    # 头帧早持同判）。像素级复核（JND=12 抗 jpeg 噪声）三态（I-088）：
                    # 两帧全同 → WARN 冻帧；实差仅落字幕带（bbox.y0 = 差异像素最小
                    # y，y0 ≥ h-band_px ⟺ 差异全在带内——精确等价）→ 装置区冻结
                    # 而时间仅在字幕层走 = beat 错位嫌疑，WARN；实差涉及装置区 =
                    # 装置区有可见变化（装置微动/ChapterProgress 前沿推进——帧驱动
                    # 全局层，见 ChapterProgress.tsx）→ 时间在走，INFO。
                    d = frame_diff(pa, pb)
                    if d["frac"] == 0.0:
                        msgs.append(
                            f"WARN {a} 与 {b} 帧指纹相同（疑似冻帧/beat 窗口错位）"
                        )
                    elif (
                        d["bbox"] is not None
                        and d["shape"] is not None
                        and d["bbox"][1] >= d["shape"][0] - band_px
                    ):
                        msgs.append(
                            f"WARN {a} 与 {b} 帧指纹相同，装置区冻结仅字幕推进"
                            f"（{d['frac']:.2%}@{d['bbox']}"
                            "——beat 错位嫌疑：装置区零差而时间仅在字幕层走，"
                            "查分镜覆盖/采样窗（check_script.py --check-scenes））"
                        )
                    else:
                        msgs.append(
                            f"INFO {a} 与 {b} 帧指纹相同，像素复核有实差"
                            f"（{d['frac']:.2%}@{d['bbox']}"
                            "——静持幕/字幕更换，不判冻帧）"
                        )

    _check_blank_runs(blank_rows, timeline or {}, max_dark_sec, msgs)


def _check_blank_runs(
    rows: list[tuple[str, float, float, bool]],
    timeline: dict[str, tuple[float, float]],
    max_dark_sec: float | None,
    msgs: list[str],
) -> None:
    """纯底色段门（I-020）：内容区无内容的采样帧连成段，持续 ≥ 阈值 → FAIL。

    单帧判据对「整段仅字幕无画面」失明（帧均值被字幕带抬高、相邻帧字幕文本不同
    指纹也不同），必须跨帧看时长。run 不跨幕（幕间 SceneFade 淡出尾会让两侧帧
    都短暂近底色，跨幕累计会把合法转场拼成假空段）；末幕整幕豁免——片尾渐黑
    从末 beat 起渐进变暗，可能长时间低于内容亮度阈值，是合法形态（黑帧门已管
    末帧纯黑）。时长按「首帧中点 − 半句距 .. 末帧中点 + 半句距」计：句中点采样
    的空白观察自然外推到各自句区，幕内 5–7s 的抽样空档由「持续 ≥8s」内插兜住。
    """
    if not rows or not timeline:
        return
    threshold = (
        config.default("qa.max_dark_sec") if max_dark_sec is None else max_dark_sec
    )
    if threshold <= 0:
        return  # 0 = 关闭（合法偏离走 toml 覆写）
    last_scene = list(timeline)[-1].rsplit("-", 1)[0]
    run: list[tuple[str, float, float]] = []

    def flush() -> None:
        if not run:
            return
        dur = (run[-1][1] + run[-1][2] / 2) - (run[0][1] - run[0][2] / 2)
        if dur >= threshold:
            msgs.append(
                f"FAIL 纯底色段: {run[0][0]}..{run[-1][0]} 画面内容区无内容像素"
                f"持续 {dur:.0f}s ≥ {threshold:g}s（场景渲染为空？仅字幕无画面——"
                "查场景组件是否整段返回 null / 分片文件缺失）"
            )
        run.clear()

    for sid, start, span, blank in rows:
        scene = sid.rsplit("-", 1)[0]
        contiguous = bool(run) and run[-1][0].rsplit("-", 1)[0] == scene
        if blank and scene != last_scene and (not run or contiguous):
            run.append((sid, start, span))
        else:
            flush()
            if blank and scene != last_scene:
                run.append((sid, start, span))
    flush()


# ---------------- main ----------------


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="按句 id 抽帧视觉 QA + 自动体检",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--project", default=".", help="视频工程根目录（含 video/ 与 out/）"
    )
    parser.add_argument(
        "--lang",
        default=langs.PRIMARY,
        choices=list(langs.LANGS),
        help="语言版本（默认 zh；en 读 audio/en/manifest 与 narration.en.json，"
        "抽帧落 out/frames.en/）",
    )
    # action="append"：可重复传（`--scene P0 --scene P1`）。原先是单值 store——
    # 重复传时 argparse **静默只留最后一个**，于是「七幕体检」实际只查了末幕，
    # 而输出的 `FAIL 0` 长得跟全幕通过一模一样（本轮 EP2 交付前踩过：以为查了 7 幕，
    # 实际只查了 P6）。静默缩小检查面的默认值比报错更贵，故改为累积。
    parser.add_argument(
        "--scene", action="append", metavar="Pn", help="按幕抽样（如 P1；可重复传多幕）"
    )
    parser.add_argument("--last-n", type=int, help="抽末 N 句（尾幕渐黑必查）")
    parser.add_argument(
        "--check", action="store_true", help="对抽出的帧做自动体检（需 pillow+numpy）"
    )
    parser.add_argument(
        "--beat-heads",
        type=int,
        metavar="N",
        help="每 beat 头部连抽 N 帧（0..N-1，fps 间隔）——入场瞬态的机械补盲"
        "（ISSUE-170）；只可与 --scene 组合，此模式下 --check 关闭冻帧判定",
    )
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("A.mp4", "B.mp4"),
        help="A/B 对拍：同帧号抽两版逐帧差异（advisory；需 --scene/--last-n/ids 之一）",
    )
    parser.add_argument(
        "--check-theme",
        action="store_true",
        help="只做主题对比度检查（零依赖，无需视频）",
    )
    parser.add_argument(
        "--stills-plan",
        action="store_true",
        help="只打印分幕复检的 remotion still 命令计划（无需视频；有逐句 mp3 时读"
        "时长要 mutagen；实测句以逐句 mp3 为准，缺失回落 manifest，其余按语速外推）",
    )
    parser.add_argument(
        "--chars-per-sec",
        type=float,
        default=None,
        help="[--stills-plan] 未合成句的外推语速（缺省按语言：zh 5 字/秒为首集实测、"
        "en 2.5 词/秒未标定仅量级参考）",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=1.0,
        help="渲染产物缩放系数（草渲 0.5），供字幕带像素折算",
    )
    parser.add_argument(
        "--offset",
        type=float,
        default=0.0,
        help="时间轴整体偏移（草渲与终渲时间基准不一致时用）",
    )
    parser.add_argument(
        "--transition",
        action="append",
        type=parse_transition,
        metavar="SID:N",
        help="按句起点抽取过渡边界帧，N 为必填正整数；可重复传",
    )
    parser.add_argument(
        "--loop",
        action="append",
        type=parse_loop,
        metavar="FROM..TO",
        help="按同幕连续句区间抽取首尾帧；可重复传",
    )
    parser.add_argument("video", nargs="?", help="渲染产物 mp4 路径")
    parser.add_argument("ids", nargs="*", help="句 id 列表")
    return parser


def _run_check_theme(root: Path) -> None:
    msgs: list[str] = []
    check_theme(root, msgs)
    for m in msgs:
        print(f"  {m}")
    print(f">> --check-theme · FAIL {sum(m.startswith('FAIL') for m in msgs)}")
    sys.exit(1 if any(m.startswith("FAIL") for m in msgs) else 0)


def _select_ids(
    args: argparse.Namespace, tl: dict[str, tuple[float, float]]
) -> list[str]:
    """默认路径的句 id 选择：--scene 多幕 / --last-n 末 N 句 / 显式句 id 列表。"""
    if args.scene:
        # 每幕**独立**抽样再拼接：抽样步长按各幕自身句数算，否则多幕合并后
        # 步长被总数放大，句少的幕会被整幕跳过（静默漏检，与 --scene 单值那个
        # 坑同族）。幕序按 tl 的出现顺序，与传参顺序无关。
        ids = []
        for scene in args.scene:
            prefix = scene.lower() + "-"
            scene_ids = [k for k in tl if k.startswith(prefix)]
            if not scene_ids:
                print(f"跳过无匹配句的幕: {scene}")
                continue
            ids += scene_ids[:: max(1, len(scene_ids) // 8)]  # 每幕最多抽 ~8 帧
    elif args.last_n:
        ids = list(tl)[-args.last_n :]
    else:
        ids = args.ids
    return ids


def _extract_samples(
    ffmpeg: list[str],
    video: Path,
    root: Path,
    out: Path,
    ids: list[str],
    tl: dict[str, tuple[float, float]],
    offset: float,
) -> list[str]:
    """句中点抽帧（含 offset）；未知句 id 点名跳过。→ 已抽出的句 id。"""
    extracted: list[str] = []
    for sid in ids:
        if sid not in tl:
            print(f"跳过未知句 id: {sid}")
            continue
        start, dur = tl[sid]
        ts = start + dur / 2 - offset
        dst = out / f"{sid}.png"
        extract_frame(ffmpeg, video, root / "video", ts, dst)
        extracted.append(sid)
        print(f"{sid} @ {ts:.2f}s -> {dst.relative_to(root)}")
    return extracted


def _run_default_check(
    args: argparse.Namespace,
    root: Path,
    out: Path,
    extracted: list[str],
    tl: dict[str, tuple[float, float]],
) -> None:
    """默认路径 --check 尾段：渐黑豁免判定 + 带病配置拒跑 + 逐帧体检与汇总。"""
    # 末 beat 渐黑豁免：分镜**末两个表格行**的**前 4 列**含「渐黑」字样时，最后一个
    # 抽帧允许黑（列范围与行窗口的判据 SSOT 在 tail_row_has_fade docstring）。
    # 按表格行而非文件末行——分镜表末尾常跟「字幕规范/实现映射」散文节，文件末行
    # 判定会让豁免永不命中（EP1/EP2 实测如此）。
    board = root / "script" / "storyboard.md"
    fade_tail = tail_row_has_fade(board)
    msgs: list[str] = []
    # 纯底色段阈值走 config（toml 可覆写，默认 8s）；缺 pipeline.toml 时 load
    # 返回 {}，兜底即 SCHEMA 默认（缺文件时也无 tts.style，档位分层不适用）。
    qa_cfg, _origin, qa_fails, _warns = config.load(root, required=False, scope={"qa"})
    if qa_fails:
        # validate 的 FAIL 不许被静默丢弃（config.py 自述存在的首要理由就是
        # 消灭「你以为开着其实关着的门」）：字符串值会在阈值比较处裸
        # traceback、负值会借「0=关闭」分支无声关门——独立直调本命令正是
        # 09 ⑨ 必做路径，不能赌 pipeline.py check 先跑过全量 validate。
        sys.exit(
            "FAIL: qa 配置校验失败，自动体检拒绝带病运行"
            "（0 = 关闭纯底色段门是唯一合法关闭形态）：\n      "
            + "\n      ".join(qa_fails)
        )
    max_dark = qa_cfg.get("qa", {}).get(
        "max_dark_sec", config.default("qa.max_dark_sec")
    )
    check_frames(
        out,
        extracted,
        args.scale,
        fade_tail,
        msgs,
        timeline=tl,
        max_dark_sec=max_dark,
    )
    for m in msgs:
        print(f"  {m}")
    n_fail = sum(m.startswith("FAIL") for m in msgs)
    print(
        f">> 自动体检 · FAIL {n_fail} · WARN {sum(m.startswith('WARN') for m in msgs)}"
    )
    sys.exit(1 if n_fail else 0)


def _run_beat_heads(
    args: argparse.Namespace,
    root: Path,
    tl: dict[str, tuple[float, float]],
    offset: float,
    parser: argparse.ArgumentParser,
) -> None:
    """每 beat 头部连抽 N 帧（ISSUE-170 补盲）；此模式 --check 关闭冻帧判定。"""
    video = Path(args.video).resolve()
    out = langs.frames_dir(root, args.lang)
    board = root / "script" / "storyboard.md"
    if not board.is_file():
        sys.exit(f"storyboard.md 不存在: {board} —— --beat-heads 需要分镜表")
    samples = beat_head_samples(
        parse_storyboard(board),
        tl,
        load_constants(root)["fps"],
        args.beat_heads,
        offset,
        args.scene,
    )
    if not samples:
        parser.error("--beat-heads 未选中任何可抽取 beat")
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = engines.ffmpeg_cmd(root)
    extracted: list[str] = []
    for name, ts in samples:
        dst = out / f"{name}.png"
        extract_frame(ffmpeg, video, root / "video", ts, dst)
        extracted.append(name)
        print(f"{name} @ {ts:.2f}s -> {dst.relative_to(root)}")
    if args.check:
        board_fade = tail_row_has_fade(board)
        msgs: list[str] = []
        check_frames(
            out,
            extracted,
            args.scale,
            board_fade,
            msgs,
            freeze_check=False,
            subtitle_check=False,
        )
        for m in msgs:
            print(f"  {m}")
        n_fail = sum(m.startswith("FAIL") for m in msgs)
        print(
            f">> beat 头部体检 · FAIL {n_fail} ·"
            f" WARN {sum(m.startswith('WARN') for m in msgs)}（冻帧判定已关闭）"
        )
        sys.exit(1 if n_fail else 0)


def _run_custom_sampling(
    args: argparse.Namespace,
    root: Path,
    tl: dict[str, tuple[float, float]],
    offset: float,
    parser: argparse.ArgumentParser,
) -> None:
    """--transition/--loop 自定义边界帧抽样 + 可选体检（黑帧与字幕安全区）。"""
    video = Path(args.video).resolve()
    out = langs.frames_dir(root, args.lang)
    constants = load_constants(root)
    samples = _custom_samples(
        tl,
        args.transition or [],
        args.loop or [],
        args.scene,
        constants["fps"],
        offset,
        parser,
        js_round(constants["tailSec"] * constants["fps"]),
    )
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = engines.ffmpeg_cmd(root)
    extracted: list[str] = []
    for name, timestamp in samples:
        dst = out / f"{name}.png"
        extract_frame(ffmpeg, video, root / "video", timestamp, dst, precise=True)
        extracted.append(name)
        print(f"{name} @ {timestamp:.2f}s -> {dst.relative_to(root)}")
    if args.check:
        # 渐黑豁免按帧位判定（_fade_exempt_last）：请求集不覆盖片尾时末位只是
        # 普通边界帧，不得豁免；缺分镜表时 tail_row_has_fade 返回 False，不炸不豁免。
        board_fade = tail_row_has_fade(root / "script" / "storyboard.md")
        fade_exempt = _fade_exempt_last(
            board_fade, samples, tl, constants["fps"], offset
        )
        msgs: list[str] = []
        check_frames(
            out,
            extracted,
            args.scale,
            fade_exempt,
            msgs,
            freeze_check=False,
            subtitle_check=False,
        )
        for message in msgs:
            print(f"  {message}")
        failures = sum(message.startswith("FAIL") for message in msgs)
        print(
            f">> 过渡/loop 抽帧体检 · FAIL {failures} · "
            f"WARN {sum(message.startswith('WARN') for message in msgs)}"
            "（仅检查黑帧与字幕安全区；morph/loop 连续性须人工验收）"
        )
        sys.exit(1 if failures else 0)
    print("（morph/loop 连续性与速度须人工验收；本次未启用自动像素门）")


def _run_compare(
    args: argparse.Namespace,
    root: Path,
    tl: dict[str, tuple[float, float]],
    parser: argparse.ArgumentParser,
) -> None:
    """A/B 对拍：同帧号抽两版，差异摘要按占比降序（advisory，退出码恒 0）。"""
    va, vb = (Path(x).resolve() for x in args.compare)
    ids = (
        [k for sc in args.scene for k in tl if k.startswith(sc.lower() + "-")]
        if args.scene
        else (list(tl)[-args.last_n :] if args.last_n else args.ids)
    )
    if not ids:
        parser.error("--compare 未选中任何可对拍句")
    out_ab = root / "out" / "frames-ab"
    out_ab.mkdir(parents=True, exist_ok=True)
    ffmpeg = engines.ffmpeg_cmd(root)
    rows: list[tuple[str, dict]] = []
    for sid in ids:
        if sid not in tl:
            print(f"跳过未知句 id: {sid}")
            continue
        ts = tl[sid][0] + tl[sid][1] / 2 - args.offset
        fa, fb = out_ab / f"{sid}.a.png", out_ab / f"{sid}.b.png"
        extract_frame(ffmpeg, va, root / "video", ts, fa)
        extract_frame(ffmpeg, vb, root / "video", ts, fb)
        rows.append((sid, frame_diff(fa, fb)))
        print(f"{sid} @ {ts:.2f}s 已对拍")
    if not rows:
        parser.error("--compare 未抽取到任何有效帧")
    rows.sort(key=lambda r: r[1]["frac"], reverse=True)
    print()
    for sid, d in rows:
        bbox = d["bbox"]
        print(
            f"  {sid}: meanΔ {d['mean']:6.2f} · 差异像素 {d['frac'] * 100:5.1f}%"
            + (f" · bbox {bbox}" if bbox else "")
        )
    hot = sum(1 for _, d in rows if d["frac"] > 0.05)
    print(
        f">> A/B 对拍 {len(rows)} 帧 · 差异像素 >5% 共 {hot} 帧"
        "（差异帧须逐一归因后才能接受；工具不替人判定「变好还是变坏」）"
    )


def _validate_selectors(
    args: argparse.Namespace, parser: argparse.ArgumentParser
) -> bool:
    """选择器互斥校验（elif 链整块搬移，分支顺序即报错优先级，不可重排）。

    → custom_sampling：--transition/--loop 自定义采样形态（后续分派据此走）。"""
    custom_sampling = bool(args.transition or args.loop)
    selectors = sum(bool(x) for x in (args.scene, args.last_n, args.ids))
    if custom_sampling:
        if (
            args.beat_heads is not None
            or args.last_n is not None
            or args.ids
            or args.compare
        ):
            parser.error(
                "--transition/--loop 只可与 --scene 组合，不能与"
                " --beat-heads/--last-n/句 id/--compare 组合"
            )
        if not args.video:
            parser.error("--transition/--loop 需要 <video>")
    elif args.beat_heads is not None:
        if args.beat_heads < 1:
            # 显式 0/负数在此硬失败——下游消费是 truthy，0 会静默零抽帧并打出绿色体检。
            parser.error("--beat-heads 帧数必须 ≥ 1")
        if args.last_n is not None or args.ids:
            parser.error("--beat-heads 只可与 --scene 组合过滤幕")
        if not args.video:
            parser.error("--beat-heads 需要 <video>")
    elif args.compare:
        if selectors != 1:
            parser.error("--compare 需要 --scene / --last-n / ids 之一指定对拍帧")
    elif not args.video or selectors != 1:
        parser.error(
            "需要 <video> 且 --scene / --last-n / ids 三选一（或用 --check-theme）"
        )
    return custom_sampling


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    root = Path(args.project).resolve()

    if (args.transition or args.loop) and (args.stills_plan or args.check_theme):
        parser.error("--transition/--loop 不能与 --stills-plan/--check-theme 组合")

    # --compare 自带两个视频路径，不消费普通模式的 <video> 位置参数；argparse 仍会
    # 把 compare 后的首个裸句 id 填进 video，须在选择器计数前归还给 ids。
    if args.compare and args.video:
        args.ids.insert(0, args.video)
        args.video = None

    if args.stills_plan:
        stills_plan(root, args.chars_per_sec, args.lang)
        return

    if args.check_theme:
        _run_check_theme(root)
        return

    custom_sampling = _validate_selectors(args, parser)

    tl = resolve_timeline(root, args.lang)
    offset = args.offset

    if args.compare:
        _run_compare(args, root, tl, parser)
        return

    video = Path(args.video).resolve()
    out = langs.frames_dir(root, args.lang)
    if custom_sampling:
        _run_custom_sampling(args, root, tl, offset, parser)
        return
    if args.beat_heads:
        _run_beat_heads(args, root, tl, offset, parser)
        return
    ids = _select_ids(args, tl)

    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = engines.ffmpeg_cmd(root)
    extracted = _extract_samples(ffmpeg, video, root, out, ids, tl, offset)
    if not extracted:  # 没画面可看，照打「FAIL 0」就是假绿；其余两种模式同样报错
        parser.error(
            "一帧都没抽到：点的句 id 或幕在本集时间轴里都找不到（见上面「跳过」行）。"
            f"本集有这些幕：{'、'.join(dict.fromkeys(k.split('-')[0].upper() for k in tl))}"
        )

    if args.check:
        _run_default_check(args, root, out, extracted, tl)


if __name__ == "__main__":
    main()
