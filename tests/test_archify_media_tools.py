"""archify 录制链按目标集引擎取 ffmpeg（I-146）：HF 集取完整构建、不借别的集，Remotion 集零变化。

record_archify / record_archify_all 模块顶部 import playwright，被测路径零 playwright
消费：沿用 test_record_archify_locator 的最小 stub + 子进程驱动，默认依赖集下真跑。
archify_lead 只依赖 pillow，进程内直测。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import archify_lead

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
HF_TOML = '[render]\nengine = "hyperframes"\n'
VIEWS = [{"id": "c1", "label": "章节一", "focus": []}]


def _stub_playwright(tmp_path: Path) -> Path:
    pkg = tmp_path / "stubs" / "playwright"
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "sync_api.py").write_text(
        "def sync_playwright():\n    raise NotImplementedError('stub')\n",
        encoding="utf-8",
    )
    return tmp_path / "stubs"


def _touch(p: Path) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("#!/bin/sh\n", encoding="utf-8")
    return p


def _workspace(tmp_path: Path, *, remotion_ep: bool) -> tuple[Path, Path]:
    """工作区 + 一个 HF 集（ep-hf）；remotion_ep 时另放一集装好 remotion CLI 的 Remotion 集。"""
    ws = tmp_path / "ws"
    (ws / "episodes" / "ep-hf" / "video").mkdir(parents=True)
    (ws / ".vibe-video-root").write_text("", encoding="utf-8")
    (ws / "episodes" / "ep-hf" / "pipeline.toml").write_text(HF_TOML, encoding="utf-8")
    if remotion_ep:
        _touch(
            ws / "episodes" / "ep-rm" / "video" / "node_modules" / ".bin" / "remotion"
        )
    return ws, ws / "episodes" / "ep-hf"


def _full_ffmpeg(tmp_path: Path) -> Path:
    _touch(tmp_path / "ffbin" / "ffprobe")
    return _touch(tmp_path / "ffbin" / "ffmpeg")


def _run(tmp_path: Path, ws: Path, args: list[str], ffmpeg: Path | None):
    env = {
        **os.environ,
        "VIBE_VIDEO_WORKSPACE": str(ws),
        "PYTHONPATH": os.pathsep.join([str(_stub_playwright(tmp_path)), str(SCRIPTS)]),
    }
    env.pop("VIBE_VIDEO_FFMPEG", None)
    if ffmpeg is not None:
        env["VIBE_VIDEO_FFMPEG"] = str(ffmpeg)
    return subprocess.run(
        [sys.executable, *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=tmp_path,
        env=env,
    )


def _tools(tmp_path: Path, ws: Path, project: Path | None, ffmpeg: Path | None):
    arg = "None" if project is None else repr(str(project))
    driver = (
        "import json, pathlib, record_archify as ra; "
        f"p = {arg}; t = ra.media_tools(None if p is None else pathlib.Path(p)); "
        "print(json.dumps(None if t is None else "
        "[t.ffmpeg, t.ffprobe, None if t.cwd is None else str(t.cwd)]))"
    )
    return _run(tmp_path, ws, ["-c", driver], ffmpeg)


def test_hf_project_uses_full_ffmpeg_not_another_episode(tmp_path):
    """工作区里有装好的 Remotion 集也不借：HF 集只认 VIBE_VIDEO_FFMPEG（改前恒借 ep-rm）。"""
    ws, hf = _workspace(tmp_path, remotion_ep=True)
    ff = _full_ffmpeg(tmp_path)
    r = _tools(tmp_path, ws, hf, ff)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [[str(ff)], [str(ff.with_name("ffprobe"))], None]


def test_hf_project_without_full_ffmpeg_fails_loud(tmp_path):
    ws, hf = _workspace(tmp_path, remotion_ep=True)
    r = _tools(tmp_path, ws, hf, None)
    assert r.returncode == 1
    assert "VIBE_VIDEO_FFMPEG" in r.stderr and "ep-rm" not in r.stdout


def test_remotion_project_ignores_full_ffmpeg_env(tmp_path):
    """Remotion 集与未给 project 时逐字沿用 find_remotion()：设了 VIBE_VIDEO_FFMPEG 也不读。"""
    ws, _hf = _workspace(tmp_path, remotion_ep=True)
    rm = ws / "episodes" / "ep-rm"
    exe = str(rm / "video" / "node_modules" / ".bin" / "remotion")
    want = [[exe, "ffmpeg"], [exe, "ffprobe"], str(rm / "video")]
    ff = _full_ffmpeg(tmp_path)
    for project in (rm, None):
        r = _tools(tmp_path, ws, project, ff)
        assert r.returncode == 0, r.stderr
        assert json.loads(r.stdout) == want


def test_recorder_rejects_missing_project_dir(tmp_path):
    """--project 拼错不得静默落回借 Remotion 集的旧路径。"""
    ws, _hf = _workspace(tmp_path, remotion_ep=True)
    src = tmp_path / "a.html"
    src.write_text("<html></html>", encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    args = [
        str(SCRIPTS / "record_archify.py"),
        str(src),
        "/dev/null",
        str(out / "a.json"),
        "--mode",
        "chapter",
        "--out-dir",
        str(out),
        "--project",
        str(tmp_path / "typo"),
    ]
    r = _run(tmp_path, ws, args, None)
    assert r.returncode == 1
    assert "--project 不是目录" in r.stderr


def _hf_archify_site(tmp_path: Path) -> tuple[Path, Path]:
    """纯 HF 工作区（没有任何 Remotion 集）+ 一张可录的图。"""
    ws, hf = _workspace(tmp_path, remotion_ep=False)
    html = ws / "archify-html" / "a.html"
    html.parent.mkdir()
    html.write_text(
        '<html><body><script id="archify-guided-views-data" type="application/json">'
        + json.dumps(VIEWS)
        + "</script><svg/></body></html>",
        encoding="utf-8",
    )
    views = hf / "video" / "public" / "archify" / "views" / "a.json"
    views.parent.mkdir(parents=True)
    views.write_text(json.dumps(VIEWS), encoding="utf-8")
    return ws, hf


def test_batch_preflight_pure_hf_workspace(tmp_path):
    """纯 HF 工作区：设了完整 ffmpeg 预检放行（改前报「未找到任何集的 remotion」）；未设即 FAIL。"""
    ws, hf = _hf_archify_site(tmp_path)
    args = [str(SCRIPTS / "record_archify_all.py"), "--project", str(hf), "--dry-run"]
    ok = _run(tmp_path, ws, args, _full_ffmpeg(tmp_path))
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "预演 1" in ok.stdout and "remotion" not in ok.stderr
    bad = _run(tmp_path, ws, args, None)
    assert bad.returncode == 1
    assert "VIBE_VIDEO_FFMPEG" in bad.stderr


def test_batch_reuse_path_forwards_project(tmp_path):
    """复用浏览器路径把 project 交给录制函数：漏传会让 HF 集静默回落借 Remotion 集。"""
    ws, hf = _hf_archify_site(tmp_path)
    driver = (
        "import pathlib, record_archify_all as raa\n"
        "class B:\n"
        "    def is_connected(self): return True\n"
        "    def close(self): pass\n"
        "class C:\n"
        "    def launch(self, **kw): return B()\n"
        "seen = []\n"
        "def spy(b, html, sidecar, **kw): seen.append(kw.get('project'))\n"
        f"p = pathlib.Path({str(hf)!r})\n"
        "task = {'slug': 'a', 'html': p / 'a.html', 'sidecar': p / 'a.json',\n"
        "        'out_dir': p, 'project': p}\n"
        "raa.run_batch_reusing_browser(C(), [task], record_fn=spy)\n"
        "print(seen)\n"
    )
    r = _run(tmp_path, ws, ["-c", driver], None)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == repr([hf])


def test_lead_ffmpeg_by_engine(tmp_path, monkeypatch):
    """场记板测定：HF 集取完整构建，Remotion 集仍取本集 video/ 下的 remotion。"""
    hf = tmp_path / "ep-hf"
    hf.mkdir()
    (hf / "pipeline.toml").write_text(HF_TOML, encoding="utf-8")
    ff = _full_ffmpeg(tmp_path)
    monkeypatch.setenv("VIBE_VIDEO_FFMPEG", str(ff))
    assert archify_lead.ffmpeg_cmd(hf) == ([str(ff)], None)

    rm = tmp_path / "ep-rm"
    exe = _touch(rm / "video" / "node_modules" / ".bin" / "remotion")
    assert archify_lead.ffmpeg_cmd(rm) == ([str(exe), "ffmpeg"], rm / "video")
    with pytest.raises(SystemExit, match="先 pnpm install"):
        archify_lead.ffmpeg_cmd(tmp_path / "ep-bare")
