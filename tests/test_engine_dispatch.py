"""引擎分派收到单点（I-146 评审建议 5、6、7）：事实表在 engines.ENGINES，调用方查字段或经 engines.pick 分派。

结构门：scripts/ 下除 engines.py 与 config.py（取值域与默认值的家）外，不得拿引擎名字面量（含常量拼接与
≥3 字符片段）做比较、下标、字典键、按键取值或属性名，否则就是第二个分派点，新增引擎时会静默落进 else。
守卫只拦正常写码会出现的写法，刻意绕行的写法列在 test_guard_known_blind_spots。

Remotion 分支的 argv 与 cwd 逐字不变由本文件与 test_engines、test_archify_media_tools、test_stages
里的对拍用例共同钉住。
"""

from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

import pytest

import config  # noqa: E402 - conftest 已注入 scripts/
import engines  # noqa: E402

from helpers import make_sketch

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
#: 引擎名字面量的合法住处：取值域与默认值（config）、事实表与分派入口（engines）。
OWNERS = {"config.py", "engines.py"}


def _str_value(node: ast.AST) -> str | None:
    """字符串常量折叠：字面量、片段全是字面量的 f-string、字面量相加；折不出返回 None。"""
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _str_value(node.left), _str_value(node.right)
        return None if left is None or right is None else left + right
    if isinstance(node, ast.JoinedStr):
        parts = [
            _str_value(v.value)
            if isinstance(v, ast.FormattedValue)
            and v.conversion == -1
            and v.format_spec is None
            else _str_value(v)
            for v in node.values
        ]
        return None if None in parts else "".join(parts)
    return None


def _is_engine(node: ast.AST) -> bool:
    return _str_value(node) in config.RENDER_ENGINES


def _is_default_ref(node: ast.AST) -> bool:
    """默认引擎的间接写法：engines.DEFAULT，或 config.default("render.engine")。"""
    if isinstance(node, ast.Attribute):
        return (
            node.attr == "DEFAULT"
            and isinstance(node.value, ast.Name)
            and node.value.id == "engines"
        )
    return (
        isinstance(node, ast.Call)
        and getattr(node.func, "attr", getattr(node.func, "id", None)) == "default"
        and bool(node.args)
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value == "render.engine"
    )


def _flat(*nodes: ast.AST) -> list[ast.AST]:
    out: list[ast.AST] = []
    for n in nodes:
        out += n.elts if isinstance(n, (ast.Tuple, ast.List, ast.Set)) else [n]
    return out


#: 片段匹配：startswith 认前缀、endswith 认后缀、in / not in 认任意子串。
_FRAGMENT = {
    "startswith": str.startswith,
    "endswith": str.endswith,
    "in": str.__contains__,
}
#: dict 按键取值的方法，第一个位置实参是键。
_KEY_METHODS = ("get", "pop", "setdefault")


def _affix(node: ast.AST, how: str) -> bool:
    """实参是某个引擎名的片段（≥3 字符，匹配口径见 _FRAGMENT）。"""
    v = _str_value(node)
    return (
        v is not None
        and len(v) >= 3
        and any(_FRAGMENT[how](e, v) for e in config.RENDER_ENGINES)
    )


