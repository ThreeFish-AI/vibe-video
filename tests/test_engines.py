"""渲染引擎分派面（I-146）：`render.engine` 取值域与 ffmpeg 解析。

存量零行为变化的担保落在两处：缺键与显式 remotion 都解析成 remotion；Remotion 集
恒用 remotion 内置 ffmpeg，设了 `VIBE_VIDEO_FFMPEG` 也不读。只有 hyperframes 集走
完整 ffmpeg，且未设、不是文件、缺同目录 ffprobe 都大声退出。
"""

from __future__ import annotations

from pathlib import Path

import pytest

import config  # noqa: E402 - conftest 已注入 scripts/
import engines  # noqa: E402

REMOTION_FFMPEG = ["pnpm", "exec", "remotion", "ffmpeg"]


def _episode(base: Path, engine: str | None = None) -> Path:
    base.mkdir(parents=True)
    if engine is not None:
        (base / "pipeline.toml").write_text(
            f'[render]\nengine = "{engine}"\n', encoding="utf-8"
        )
    return base


def test_render_engine_defaults_to_schema_value(tmp_path):
    root = _episode(tmp_path / "ep")
    assert config.render_engine(root) == config.default("render.engine") == "remotion"


def test_render_engine_reads_declared_value(tmp_path):
    assert config.render_engine(_episode(tmp_path / "ep", "hyperframes")) == (
        "hyperframes"
    )


def test_render_engine_rejects_unknown_value(tmp_path):
    with pytest.raises(ValueError, match="render.engine"):
        config.render_engine(_episode(tmp_path / "ep", "hyperframe"))


def test_render_engine_names_the_file_when_not_utf8(tmp_path):
    """非 UTF-8 的 pipeline.toml（如编辑器存成 UTF-16）归 ConfigSyntaxError 并带路径（第四轮评审 M1）。"""
    root = _episode(tmp_path / "ep")
    (root / "pipeline.toml").write_bytes(
        '[render]\nengine = "remotion"\n'.encode("utf-16")
    )
    with pytest.raises(config.ConfigSyntaxError, match="UTF-8") as err:
        config.render_engine(root)
    assert str(root / "pipeline.toml") in str(err.value)


def test_validate_flags_unknown_engine(tmp_path):
    raw = {"render": {"engine": "blender"}}
    cfg, _origin = config.resolve(raw)
    fails, _warns = config.validate(cfg, raw, tmp_path, {"render"})
    assert any("render.engine" in f for f in fails), fails


def test_remotion_episodes_keep_bundled_ffmpeg_even_with_env(tmp_path, monkeypatch):
    monkeypatch.setenv(engines.FFMPEG_ENV, "/nonexistent/ffmpeg")
    assert engines.ffmpeg_cmd(_episode(tmp_path / "a")) == REMOTION_FFMPEG
    assert engines.ffmpeg_cmd(_episode(tmp_path / "b", "remotion")) == REMOTION_FFMPEG


def test_hyperframes_ffmpeg_requires_env(tmp_path, monkeypatch):
    monkeypatch.delenv(engines.FFMPEG_ENV, raising=False)
    with pytest.raises(SystemExit, match=engines.FFMPEG_ENV):
        engines.ffmpeg_cmd(_episode(tmp_path / "ep", "hyperframes"))


def test_hyperframes_ffmpeg_rejects_non_file(tmp_path, monkeypatch):
    monkeypatch.setenv(engines.FFMPEG_ENV, str(tmp_path / "missing" / "ffmpeg"))
    with pytest.raises(SystemExit, match="不是文件"):
        engines.ffmpeg_cmd(_episode(tmp_path / "ep", "hyperframes"))


def test_hyperframes_ffmpeg_uses_env_and_sibling_ffprobe(tmp_path, monkeypatch):
    bindir = tmp_path / "bin"
    bindir.mkdir()
    ff = bindir / "ffmpeg"
    ff.write_text("", encoding="utf-8")
    monkeypatch.setenv(engines.FFMPEG_ENV, str(ff))
    assert engines.ffmpeg_cmd(_episode(tmp_path / "ep", "hyperframes")) == [str(ff)]
    with pytest.raises(SystemExit, match="ffprobe"):
        engines.full_ffprobe()
    (bindir / "ffprobe").write_text("", encoding="utf-8")
    assert engines.full_ffprobe() == bindir / "ffprobe"


def test_unknown_engine_exits_instead_of_falling_back(tmp_path):
    with pytest.raises(SystemExit, match="render.engine"):
        engines.ffmpeg_cmd(_episode(tmp_path / "ep", "unity"))


def test_templates_cover_every_declared_engine():
    assert set(engines.TEMPLATES) == set(config.RENDER_ENGINES)
    assert engines.TEMPLATES["remotion"].name == "video-skeleton"
