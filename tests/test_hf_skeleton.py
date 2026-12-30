"""HyperFrames 骨架、时间轴编译与渲染分派的执法（I-146 B 期）。

三条主线：
  1. 模板自洽：清单与文件双向一致、三份薄包装与 Remotion 骨架逐字节相同、两份模板
     共有路径档位一致、frozen chrome 读的 token 在 seeded theme.css 里都有。
  2. 编译器只搬运 timeline.compute() 的帧号：data-start/duration 与帧位逐位对应，
     相邻句边界在 double 上严丝合缝；缺幕、直写系统字体、非法 id、缺音频都点名失败。
  3. 编排分派：scaffold --engine 缺省分支逐字节不变；HF 渲染先编译、再 lint、再渲染，
     草渲带 draft 档；qa 对 HF 草渲按 1.0 体检；HF 集拒绝非主语言渲染。

真渲染的端到端用例默认跳过（VIBE_VIDEO_HF_E2E=1 打开，需网络装依赖与完整 ffmpeg），
不计入 3 分钟预算。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from helpers import make_sketch
from helpers import vibe_video_stripped_env as _clean_env

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
HF = SKILL_ROOT / "assets" / "hyperframes-skeleton"
REMOTION = SKILL_ROOT / "assets" / "video-skeleton"
SCAFFOLD = SCRIPTS / "scaffold.py"
VERIFY = SCRIPTS / "verify_skeleton.py"
GATED = ("frozen", "overridable", "regioned", "structured")
WRAPPERS = ("scripts/build_narration.py", "scripts/tts.py", "scripts/qa_frames.py")


def classes(template: Path) -> dict[str, list[str]]:
    return tomllib.loads((template / "skeleton.toml").read_text(encoding="utf-8"))[
        "classes"
    ]


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=cwd,
        env=_clean_env(),
    )


def flat_ws(root: Path) -> Path:
    ws = root / "ws"
    (ws / "episodes").mkdir(parents=True)
    (ws / ".vibe-video-root").write_text("# 假工作区哨兵\n", encoding="utf-8")
    (ws / "series.json").write_text('{"seriesList": []}\n', encoding="utf-8")
    return ws


def register(ws: Path, series: dict[str, list[str]]) -> None:
    (ws / "series.json").write_text(
        json.dumps(
            {
                "seriesList": [
                    {
                        "id": sid,
                        "title": sid,
                        "rule": "",
                        "episodes": [
                            {"episode": i, "slug": s, "path": f"episodes/{s}"}
                            for i, s in enumerate(slugs, 1)
                        ],
                    }
                    for sid, slugs in series.items()
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


# ── 1. 模板自洽 ────────────────────────────────────────────────────────────


def test_declared_paths_exist_and_every_file_is_classified():
    cls = classes(HF)
    declared = {rel for c in (*GATED, "seeded") for rel in cls.get(c, [])}
    missing = [
        rel
        for rel in declared
        if not (HF / rel).is_file() and not (HF / f"{rel}.tmpl").is_file()
    ]
    assert not missing, f"HF skeleton.toml 指向不存在的路径：{missing}"
    template_only = {"skeleton.toml", "compositions-EXAMPLE.html.txt"}
    unclassified = []
    for p in HF.rglob("*"):
        if not p.is_file() or p.name in template_only:
            continue
        rel = p.relative_to(HF).as_posix().removesuffix(".tmpl")
        if rel not in declared:
            unclassified.append(rel)
    assert not unclassified, f"HF 模板文件未归档位：{unclassified}"


def test_wrappers_are_byte_identical_across_engines():
    """薄包装和产物忽略规则引擎无关：两份模板各持一份，任一侧单改即分叉。"""
    for rel in (*WRAPPERS, ".gitignore.tmpl"):
        assert (HF / rel).read_bytes() == (REMOTION / rel).read_bytes(), rel


def test_shared_paths_keep_the_same_class():
    """工作区登记表按档位并集校验路径（verify_skeleton.union_classes）：同一路径在
    两份模板里档位不同，登记的指纹口径就有歧义。"""

    def by_path(template: Path) -> dict[str, str]:
        return {rel: c for c, rels in classes(template).items() for rel in rels}

    hf, rm = by_path(HF), by_path(REMOTION)
    clash = {
        rel: (rm[rel], hf[rel]) for rel in hf.keys() & rm.keys() if hf[rel] != rm[rel]
    }
    assert not clash, f"共有路径档位不一致（remotion, hyperframes）：{clash}"


def test_timing_constants_match_remotion_template():
    assert (HF / "video/src/timing.json").read_bytes() == (
        REMOTION / "video/src/timing.json"
    ).read_bytes()


def test_seeded_theme_defines_every_token_the_frozen_chrome_reads():
    """seeded 的 theme.css 被 frozen chrome 消费：缺 token 时 scaffold 出的新集字幕
    与进度条直接透明，而漂移门照样报 0 处（同 theme.ts 的先例）。"""
    chrome = (HF / "video/chrome/vv-chrome.css").read_text(encoding="utf-8")
    runtime = (HF / "video/chrome/vv-runtime.js").read_text(encoding="utf-8")
    used = set(re.findall(r"var\(--([a-z][a-z0-9-]*)", chrome))
    used |= set(re.findall(r'cssVar\("--([a-z][a-z0-9-]*)"\)', runtime))
    used = {u for u in used if not u.startswith("vv-")}  # 字体栈由 chrome 自己定义
    theme = (HF / "video/src/design/theme.css").read_text(encoding="utf-8")
    defined = set(re.findall(r"^\s*--([a-z][a-z0-9-]*):", theme, re.MULTILINE))
    assert used and used <= defined, (
        f"theme.css 缺 chrome 读取的 token：{used - defined}"
    )


def test_base_tokens_match_remotion_theme():
    """底座 token 与 Remotion theme.ts 同值：同一频道两种引擎的集不该底色不同。"""
    import qa_frames

    rm = qa_frames.theme_colors(REMOTION / "video/src/design/theme.ts.tmpl")
    hf = qa_frames.theme_colors(HF / "video/src/design/theme.css")
    base = ("bg", "panel", "panelBorder", "text", "dim", "danger", "ok")
    assert {k: hf.get(k) for k in base} == {k: rm.get(k) for k in base}


def test_font_faces_use_postscript_names_per_weight():
    """字重修复的判据（审计 spike 里 600 字重没生效）：每个 @font-face 只指一个字重，
    src 一律 local()，族名是自有名（不在 HyperFrames 的系统族替换表里）。"""
    css = (HF / "video/chrome/vv-chrome.css").read_text(encoding="utf-8")
    faces = re.findall(r"@font-face\s*\{([^}]*)\}", css)
    assert len(faces) >= 10
    for face in faces:
        fam = re.search(r'font-family:\s*"([^"]+)"', face).group(1)
        assert fam in {"VV Sans", "VV Serif", "VV Mono"}, face
        assert "font-weight:" in face and "url(" not in face, face
        assert re.findall(r'local\("[A-Za-z-]+"\)', face), face
    weights = re.findall(r'"VV Sans"; font-weight: ([0-9 ]+);', css)
    assert "500" in weights and "600 900" in weights


def test_package_pins_hyperframes_exactly():
    pkg = json.loads((HF / "video/package.json.tmpl").read_text(encoding="utf-8"))
    pin = pkg["dependencies"]["hyperframes"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", pin), f"须精确钉版：{pin}"
    lock = (HF / "video/pnpm-lock.yaml").read_text(encoding="utf-8")
    assert f"specifier: {pin}" in lock and f"version: {pin}" in lock


def test_vendored_gsap_matches_its_license_note():
    import hashlib

    digest = hashlib.sha256((HF / "video/vendor/gsap.min.js").read_bytes()).hexdigest()
    note = (HF / "video/vendor/GSAP-LICENSE.md").read_text(encoding="utf-8")
    head = (HF / "video/vendor/gsap.min.js").read_text(encoding="utf-8")[:200]
    version = re.search(r"GSAP (\d+\.\d+\.\d+)", head).group(1)
    assert digest in note and f"gsap@{version}" in note


# ── 2. 编译器 ──────────────────────────────────────────────────────────────

ITEMS = [
    ("p0-01", "P0", "第一句。", 2.41),
    ("p0-02", "P0", "第二句带 <script>alert(1)</script> 字样。", 1.733),
    ("p1-01", "P1", "第三句。", 3.0),
    ("p1-02", "P1", "第四句。", 0.95),
]

SCENE = """<template id="{sid}-template">
  <div data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div class="t">{sid}</div>
    <style>[data-composition-id="{sid}"] .t {{ font-family: var(--vv-sans); }}</style>
    <script>VV.scene("{sid}", ({{ tl, q, w }}) => {{ tl.from(q(".t"), {{ opacity: 0 }}, w('{first}').start); }});</script>
  </div>
