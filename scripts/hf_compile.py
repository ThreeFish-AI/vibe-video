#!/usr/bin/env python3
"""HyperFrames 集的时间轴编译：manifest + timing.json + chapters.json + compositions/ → video/index.html。

时间轴只有一份算法：timeline.py 的 compute()，与 Remotion 的 timing.ts 同构。本脚本只把它
算出的帧号写成 HyperFrames 的秒（data-start = 帧 ÷ fps，repr 保全精度），不另算任何时点；
句级 beat 偏移以帧号注入 window.__VV__，由 frozen 的 chrome/vv-runtime.js 换成场景局部秒。

index.html 是派生物（分集 video/.gitignore 已忽略），`pipeline.py render` 对 HF 集每次先重编；
改稿走 narration.md → build → tts，改画面改 compositions/<幕>.html，手改 index.html 会被覆盖。

用法：
  uv run --no-project $T/scripts/hf_compile.py --project $P
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import langs  # noqa: E402
from timeline import (  # noqa: E402
    compute,
    js_round,
    load_constants,
    total_duration_in_frames,
)

ROOT_ID = "main"
WIDTH, HEIGHT = 1920, 1080
#: 轨道号只为满足 HyperFrames 的 clip 契约；叠放次序由 vv-chrome.css 的 z-index 决定
TRACK_SCENE, TRACK_PROGRESS, TRACK_SUB, TRACK_AUDIO = 1, 7, 8, 9
#: 句 id 与幕 id 会拼进文件路径与 HTML id：只收安全字符，防路径穿越与注入
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
#: 场景直写系统字体族名会被 HyperFrames 换成 Noto（审计实测），字形与 Remotion 集不一致
SYSTEM_FONT_RE = re.compile(
    r"(?i)(?:font-family|fontFamily|font)\s*[:=][^;}\n]*?"
    r"(PingFang|Songti|STSong|Hiragino|SF ?Mono|Menlo|Noto (?:Sans|Serif)|Source Han)"
)


class CompileError(Exception):
    """输入不完整或违反场景契约：消息可直接打印给作者。"""


def sec(frames: int, fps: int) -> str:
    return repr(frames / fps)


def span(a: int, b: int, fps: int) -> tuple[str, str]:
    """帧区间 [a, b) → (data-start, data-duration)。

    时长取满足 float(start) + float(dur) ≤ b/fps 的最大 double：播放器按 t < start + dur
    判可见时，第 b 帧必隐、第 b-1 帧必显，相邻两句的边界帧既不重叠也不留空。多数区间
    能取到恰好相等，少数区间不存在相等的 double，退到紧邻的下一个。
    """
    start, end = a / fps, b / fps
    dur = end - start
    while start + dur > end:
        dur = math.nextafter(dur, -math.inf)
    while start + math.nextafter(dur, math.inf) <= end:
        dur = math.nextafter(dur, math.inf)
    return repr(start), repr(dur)


def display_text(text: str) -> str:
    """字幕显示文本：剥句尾「。」（同 Remotion Subtitle.tsx 的 zh 档，只改渲染层）。"""
    return re.sub(r"。+$", "", text)


def _script_json(data: object) -> str:
    """嵌进 <script> 的 JSON：转义 < 与行分隔符，文本里的 </script> 无法提前闭合标签。"""
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("<", "\\u003c").replace(" ", "\\u2028").replace(" ", "\\u2029")


def _read_json(path: Path, default: object) -> object:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def group_scenes(rows: list[dict]) -> list[dict]:
    """逐句行 → 幕区间（同 timing.ts computeTimeline 的 scenes）：幕从首句起，跨到末句窗口尾。"""
    scenes: list[dict] = []
    for r in rows:
        if scenes and scenes[-1]["scene"] == r["scene"]:
            sc = scenes[-1]
            sc["dur"] = r["fromFrame"] + r["durationInFrames"] - sc["from"]
        else:
            if any(s["scene"] == r["scene"] for s in scenes):
                raise CompileError(
                    f"幕 {r['scene']} 在 manifest 中不连续出现（句 {r['id']}）："
                    "一幕一个子合成，幕内句子须相邻"
                )
            sc = {
                "scene": r["scene"],
                "from": r["fromFrame"],
                "dur": r["durationInFrames"],
                "sentences": [],
            }
            scenes.append(sc)
        sc["sentences"].append(
            {"id": r["id"], "from": r["fromFrame"], "dur": r["durationInFrames"]}
        )
    return scenes


def check_compositions(video: Path, scenes: list[dict]) -> list[str]:
    """场景契约：每幕一个 compositions/<幕>.html，根 data-composition-id 与幕 id 相同，
    不直写系统字体族名。→ 未挂载文件的提示行（不阻断）。"""
    comp_dir = video / "compositions"
    problems: list[str] = []
    for sc in scenes:
        f = comp_dir / f"{sc['scene']}.html"
        rel = f.relative_to(video.parent)
        if not f.is_file():
            problems.append(
                f"缺 {rel}：每幕一个子合成（样例见 skill 的 "
                "assets/hyperframes-skeleton/compositions-EXAMPLE.html.txt）"
            )
            continue
        src = f.read_text(encoding="utf-8")
        if f'data-composition-id="{sc["scene"]}"' not in src:
            problems.append(f'{rel}：根元素须带 data-composition-id="{sc["scene"]}"')
        for lineno, line in enumerate(src.splitlines(), 1):
            m = SYSTEM_FONT_RE.search(line)
            if m:
                problems.append(
                    f"{rel}:{lineno} 直写系统字体族 {m.group(1)}（HyperFrames 会换成 Noto）"
                    "：改用 var(--vv-sans) / var(--vv-serif) / var(--vv-mono)"
                )
    if problems:
        raise CompileError("\n".join(problems))
    mounted = {f"{sc['scene']}.html" for sc in scenes}
    extra = (
        sorted(p.name for p in comp_dir.glob("*.html") if p.name not in mounted)
        if comp_dir.is_dir()
        else []
    )
    return [
        f"WARN compositions/{name} 不在 manifest 的幕里，不会挂载进成片"
        for name in extra
    ]


def build_index(root: Path) -> tuple[str, dict]:
    """→ (index.html 全文, 摘要)。纯读取，不落盘；同输入逐字节同输出。"""
    video = root / "video"
    manifest = langs.manifest(root, langs.PRIMARY)
    if not manifest.is_file():
        raise CompileError(
            f"缺 {manifest.relative_to(root)}：先 `pipeline.py --project {root} tts` 合成配音"
        )
    items = json.loads(manifest.read_text(encoding="utf-8"))
    if not items:
        raise CompileError(f"{manifest.relative_to(root)} 为空")
    for it in items:
        for key in ("id", "scene"):
            if not SAFE_ID_RE.match(str(it.get(key, ""))):
                raise CompileError(f"manifest 句 {it.get('id')!r} 的 {key} 含非法字符")
    c = load_constants(root)
    fps = c["fps"]
    rows = compute(items, c)
    total = total_duration_in_frames(items, c)
    scenes = group_scenes(rows)
    notes = check_compositions(video, scenes)
    audio_dir = langs.audio_dir(root, langs.PRIMARY)
    missing_audio = [
        r["id"] for r in rows if not (audio_dir / f"{r['id']}.mp3").is_file()
    ]
    if missing_audio:
        raise CompileError(
            f"缺音频 {len(missing_audio)} 句（{', '.join(missing_audio[:5])}…）：tts 未跑完"
        )

    chapters = _read_json(video / "src" / "chapters.json", [])
    data = {
        "root": ROOT_ID,
        "fps": fps,
        "total": total,
        "fadeFrames": js_round(c["sceneCrossFadeSec"] * fps),
        "scenes": scenes,
        "chapters": [{"scene": ch["scene"], "title": ch["title"]} for ch in chapters],
        "series": _read_json(video / "src" / "series-layers.json", None),
    }
    audio_rel = audio_dir.relative_to(video).as_posix()

    body: list[str] = []
    for sc in scenes:
        start, dur = span(sc["from"], sc["from"] + sc["dur"], fps)
        sid = sc["scene"]
        body.append(
            f'    <div id="vv-scene-{sid}" class="vv-scene" data-composition-id="{sid}"'
            f' data-composition-src="compositions/{sid}.html" data-start="{start}"'
            f' data-duration="{dur}" data-track-index="{TRACK_SCENE}"></div>'
        )
    if chapters:
        body.append(
            f'    <div id="vv-progress" class="clip" data-start="0"'
            f' data-duration="{sec(total, fps)}" data-track-index="{TRACK_PROGRESS}"></div>'
        )
    for r in rows:
        start, dur = span(r["fromFrame"], r["fromFrame"] + r["durationInFrames"], fps)
        body.append(
            f'    <div id="vv-sub-{r["id"]}" class="clip vv-sub" data-start="{start}"'
            f' data-duration="{dur}" data-track-index="{TRACK_SUB}">'
            f'<div class="vv-sub-text">{html.escape(display_text(r["text"]))}</div></div>'
        )
    media = {it["id"]: float(it["durationSec"]) for it in items}
    for r in rows:
        start, dur = span(r["fromFrame"], r["fromFrame"] + r["durationInFrames"], fps)
        # 音频槽取 mp3 实测时长（毫秒取整、不超句窗）：句窗含句间停顿，槽比媒体长时
        # HyperFrames 每句报一条 compile WARN 再自行截短（D 期实测）。
        dur = repr(min(float(dur), round(media[r["id"]], 3)))
        body.append(
            f'    <audio id="vv-audio-{r["id"]}" data-start="{start}" data-duration="{dur}"'
            f' data-track-index="{TRACK_AUDIO}" src="{audio_rel}/{r["id"]}.mp3"></audio>'
        )

    chrome_css = (video / "chrome" / "vv-chrome.css").read_text(encoding="utf-8")
    theme_css = (video / "src" / "design" / "theme.css").read_text(encoding="utf-8")
    doc = "\n".join(
        [
            "<!doctype html>",
            '<html lang="zh-CN">',
            "<head>",
            '<meta charset="utf-8">',
            "<!-- hf_compile.py 生成的派生物，勿手改：改稿走 narration.md → build → tts，"
            "改画面改 compositions/<幕>.html -->",
            "<style>",
            chrome_css.rstrip(),
            "</style>",
            "<style>",
            theme_css.rstrip(),
            "</style>",
            '<script src="vendor/gsap.min.js"></script>',
            f"<script>window.__VV__ = {_script_json(data)};</script>",
            '<script src="chrome/vv-runtime.js"></script>',
            "</head>",
            "<body>",
            f'  <div id="{ROOT_ID}" data-composition-id="{ROOT_ID}" data-start="0"'
            f' data-duration="{sec(total, fps)}" data-width="{WIDTH}"'
            f' data-height="{HEIGHT}" data-fps="{fps}">',
            *body,
            "  </div>",
            "  <script>VV.boot();</script>",
            "</body>",
            "</html>",
            "",
        ]
    )
    summary = {
        "sentences": len(rows),
        "scenes": len(scenes),
        "total_frames": total,
        "fps": fps,
        "notes": notes,
    }
    return doc, summary


def write_index(root: Path) -> int:
    """编译并落盘 video/index.html；输入不完整时打印原因并返回 1（pipeline.py render 复用）。"""
    try:
        doc, s = build_index(root)
    except CompileError as e:
        print(f"FAIL hf_compile：\n{e}", file=sys.stderr)
        return 1
    out = root / "video" / "index.html"
    out.write_text(doc, encoding="utf-8")
    for note in s["notes"]:
        print(note)
    print(
        f">> {out.relative_to(root)} · {s['sentences']} 句 / {s['scenes']} 幕 · "
        f"{s['total_frames']} 帧（{s['total_frames'] / s['fps']:.3f}s）"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="HyperFrames 集：编译 video/index.html")
    ap.add_argument("--project", required=True, type=Path, help="分集工程根")
    return write_index(ap.parse_args().project.resolve())


if __name__ == "__main__":
    sys.exit(main())
