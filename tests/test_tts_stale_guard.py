"""tts 入口的 narration.json 新鲜度护栏（I-126）。

此前只有 `status` 的 ③ 行报「输入已更新」，`tts`（含 `--plan`）照读旧的
narration.json：改台本 `[take]` 或改稿后不 build，`--plan` 误报零待合成，实跑把整块
恢复成旧 take。护栏与 status 共用同一判据（pipeline.stale_inputs /
narration_inputs），本文件钉住：过期即拦（`--plan` 同拦）、新鲜放行、非主语言的输入集
不同而不误拦、无台本 / 未产出时行为不变、`all` 链不重复 build。

mtime 一律用 os.utime 钉死（test_status_tracks_cues_sidecar 同法），不受文件系统
时间分辨率与用例执行快慢影响。
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

import pipeline  # noqa: E402 - conftest 已注入 scripts/

#: 任意固定基准秒：输入落 T0，派生物落 T0 + 100（新鲜），被改的输入落 T0 + 200（过期）。
T0 = 1_700_000_000
CFG = {"tts": {"engine": "edge"}}


def _age(path: Path, seconds: int) -> None:
    os.utime(path, (seconds, seconds))


def _project(root: Path, cues: bool = True, en: bool = False) -> Path:
    script = root / "script"
    script.mkdir(parents=True)
    (script / "narration.md").write_text("x", encoding="utf-8")
    (script / "narration.json").write_text("[]", encoding="utf-8")
    if cues:
        (script / "narration.cues.toml").write_text("[take]\n", encoding="utf-8")
    if en:
        (script / "narration.en.md").write_text("x", encoding="utf-8")
        (script / "narration.en.json").write_text("[]", encoding="utf-8")
    return root


def _fresh(root: Path, **kw) -> Path:
    """输入全在 T0、narration(.en).json 在 T0 + 100：两种语言都新鲜。"""
    _project(root, **kw)
    for name in ("narration.md", "narration.cues.toml", "narration.en.md"):
        if (p := root / "script" / name).is_file():
            _age(p, T0)
    for name in ("narration.json", "narration.en.json"):
        if (p := root / "script" / name).is_file():
            _age(p, T0 + 100)
    return root


@pytest.fixture
def commands(monkeypatch) -> list[list[str]]:
    """替身 run：只记命令、不起子进程（test_stages 的 cmd_tts 用例同法）。"""
    log: list[list[str]] = []
    monkeypatch.setattr(pipeline, "run", lambda cmd, cwd=None: log.append(cmd) or 0)
    # pre-TTS 门自 I-122 起走 run_capture（读 stdout 的失败项）：同样只记命令、门恒绿
    monkeypatch.setattr(
        pipeline,
        "run_capture",
        lambda cmd, cwd=None: log.append(cmd) or (0, ""),
        raising=False,
    )
    return log


def _tts(root: Path, plan: bool = False, langs: tuple[str, ...] = ("zh",)) -> int:
    return pipeline.cmd_tts(
        root,
        CFG,
        plan=plan,
        force=False,
        steady=None,
        style=None,
        langs=list(langs),
    )


def _tts_calls(log: list[list[str]]) -> list[list[str]]:
    return [c for c in log if any(x.endswith("tts.py") for x in c)]


def test_stale_cues_blocks_tts_before_any_command(tmp_path, commands, capsys):
    """只改台本不 build：tts 须在 pre-TTS 门与 tts.py 之前拦下（门读的也是旧 json），
    报错点名已更新的输入并指路 build。"""
    root = _fresh(tmp_path)
    _age(root / "script" / "narration.cues.toml", T0 + 200)
    assert _tts(root) == 1
    assert commands == []
    out = capsys.readouterr().out
    assert "narration.cues.toml" in out and "build" in out


def test_stale_narration_md_blocks_tts(tmp_path, commands, capsys):
    """改稿（narration.md）不 build 同样拦下；无台本的集只点名 narration.md。"""
    root = _fresh(tmp_path, cues=False)
    _age(root / "script" / "narration.md", T0 + 200)
    assert _tts(root) == 1
    assert commands == []
    out = capsys.readouterr().out
    assert "narration.md" in out and "narration.cues.toml" not in out


def test_fresh_inputs_let_tts_through(tmp_path, commands):
    """输入都不比 narration.json 新：照常下发 tts.py，`--plan` 原样透传。"""
    root = _fresh(tmp_path)
    assert _tts(root) == 0
    assert len(_tts_calls(commands)) == 1
    assert "--plan" not in _tts_calls(commands)[0]
    commands.clear()
    assert _tts(root, plan=True) == 0
    assert "--plan" in _tts_calls(commands)[0]


def test_plan_preview_is_blocked_too_and_passes_after_build(tmp_path, commands, capsys):
    """`--plan` 是只读预演：过期时同样拦（此前误报零待合成），build 后放行。"""
    root = _fresh(tmp_path)
    _age(root / "script" / "narration.cues.toml", T0 + 200)
    assert _tts(root, plan=True) == 1
    assert commands == []
    assert "比输入旧" in capsys.readouterr().out
    _age(root / "script" / "narration.json", T0 + 300)  # build 重写派生物
    assert _tts(root, plan=True) == 0
    assert "--plan" in _tts_calls(commands)[0]


def test_lang_en_has_its_own_input_set(tmp_path, commands, capsys):
    """非主语言的输入集只有本语言译稿：主稿与台本再新也不误拦 en；译稿一旧照样拦。"""
    root = _fresh(tmp_path, en=True)
    _age(root / "script" / "narration.md", T0 + 200)
    _age(root / "script" / "narration.cues.toml", T0 + 200)
    assert _tts(root, langs=("en",)) == 0
    assert (
        _tts_calls(commands)[0][_tts_calls(commands)[0].index("--narration-lang") + 1]
        == "en"
    )
    commands.clear()
    assert _tts(root) == 1  # 主稿旧：zh 仍拦
    assert commands == []
    _age(root / "script" / "narration.en.md", T0 + 200)
    assert _tts(root, langs=("en",)) == 1
    out = capsys.readouterr().out
    assert "narration.en.json 比输入旧" in out and "narration.en.md" in out


def test_missing_cues_sidecar_changes_nothing(tmp_path, commands):
    """没有台本的集：新鲜照常下发；narration.json 尚未产出的存在性仍交给 tts.py 报。"""
    root = _fresh(tmp_path, cues=False)
    assert _tts(root) == 0
    assert len(_tts_calls(commands)) == 1
    (root / "script" / "narration.json").unlink()
    commands.clear()
    assert _tts(root, plan=True) == 0
    assert len(_tts_calls(commands)) == 1


def test_all_chain_builds_once_and_tts_passes(tmp_path, commands, monkeypatch):
    """all 链先 build 再 tts：build 重写派生物后护栏放行，链内不重复 build。"""
    root = _fresh(tmp_path)
    _age(root / "script" / "narration.cues.toml", T0 + 200)  # 进链前已过期
    real_run = pipeline.run

    def fake_run(cmd, cwd=None):
        if any(x.endswith("build_narration.py") for x in cmd):
            _age(root / "script" / "narration.json", T0 + 300)  # build 重写派生物
        return real_run(cmd, cwd=cwd)

    monkeypatch.setattr(pipeline, "run", fake_run)
    assert pipeline.cmd_all(root, CFG) == 0
    builds = [c for c in commands if any(x.endswith("build_narration.py") for x in c)]
    assert len(builds) == 1
    assert len(_tts_calls(commands)) == 1


def test_status_and_tts_agree_on_stale_inputs(tmp_path, commands, capsys):
    """status 与 tts 共用同一判据：③ 行报哪份输入已更新，tts 就点名同一份。"""
    root = _fresh(tmp_path)
    _age(root / "script" / "narration.cues.toml", T0 + 200)
    pipeline._status_lang(root, "zh", multi=False, engine="edge")
    assert "输入已更新（narration.cues.toml）" in capsys.readouterr().out
    assert _tts(root, plan=True) == 1
    assert "已更新：narration.cues.toml" in capsys.readouterr().out
    assert commands == []