def _branch_kind(node: ast.AST) -> str | None:
    """→ 命中的分支写法；None 即不是按引擎名分支。"""
    engine_like = lambda n: _is_engine(n) or _is_default_ref(n)  # noqa: E731
    if isinstance(node, ast.Compare):
        if any(engine_like(n) for n in _flat(node.left, *node.comparators)):
            return "比较"
        pairs = zip([node.left, *node.comparators], node.ops)
        if any(
            isinstance(op, (ast.In, ast.NotIn)) and _affix(n, "in") for n, op in pairs
        ):
            return "子串匹配"
    elif isinstance(node, ast.Attribute):
        if node.attr in config.RENDER_ENGINES:
            return "属性名"
    elif isinstance(node, ast.Subscript):
        if engine_like(node.slice):
            return "下标"
    elif isinstance(node, ast.Dict):
        if any(_is_engine(k) for k in node.keys if k is not None):
            return "字典键"
    elif isinstance(node, ast.MatchValue):
        if engine_like(node.value):
            return "match 分支"
    elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
        if node.value is not None and any(_is_engine(n) for n in _flat(node.value)):
            return "别名常量"
    elif isinstance(node, ast.Call):
        callee = getattr(node.func, "attr", getattr(node.func, "id", None))
        if callee != "pick" and any(
            k.arg in config.RENDER_ENGINES for k in node.keywords
        ):
            return "关键字映射"
        if callee in ("startswith", "endswith") and node.args:
            if any(_affix(n, callee) for n in _flat(node.args[0])):
                return "前后缀匹配"
        if callee in _KEY_METHODS and node.args and engine_like(node.args[0]):
            return "按键取值"
        if callee == "getattr" and len(node.args) > 1 and _is_engine(node.args[1]):
            return "属性名"
    return None


def _branches(source: str, name: str) -> list[tuple[str, str, str]]:
    """源码 → [(文件名, 写法, 表达式)]，表达式取 ast.unparse 供例外表逐条比对。"""
    return [
        (name, kind, ast.unparse(node))
        for node in ast.walk(ast.parse(source))
        if (kind := _branch_kind(node)) is not None
    ]


#: 经评审的例外（棘轮：多一处、少一处都变红）。verify_skeleton 按「默认引擎的模板 vs 其余模板」分组
#: 打印，让存量 Remotion 集的报告与单引擎时代逐字相同；这是基线与非基线之分，不是按引擎名分派。
#: scaffold 两处读模板 package.json 里与引擎同名的 npm 包版本，所在函数已经 engines.pick 分派。
ALLOWED = {
    ("verify_skeleton.py", "下标", "engines.TEMPLATES[engines.DEFAULT]"),
    ("verify_skeleton.py", "下标", "skels[engines.DEFAULT]"),
    ("verify_skeleton.py", "下标", "gated_of[engines.DEFAULT]"),
    ("verify_skeleton.py", "比较", "e != engines.DEFAULT"),
    ("verify_skeleton.py", "比较", "engine != engines.DEFAULT"),
    ("scaffold.py", "按键取值", "pkg.get('dependencies', {}).get('remotion', '?')"),
    ("scaffold.py", "按键取值", "pkg.get('dependencies', {}).get('hyperframes', '?')"),
}


def _script_hits() -> list[tuple[str, str, str]]:
    return [
        hit
        for py in sorted(SCRIPTS.glob("*.py"))
        if py.name not in OWNERS
        for hit in _branches(py.read_text(encoding="utf-8"), py.name)
    ]


def test_no_engine_name_branches_outside_the_dispatch_point():
    hits = _script_hits()
    new = [h for h in hits if h not in ALLOWED]
    assert not new, (
        "按引擎名分支应改为查 engines.spec(...) 的事实字段，或用 engines.pick(...) 覆盖全部引擎："
        + "、".join(f"{f} {k} `{e}`" for f, k, e in new)
    )
    # 棘轮：每条例外恰好出现一次。代码里删掉的要同步删表，复制出第二处同样变红
    assert sorted(h for h in hits if h in ALLOWED) == sorted(ALLOWED)