</template>
"""


def hf_episode(tmp_path: Path, items=ITEMS, chapters=True) -> Path:
    """最小 HF 集：模板里编译器要读的文件 + manifest + 空 mp3 + 每幕一个子合成。"""
    root = tmp_path / "ep"
    for rel in (
        "video/chrome/vv-chrome.css",
        "video/chrome/vv-runtime.js",
        "video/src/timing.json",
        "video/src/design/theme.css",
    ):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HF / rel, root / rel)
    (root / "pipeline.toml").write_text(
        '[render]\nengine = "hyperframes"\n', encoding="utf-8"
    )
    audio = root / "video/public/audio"
    audio.mkdir(parents=True)
    (audio / "manifest.json").write_text(
        json.dumps(
            [
                {"id": i, "scene": s, "text": t, "durationSec": d}
                for i, s, t, d in items
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    for i, *_ in items:
        (audio / f"{i}.mp3").write_bytes(b"")
    scenes = list(dict.fromkeys(s for _, s, _, _ in items))
    (root / "video/src/chapters.json").write_text(
        json.dumps(
            [{"scene": s, "title": f"第 {s} 幕 </script>"} for s in scenes]
            if chapters
            else [],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    comp = root / "video/compositions"
    comp.mkdir()
    for s in scenes:
        first = next(i for i, sc, _, _ in items if sc == s)
        (comp / f"{s}.html").write_text(
            SCENE.format(sid=s, first=first), encoding="utf-8"
        )
    return root


def _attrs(doc: str, element_id: str) -> dict[str, str]:
    tag = re.search(rf'<[a-z]+ id="{re.escape(element_id)}"[^>]*>', doc).group(0)
    return dict(re.findall(r'(data-[a-z-]+)="([^"]*)"', tag))


def _vv(doc: str) -> dict:
    raw = re.search(r"window\.__VV__ = (\{.*?\});</script>", doc).group(1)
    return json.loads(raw)


def test_compile_carries_timeline_frames_exactly(tmp_path):
    import hf_compile
    from timeline import compute, load_constants, total_duration_in_frames

    root = hf_episode(tmp_path)
    doc, summary = hf_compile.build_index(root)
    items = json.loads(
        (root / "video/public/audio/manifest.json").read_text(encoding="utf-8")
    )
    c = load_constants(root)
    fps = c["fps"]
    rows = compute(items, c)
    total = total_duration_in_frames(items, c)
    assert summary["total_frames"] == total
    assert float(_attrs(doc, "main")["data-duration"]) == total / fps
    media = {it["id"]: it["durationSec"] for it in items}
    for r in rows:
        a, b = r["fromFrame"], r["fromFrame"] + r["durationInFrames"]
        sub = _attrs(doc, "vv-sub-" + r["id"])
        start, dur = float(sub["data-start"]), float(sub["data-duration"])
        assert start == a / fps
        assert start + dur == b / fps, (r["id"], start, dur)
        # 音频槽 = mp3 实测时长（不含句间停顿），起点与字幕同帧、不越出句窗
        aud = _attrs(doc, "vv-audio-" + r["id"])
        assert float(aud["data-start"]) == a / fps
        assert float(aud["data-duration"]) == round(media[r["id"]], 3)
        assert float(aud["data-start"]) + float(aud["data-duration"]) <= b / fps
    vv = _vv(doc)
    assert vv["total"] == total and vv["fps"] == fps
    assert [s["scene"] for s in vv["scenes"]] == ["P0", "P1"]
    p1 = vv["scenes"][1]
    assert p1["from"] == rows[2]["fromFrame"]
    assert p1["from"] + p1["dur"] == rows[3]["fromFrame"] + rows[3]["durationInFrames"]
    host = _attrs(doc, "vv-scene-P1")
    assert host["data-composition-src"] == "compositions/P1.html"
    assert float(host["data-start"]) == p1["from"] / fps


def test_compile_is_deterministic_and_escapes_text(tmp_path):
    import hf_compile

    root = hf_episode(tmp_path)
    doc1, _ = hf_compile.build_index(root)
    doc2, _ = hf_compile.build_index(root)
    assert doc1 == doc2
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in doc1
    assert "<script>alert" not in doc1
    # 章节标题里的 </script> 不能提前闭合注入脚本块
    assert doc1.count("</script>") == 4  # gsap、__VV__、vv-runtime、boot
    assert "第一句</div>" in doc1  # 字幕剥句尾「。」


def test_compile_omits_progress_strip_without_chapters(tmp_path):
    import hf_compile

    doc, _ = hf_compile.build_index(hf_episode(tmp_path, chapters=False))
    assert 'id="vv-progress"' not in doc


@pytest.mark.parametrize(
    ("mutate", "needle"),
    [
        (
            lambda r: (r / "video/compositions/P1.html").unlink(),
            "缺 video/compositions/P1.html",
        ),
        (
            lambda r: (r / "video/compositions/P0.html").write_text(
                '<div data-composition-id="P0"><style>.a { font-family: "PingFang SC"; }</style></div>',
                encoding="utf-8",
            ),
            "P0.html:1 直写系统字体族 PingFang",
        ),
        (
            lambda r: (r / "video/compositions/P0.html").write_text(
                "<div></div>", encoding="utf-8"
            ),
            'data-composition-id="P0"',
        ),
        (lambda r: (r / "video/public/audio/p1-02.mp3").unlink(), "缺音频 1 句（p1-02"),
    ],
)
def test_compile_names_each_contract_violation(tmp_path, mutate, needle):
    import hf_compile

    root = hf_episode(tmp_path)
    mutate(root)
    with pytest.raises(hf_compile.CompileError, match=re.escape(needle)):
        hf_compile.build_index(root)


def test_compile_rejects_unsafe_scene_id(tmp_path):
    """幕 id 会拼进 compositions/<幕>.html：路径段必须在读文件之前被拒。"""
    import hf_compile

    root = hf_episode(tmp_path, items=[("p0-01", "../x", "句。", 1.0)])
    with pytest.raises(hf_compile.CompileError, match="非法字符"):
        hf_compile.build_index(root)


def test_compile_rejects_non_contiguous_scene(tmp_path):
    import hf_compile

    items = [ITEMS[0], ITEMS[2], ("p0-03", "P0", "回到第一幕。", 1.0)]
    with pytest.raises(hf_compile.CompileError, match="不连续"):
        hf_compile.build_index(hf_episode(tmp_path, items=items))


def test_span_boundaries_are_tight_in_double():
    """边界帧判据：start + dur 不越过 b/fps，且再大一个 ulp 就越过（按秒判可见时
    第 b 帧隐、第 b-1 帧显）；绝大多数区间恰好相等。"""
    import math

    import hf_compile

    exact = total = 0
    for fps in (24, 25, 30, 60):
        for a in range(0, 4000, 37):
            for d in (1, 7, 29, 31, 97, 301):
                start, dur = map(float, hf_compile.span(a, a + d, fps))
                end = (a + d) / fps
                assert start == a / fps
                assert start + dur <= end < start + math.nextafter(dur, math.inf)
                assert (a + d - 1) / fps < start + dur
                exact += start + dur == end
                total += 1
    assert exact / total > 0.9


def test_write_index_reports_failure_without_writing(tmp_path, capsys):
    import hf_compile

    root = hf_episode(tmp_path)
    (root / "video/compositions/P0.html").unlink()
    assert hf_compile.write_index(root) == 1
    assert not (root / "video/index.html").exists()
    assert "FAIL hf_compile" in capsys.readouterr().err


# ── 3. 编排分派 ────────────────────────────────────────────────────────────


def test_scaffold_default_is_byte_identical_to_explicit_remotion(tmp_path):
    ws = flat_ws(tmp_path)
    assert run(SCAFFOLD, "a-ep", "--title", "甲", cwd=ws).returncode == 0
    r = run(SCAFFOLD, "b-ep", "--title", "甲", "--engine", "remotion", cwd=ws)
    assert r.returncode == 0, r.stdout + r.stderr

    def tree(slug: str) -> dict[str, bytes]:
        d = ws / "episodes" / slug
        return {
            p.relative_to(d).as_posix(): p.read_bytes().replace(slug.encode(), b"SLUG")
            for p in sorted(d.rglob("*"))
            if p.is_file()
        }

    assert tree("a-ep") == tree("b-ep")


def test_scaffold_hyperframes_episode_passes_the_gate(tmp_path):
    ws = flat_ws(tmp_path)
    r = run(SCAFFOLD, "hf-ep", "--title", "试点", "--engine", "hyperframes", cwd=ws)
    assert r.returncode == 0, r.stdout + r.stderr
    dest = ws / "episodes" / "hf-ep"
    assert (dest / "video/compositions").is_dir()
    assert not (dest / "compositions-EXAMPLE.html.txt").exists()
    for rel in ("pipeline.toml", "README.md", "video/package.json"):
        assert "{{" not in (dest / rel).read_text(encoding="utf-8"), rel
    assert "模板钉 hyperframes" in r.stdout
    import config

    assert config.render_engine(dest) == "hyperframes"
    _cfg, _origin, fails, _warns = config.load(dest, required=True)
    assert not fails, fails
    register(ws, {"s": ["hf-ep"]})
    v = run(VERIFY, "--strict", cwd=ws)
    assert v.returncode == 0, v.stdout + v.stderr
    assert "hyperframes 集模板" in v.stdout and "未登记漂移 0 处" in v.stdout


def test_gate_detects_drift_in_hf_chrome(tmp_path):
    """正控：HF 集改 frozen 的 vv-runtime.js，门必须红（拿 HF 模板比，而不是 Remotion）。"""
    ws = flat_ws(tmp_path)
    for slug in ("hf-a", "hf-b"):
        r = run(SCAFFOLD, slug, "--title", "x", "--engine", "hyperframes", cwd=ws)
        assert r.returncode == 0
    js = ws / "episodes/hf-b/video/chrome/vv-runtime.js"
    js.write_text(js.read_text(encoding="utf-8") + "\n// drift\n", encoding="utf-8")
    register(ws, {"s": ["hf-a", "hf-b"]})
    v = run(VERIFY, "--strict", cwd=ws)
    assert v.returncode == 1, v.stdout
    assert "video/chrome/vv-runtime.js" in v.stdout


@pytest.mark.parametrize(
    "corrupt",
    [
        lambda t: t.write_text(
            t.read_text(encoding="utf-8") + "\n[narration]\nx = 1\n", encoding="utf-8"
        ),
        # 第四轮评审 M1：非 UTF-8 原先落进 ENGINE 行、不带路径、计未登记；TOML 规范只认 UTF-8
        lambda t: t.write_bytes(t.read_text(encoding="utf-8").encode("utf-16")),
    ],
    ids=["toml-syntax", "not-utf8"],
)
def test_gate_reports_broken_toml_as_config_error_not_drift(tmp_path, corrupt):
    """建议 9：pipeline.toml 解析不了（语法错、非 UTF-8）单列为配置错误、点名文件，不计未登记漂移；
    --strict 仍失败。"""
    ws = flat_ws(tmp_path)
    for slug in ("rm-a", "rm-b"):
        assert run(SCAFFOLD, slug, "--title", "x", cwd=ws).returncode == 0
    toml = ws / "episodes/rm-b/pipeline.toml"
    corrupt(toml)
    register(ws, {"s": ["rm-a", "rm-b"]})
    v = run(VERIFY, cwd=ws)
    assert v.returncode == 0, v.stdout + v.stderr
    assert "ENGINE" not in v.stdout, v.stdout
    assert "TOML rm-b" in v.stdout and str(toml) in v.stdout, v.stdout
    assert "未登记漂移 0 处" in v.stdout and "解析失败 1 集" in v.stdout, v.stdout
    assert run(VERIFY, "--strict", cwd=ws).returncode == 1


@pytest.fixture
def full_ffmpeg(tmp_path, monkeypatch):
    bindir = tmp_path / "ffbin"
    bindir.mkdir()
    for name in ("ffmpeg", "ffprobe"):
        (bindir / name).write_text("#!/bin/sh\n", encoding="utf-8")
    monkeypatch.setenv("VIBE_VIDEO_FFMPEG", str(bindir / "ffmpeg"))
    return bindir


def test_render_hf_compiles_lints_then_renders(tmp_path, monkeypatch, full_ffmpeg):
    import hf_compile
    import pipeline

    root = make_sketch(hf_episode(tmp_path))
    (root / "video/node_modules").mkdir()
    calls: list[tuple[list[str], dict | None]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None, env=None: calls.append((cmd, env)) or 0
    )
    compiled: list[Path] = []
    monkeypatch.setattr(hf_compile, "write_index", lambda r: compiled.append(r) or 0)

    assert pipeline.cmd_render(root, {}, final=False, langs=["zh"]) == 0
    assert compiled == [root]
    (lint, env), (render, env2) = calls
    assert lint[1:] == ["lint", "."]
    assert render[1:3] == ["render", "."]
    assert render[render.index("--output") + 1] == str(root / "out" / "draft.mp4")
    assert render[-2:] == ["--quality", "draft"]
    for e in (env, env2):
        assert (
            e["HYPERFRAMES_NO_TELEMETRY"] == "1" and e["HYPERFRAMES_SKIP_SKILLS"] == "1"
        )
        assert e["HYPERFRAMES_FFMPEG_PATH"] == str(full_ffmpeg / "ffmpeg")
        assert e["HYPERFRAMES_FFPROBE_PATH"] == str(full_ffmpeg / "ffprobe")

    calls.clear()
    assert pipeline.cmd_render(root, {}, final=True, langs=["zh"]) == 0
    assert "--quality" not in calls[-1][0]
    assert calls[-1][0][calls[-1][0].index("--output") + 1].endswith("out/final.mp4")


def test_render_hf_stops_when_lint_fails(tmp_path, monkeypatch, full_ffmpeg):
    import hf_compile
    import pipeline

    root = hf_episode(tmp_path)
    (root / "video/node_modules").mkdir()
    seen: list[list[str]] = []
    monkeypatch.setattr(
        pipeline,
        "run",
        lambda cmd, cwd=None, env=None: seen.append(cmd) or (1 if "lint" in cmd else 0),
    )
    monkeypatch.setattr(hf_compile, "write_index", lambda r: 0)
    assert pipeline.cmd_render(root, {}, final=False, langs=["zh"]) == 1
    assert len(seen) == 1


def test_render_hf_rejects_non_primary_language(tmp_path, monkeypatch):
    import pipeline

    monkeypatch.setattr(pipeline, "run", lambda *a, **k: pytest.fail("不该启动子进程"))
    assert pipeline.render_hyperframes(hf_episode(tmp_path), False, "en") == 2


def test_render_hf_without_full_ffmpeg_exits_loudly(tmp_path, monkeypatch):
    import pipeline

    monkeypatch.delenv("VIBE_VIDEO_FFMPEG", raising=False)
    monkeypatch.setattr(pipeline, "run", lambda *a, **k: pytest.fail("不该启动子进程"))
    with pytest.raises(SystemExit, match="VIBE_VIDEO_FFMPEG"):
        pipeline.render_hyperframes(hf_episode(tmp_path), False, "zh")


def test_qa_check_on_hf_draft_uses_full_resolution(tmp_path, monkeypatch):
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    hf = hf_episode(tmp_path)
    assert pipeline.cmd_qa(hf, {}, "out/draft.mp4", ["P0"], None, [], True, None) == 0
    assert commands[-1][commands[-1].index("--scale") + 1] == "1.0"
    rm = tmp_path / "rm"
    rm.mkdir()
    assert pipeline.cmd_qa(rm, {}, "out/draft.mp4", ["P0"], None, [], True, None) == 0
    assert commands[-1][commands[-1].index("--scale") + 1] == "0.5"


def test_all_hint_uses_same_qa_scale_as_cmd_qa(tmp_path, monkeypatch, capsys):
    """all 草渲后的提示命令与 cmd_qa 同一折算：HF 集打 1.0（改前写死 draft_scale，打 0.5）。"""
    import pipeline

    for step in ("cmd_build", "cmd_check", "cmd_tts", "cmd_captions", "cmd_render"):
        monkeypatch.setattr(pipeline, step, lambda *a, **k: 0)
    cfg = {"tts": {"engine": "edge"}}
    assert pipeline.cmd_all(hf_episode(tmp_path), cfg) == 0
    out = capsys.readouterr().out
    assert "--scale 1.0   # 草渲像素折算" in out and "--scale 0.5" not in out
    rm = tmp_path / "rm"
    rm.mkdir()
    assert pipeline.cmd_all(rm, cfg) == 0
    assert "--scale 0.5   # 草渲像素折算" in capsys.readouterr().out


def test_doctor_flags_missing_full_ffmpeg(tmp_path, monkeypatch, capsys):
    import pipeline

    monkeypatch.delenv("VIBE_VIDEO_FFMPEG", raising=False)
    assert pipeline._doctor_hyperframes() is False
    assert "缺完整 ffmpeg" in capsys.readouterr().out


def test_tempo_audio_uses_full_ffmpeg_for_hf(tmp_path, full_ffmpeg):
    import tempo_audio

    assert tempo_audio.find_ffmpeg(hf_episode(tmp_path), None) == [
        str(full_ffmpeg / "ffmpeg")
    ]
    assert tempo_audio.find_ffmpeg(hf_episode(tmp_path / "o"), "/x/ffmpeg") == [
        "/x/ffmpeg"
    ]


# ── 内容门对 HF 集同样生效 ───────────────────────────────────────────────────


def test_check_scenes_reads_compositions(tmp_path):
    import check_script

    root = hf_episode(tmp_path)
    files = check_script.scene_files(root)
    assert [f.name for f in files] == ["P0.html", "P1.html"]
    msgs: list[str] = []
    beats = [("0-A", "p0-01", "p0-01", ""), ("1-A", "p1-01", "p1-02", "")]
    check_script.check_scenes(root, beats, msgs, known_ids={i for i, *_ in ITEMS})
    # P0.html 的 w('p0-01') 对上 0-A；P1.html 只写了 w('p1-01')，两个方向各报一条
    assert msgs == [
        "WARN 分镜区间 p1-01..p1-02 未在场景代码中找到对应 beatWindow/w 调用",
        "WARN 场景代码区间 p1-01..p1-01 未在分镜表中登记（分镜陈旧）",
    ]


def test_subtitle_width_gate_applies_to_hf(tmp_path):
    import check_script

    root = hf_episode(tmp_path)
    msgs: list[str] = []
    long_text = "长" * 51
    check_script.check_subtitle_width(root, [{"id": "p0-01", "text": long_text}], msgs)
    assert msgs and msgs[0].startswith("FAIL 句 p0-01 全角当量 51.0")


def test_theme_contrast_gate_reads_theme_css(tmp_path):
    import qa_frames

    root = hf_episode(tmp_path)
    css = root / "video/src/design/theme.css"
    css.write_text(
        css.read_text(encoding="utf-8").replace(
            "/* --concept: #RRGGBB; */",
            "--concept: #333844;\n  --concept-deep: #222222;",
        ),
        encoding="utf-8",
    )
    colors = qa_frames.theme_colors(css)
    assert colors["panelBorder"] == "#2A3242" and colors["conceptDeep"] == "#222222"
    msgs: list[str] = []
    qa_frames.check_theme(root, msgs)
    assert [m.split()[1] for m in msgs] == ["concept"]  # *Deep 与容器色不判


# ── 真渲染（默认跳过）─────────────────────────────────────────────────────


@pytest.mark.skipif(
    os.environ.get("VIBE_VIDEO_HF_E2E") != "1",
    reason="真渲染端到端：VIBE_VIDEO_HF_E2E=1 且 VIBE_VIDEO_FFMPEG 指向完整 ffmpeg 时运行",
)
def test_e2e_hf_render_is_deterministic(tmp_path):
    ws = flat_ws(tmp_path)
    r = run(SCAFFOLD, "hf-e2e", "--title", "端到端", "--engine", "hyperframes", cwd=ws)
    assert r.returncode == 0, r.stdout + r.stderr
    root = ws / "episodes" / "hf-e2e"
    ffmpeg = os.environ["VIBE_VIDEO_FFMPEG"]
    audio = root / "video/public/audio"
    audio.mkdir(parents=True)
    items = [("p0-01", "P0", "第一句。", 1.2), ("p1-01", "P1", "第二句。", 1.4)]
    for i, (sid, *_rest, dur) in enumerate(items):
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"sine=frequency={440 + 110 * i}:duration={dur}",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "64k",
                str(audio / f"{sid}.mp3"),
            ],
            check=True,
        )
    (audio / "manifest.json").write_text(
        json.dumps(
            [
                {"id": a, "scene": b, "text": c, "durationSec": d}
                for a, b, c, d in items
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    for sid, first in (("P0", "p0-01"), ("P1", "p1-01")):
        (root / f"video/compositions/{sid}.html").write_text(
            SCENE.format(sid=sid, first=first), encoding="utf-8"
        )
    env = {**os.environ}
    cmd = [
        sys.executable,
        str(SCRIPTS / "pipeline.py"),
        "--project",
        str(root),
        "render",
    ]
    digests = []
    for _ in range(2):
        p = subprocess.run(
            cmd, capture_output=True, text=True, env=env, cwd=ws, timeout=900
        )
        assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
        import hashlib

        digests.append(hashlib.md5((root / "out/draft.mp4").read_bytes()).hexdigest())
    assert digests[0] == digests[1]
