"""引擎分派收到单点（I-146 评审建议 5、6、7）：事实表在 engines.ENGINES，调用方查字段或经 engines.pick 分派。

结构门：scripts/ 下除 engines.py 与 config.py（取值域与默认值的家）外，不得拿引擎名字面量做比较、下标或
字典键，否则就是第二个分派点，新增引擎时会静默落进 else。Remotion 分支的 argv 与 cwd 逐字不变由本文件与
test_engines、test_archify_media_tools、test_stages 里的对拍用例共同钉住。
"""

from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

import pytest

import config  # noqa: E402 - conftest 已注入 scripts/
import engines  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
#: 引擎名字面量的合法住处：取值域与默认值（config）、事实表与分派入口（engines）。
OWNERS = {"config.py", "engines.py"}


def _is_engine(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and node.value in config.RENDER_ENGINES


def _engine_branches(py: Path) -> list[str]:
    hits = []
    for node in ast.walk(ast.parse(py.read_text(encoding="utf-8"))):
        operands: list[ast.AST] = []
        if isinstance(node, ast.Compare):
            for n in (node.left, *node.comparators):
                operands += (
                    n.elts if isinstance(n, (ast.Tuple, ast.List, ast.Set)) else [n]
                )
        elif isinstance(node, ast.Subscript):
            operands = [node.slice]
        elif isinstance(node, ast.Dict):
            operands = [k for k in node.keys if k is not None]
        if any(_is_engine(n) for n in operands):
            hits.append(f"{py.name}:{node.lineno}")
    return hits


def test_no_engine_name_branches_outside_the_dispatch_point():
    hits = [
        hit
        for py in sorted(SCRIPTS.glob("*.py"))
        if py.name not in OWNERS
        for hit in _engine_branches(py)
    ]
    assert not hits, (
        "按引擎名分支应改为查 engines.spec(...) 的事实字段，或用 engines.pick(...) 覆盖全部引擎："
        + "、".join(hits)
    )


def test_fact_table_covers_the_engine_domain():
    assert set(engines.ENGINES) == set(config.RENDER_ENGINES)
    assert engines.DEFAULT == config.default("render.engine")
    assert engines.TEMPLATES == {k: s.template for k, s in engines.ENGINES.items()}


@pytest.mark.parametrize("name", sorted(config.RENDER_ENGINES))
def test_facts_agree_with_the_engine_template(name):
    """事实表里指向模板内文件的字段，必须在该引擎的模板里成立（否则表与骨架分叉）。"""
    spec = engines.ENGINES[name]
    assert (spec.template / "skeleton.toml").is_file()
    sub = spec.template / spec.subtitle
    assert spec.zh_single_line in sub.read_text(encoding="utf-8"), sub
    theme = spec.template / spec.theme
    assert theme.is_file() or theme.with_name(theme.name + ".tmpl").is_file(), theme
    if spec.langs is not None:
        assert config.langs.PRIMARY in spec.langs


def test_pick_must_cover_every_engine():
    with pytest.raises(TypeError, match="全部引擎"):
        engines.pick("remotion", remotion=1)
    assert engines.pick("hyperframes", remotion=1, hyperframes=2) == 2


def _episode(base: Path, toml: str = "") -> Path:
    base.mkdir(parents=True)
    if toml:
        (base / "pipeline.toml").write_text(toml, encoding="utf-8")
    return base


HF_TOML = '[render]\nengine = "hyperframes"\n'


# ── Remotion 分支逐字对拍（重构前后必须同样通过）─────────────────────────────


def test_tempo_audio_remotion_argv_and_missing_message(tmp_path):
    import tempo_audio

    root = _episode(tmp_path / "ep")
    exe = root / "video" / "node_modules" / ".bin" / "remotion"
    with pytest.raises(tempo_audio.TempoError) as err:
        tempo_audio.find_ffmpeg(root, None)
    assert str(err.value) == (
        f"缺 {exe}：先在 {root / 'video'} 下 `pnpm install`，或用 --ffmpeg 指路径"
    )
    exe.parent.mkdir(parents=True)
    exe.write_text("", encoding="utf-8")
    assert tempo_audio.find_ffmpeg(root, None) == [str(exe), "ffmpeg"]


def test_remotion_scene_files_and_subtitle_gate(tmp_path, capsys):
    import check_script

    root = _episode(tmp_path / "ep")
    assert check_script.scene_files(root) is None
    scenes = root / "video" / "src" / "scenes"
    scenes.mkdir(parents=True)
    for name in ("B.tsx", "A.tsx", "note.md"):
        (scenes / name).write_text("", encoding="utf-8")
    assert [p.name for p in check_script.scene_files(root)] == ["A.tsx", "B.tsx"]

    sub = root / "video" / "src" / "components" / "Subtitle.tsx"
    sub.parent.mkdir(parents=True)
    sub.write_text("const twoLine = isEn;\n", encoding="utf-8")
    msgs: list[str] = []
    check_script.check_subtitle_width(root, [{"id": "p0-01", "text": "长" * 51}], msgs)
    assert msgs == [] and "旧代" in capsys.readouterr().out
    sub.write_text("const twoLine = !isZh && long;\n", encoding="utf-8")
    check_script.check_subtitle_width(root, [{"id": "p0-01", "text": "长" * 51}], msgs)
    assert msgs and msgs[0].startswith("FAIL 句 p0-01 全角当量 51.0")


def test_remotion_render_argv_and_cwd_unchanged(monkeypatch, tmp_path):
    import pipeline

    root = _episode(tmp_path / "ep")
    (root / "video" / "node_modules").mkdir(parents=True)
    calls: list[tuple[list[str], Path | None]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None, env=None: calls.append((cmd, cwd)) or 0
    )
    cfg = {"render": {"draft_scale": 0.5, "draft_jpeg_quality": 70}}
    assert pipeline.cmd_render(root, cfg, final=False, langs=["zh"]) == 0
    assert pipeline.cmd_render(root, cfg, final=True, langs=["zh"]) == 0
    assert calls == [
        (
            [
                "./node_modules/.bin/remotion",
                "render",
                "Main",
                "../out/draft.mp4",
                "--scale",
                "0.5",
                "--jpeg-quality",
                "70",
            ],
            root / "video",
        ),
        (
            ["./node_modules/.bin/remotion", "render", "Main", "../out/final.mp4"],
            root / "video",
        ),
    ]


def test_doctor_checks_full_ffmpeg_only_for_engines_without_bundled_ffmpeg(
    monkeypatch, tmp_path
):
    import pipeline

    seen: list[str] = []
    monkeypatch.setattr(
        pipeline, "_doctor_hyperframes", lambda: seen.append("hf") or True
    )
    monkeypatch.setattr(pipeline, "scan_automation_browsers", lambda: [])
    pipeline.cmd_doctor(tmp_path, {"render": {"engine": "remotion"}}, None)
    pipeline.cmd_doctor(
        tmp_path, {"render": {"engine": "lottie"}}, None
    )  # 取值域外：只报不退
    assert seen == []
    pipeline.cmd_doctor(tmp_path, {"render": {"engine": "hyperframes"}}, None)
    assert seen == ["hf"]


# ── 事实驱动的行为 ────────────────────────────────────────────────────────────


def test_theme_path_follows_the_engine_not_leftover_files(tmp_path):
    """HF 集里残留一份 theme.ts（如从 Remotion 集拷来）时，仍读 theme.css。"""
    import qa_frames

    rm = _episode(tmp_path / "rm")
    assert qa_frames.theme_path(rm) == rm / "video/src/design/theme.ts"
    hf = _episode(tmp_path / "hf", HF_TOML)
    design = hf / "video/src/design"
    design.mkdir(parents=True)
    (design / "theme.ts").write_text("", encoding="utf-8")
    (design / "theme.css").write_text("", encoding="utf-8")
    assert qa_frames.theme_path(hf) == design / "theme.css"


def test_stills_plan_rejects_engines_without_still_rendering(tmp_path):
    """建议 6：HF 集没有 remotion still，分幕复检改走草渲后 qa --scene。"""
    import qa_frames

    root = _episode(tmp_path / "ep", HF_TOML)
    with pytest.raises(SystemExit) as err:
        qa_frames.stills_plan(root, None, "zh")
    msg = str(err.value)
    assert "hyperframes" in msg and "qa --video out/draft.mp4 --scene" in msg


# ── 建议 7：HF 集的路由前提进配置校验 ─────────────────────────────────────────


def _cfg(engine: str, langs, window) -> dict:
    return {
        "render": {"engine": engine},
        "narration": {"langs": langs, "target_minutes": window},
    }


def test_config_problems_enforce_hf_routing_premises():
    fails, warns = engines.config_problems(
        _cfg("hyperframes", ["zh", "en"], [8.0, 9.5])
    )
    assert len(fails) == 1 and "R3" in fails[0] and "'en'" in fails[0] and warns == []
    fails, warns = engines.config_problems(_cfg("hyperframes", ["zh"], [13.0, 14.6]))
    assert fails == [] and len(warns) == 1 and "R6" in warns[0] and "14.6" in warns[0]
    assert engines.config_problems(_cfg("remotion", ["zh", "en"], [13.0, 14.6])) == (
        [],
        [],
    )
    assert engines.config_problems({}) == ([], [])  # 缺键按默认引擎
    assert engines.config_problems({"render": {"engine": "lottie"}}) == (
        [],
        [],
    )  # 取值域外归 validate


def test_config_problems_leave_malformed_shapes_to_validate():
    """langs 写成字符串、窗口写成单值时类型错由 config.validate 报，这里不拆字符、不误报。"""
    assert engines.config_problems(_cfg("hyperframes", "zh", [8.0, 9.5])) == ([], [])
    assert engines.config_problems(_cfg("hyperframes", ["zh"], [13.0])) == ([], [])


def test_hf_template_window_fits_the_routing_cap():
    spec = engines.ENGINES["hyperframes"]
    text = (spec.template / "pipeline.toml.tmpl").read_text(encoding="utf-8")
    raw = tomllib.loads(re.sub(r"\{\{[A-Z_0-9]+\}\}", "x", text))
    lo, hi = raw["narration"]["target_minutes"]
    assert lo <= hi <= spec.max_minutes


def test_pipeline_rejects_bilingual_hf_episode_before_any_stage(tmp_path):
    import pipeline

    spec = engines.ENGINES["hyperframes"]
    text = (spec.template / "pipeline.toml.tmpl").read_text(encoding="utf-8")
    text = text.replace("{{SLUG}}", "ep").replace("{{STYLE}}", "story")
    text = text.replace("[narration]\n", '[narration]\nlangs = ["zh", "en"]\n', 1)
    root = _episode(tmp_path / "ep", text)
    with pytest.raises(SystemExit) as err:
        pipeline.load_config(root)
    assert "R3" in str(err.value)