@pytest.mark.parametrize(
    "src, kind",
    [
        ('if e == "hyperframes":\n    pass\n', "比较"),
        ('if "remotion" != e:\n    pass\n', "比较"),
        ('if e in ("hyperframes", "x"):\n    pass\n', "比较"),
        ('y = {"remotion": 1}[e]\n', "字典键"),
        ('y = ENGINES["hyperframes"]\n', "下标"),
        # 第三轮评审第 ② 节注入、建议 N4 补的五种绕行写法
        ('match e:\n    case "hyperframes":\n        pass\n', "match 分支"),
        ('HF = "hyperframes"\nif e == HF:\n    pass\n', "别名常量"),
        ("if e != engines.DEFAULT:\n    pass\n", "比较"),
        ("y = dict(remotion=1, hyperframes=2)[e]\n", "关键字映射"),
        ('if e.startswith("hyper"):\n    pass\n', "前后缀匹配"),
        # 第四轮评审 M2 补的两种，及评审已验证拦得住的 match 或模式
        ('y = engines.ENGINES.get("hyperframes")\n', "按键取值"),
        ('if "hyper" in e:\n    pass\n', "子串匹配"),
        ('match e:\n    case "hyperframes" | "x":\n        pass\n', "match 分支"),
        # 第四轮自探（属性链、f-string 拼接、getattr）中拦下的 8 种，没拦的 7 种见 blind spots
        ('if "frames" not in spec.template.name:\n    pass\n', "子串匹配"),
        ("y = engines.ENGINES.get(engines.DEFAULT).theme\n", "按键取值"),
        ('d.setdefault("remotion", [])\n', "按键取值"),
        ("y = cfg.templates.hyperframes\n", "属性名"),
        ('y = getattr(cfg.templates, "hyperframes")\n', "属性名"),
        ('if e == f"hyperframes":\n    pass\n', "比较"),
        ("if e == f\"hyper{'frames'}\":\n    pass\n", "比较"),
        ('if e == "hyper" + "frames":\n    pass\n', "比较"),
    ],
)
def test_guard_catches_each_branch_form(src, kind):
    assert [k for _, k, _ in _branches(src, "t.py")] == [kind]


@pytest.mark.xfail(strict=True, reason="刻意绕行，归代码评审；守卫哪天拦住了就挪进上表")
@pytest.mark.parametrize(
    "src",
    [
        # 第四轮评审列为刻意绕行、可接受的八种
        "from engines import DEFAULT\nif e != DEFAULT:\n    pass\n",
        "DEF = engines.DEFAULT\nif e != DEF:\n    pass\n",
        "import engines as eg\nif e != eg.DEFAULT:\n    pass\n",
        "if e == config.RENDER_ENGINES[1]:\n    pass\n",
        'def f(e, hf="hyperframes"):\n    return e == hf\n',
        'if re.match("hyper", e):\n    pass\n',
        'if operator.eq(e, "hyperframes"):\n    pass\n',
        'if e.find("hyper") == 0:\n    pass\n',
        # 第四轮自探里没拦的：都要绕一道 getattr、dunder 或运行期拼接，正常写码不会这么写
        'y = getattr(engines.ENGINES, "get")("hyperframes")\n',
        'if e != getattr(engines, "DEFAULT"):\n    pass\n',
        'if getattr(e, "startswith")("hyper"):\n    pass\n',
        'y = engines.ENGINES.__getitem__("hyperframes")\n',
        'if e == "".join(("hyper", "frames")):\n    pass\n',
        'if e == "{}frames".format("hyper"):\n    pass\n',
        # 按名动态分派：新引擎缺实现时 AttributeError 当场报错，不是静默落进 else
        'run = getattr(mod, f"render_{e}")\n',
    ],
)
def test_guard_known_blind_spots(src):
    assert _branches(src, "t.py")


@pytest.mark.parametrize(
    "src",
    [
        "run = engines.pick(e, remotion=f, hyperframes=g)\n",
        "if spec.ffmpeg_cli is None:\n    pass\n",
        'exe = proj / "node_modules" / ".bin" / "remotion"\n',
        'deps = pkg.get("dependencies", {})\n',
        'ap.add_argument("--engine", default=config.default("render.engine"))\n',
        'match = re.fullmatch("x", v)\n',
        'if name.startswith("re"):\n    pass\n',
        'if "re" in e or "xyz" not in e:\n    pass\n',
        'page = f"{e}.html"\n',
    ],
)
def test_guard_leaves_capability_checks_and_plain_strings_alone(src):
    assert _branches(src, "t.py") == []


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

    root = make_sketch(_episode(tmp_path / "ep"))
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
