"""stages.toml 的执法。

**这个文件是 stages.toml 的存在许可证。** 一份没有消费者的声明是第四个事实源，
严格劣于「散文 + 子命令 + mermaid + 路由表」四处漂移的现状——因为它多了一处
可漂移的地方却没有换来任何约束。砍范围时宁可砍 `pipeline.py stages` 子命令
（那只是便利），也不能砍这里。

覆盖五条：
  1. skill 指针全部真实存在（**skill 根相对**——stages.toml 与阶段规格同住
     skill 仓，双锚点架构下不再有「子项目」这个锚）
  2. commands 每一项都是 pipeline.py 真实注册的子命令
  3. ordinal 恰好是 ①..⑩、无重无缺
  4. 每篇 skill 文档的 H1 与声明（ordinal / name / 文件号）逐字相符
  5. skill 根 SKILL.md（路由壳）的阶段速查表覆盖全部 skill 文档（行数随声明），
     且声明「关键不变量」节（**校验而非生成**：生成物会被手改，那是更隐蔽的
     第二事实源）

另覆盖 pipeline.py 的 CLI 行为（约六成本文件篇幅）：语言维度（--lang 注册/
转发/缺省语义/完成行/qa 推断/render 旧骨架预检）、--series 扇出白名单与
sub_argv 逐字转发、render/all 不串 deliver、doctor 分支与浏览器孤儿窄域清理。
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
PIPELINE_PY = SCRIPTS / "pipeline.py"


import paths  # noqa: E402 - conftest 已注入 scripts/

from helpers import (  # noqa: E402 - conftest 已注入 scripts/
    ADDED_SENTENCE,
    edit_narration,
    lines_with,
    offline_doctor_project,
    timing_constants,
)

#: skill 根（paths.SKILL 的存在理由就是「不数层数」；此处若改回 parents[N]，
#: SKILL.md 被软链/换安装位时这些断言会静默锚错树）
SKILL_ROOT = paths.SKILL

#: 路由壳 = skill 根的 SKILL.md 本体（旧 .agent/skills/science-video-pipeline/
#: SKILL.md 随抽取退役，路由职责由技能装载单位自己承担）
ROUTER = SKILL_ROOT / paths.SKILL_MARKER
STAGES_TOML = SKILL_ROOT / "references" / "stages.toml"
#: 机制契约文档（路径变量 SSOT + 子命令穷举抄件）
PIPELINE_MD = SKILL_ROOT / "references" / "PIPELINE.md"

#: 全量圈号超集（Unicode ①–⑳ 连续码位；阶段数从 stages() 推导，不写死——I-013）
ORDINALS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"


def stages() -> list[dict]:
    return tomllib.loads(STAGES_TOML.read_text(encoding="utf-8"))["stage"]


def test_skill_pointers_exist():
    """skill 是**skill 根相对**的轻量指针，全部须落到真实文件。"""
    for st in stages():
        target = SKILL_ROOT / st["skill"]
        assert target.is_file(), f"{st['id']}: skill 指针失效 {st['skill']}"


def test_commands_are_registered_subcommands():
    """commands 不得声明 pipeline.py 里不存在的子命令（防声明与实现漂移）。"""
    src = PIPELINE_PY.read_text(encoding="utf-8")
    registered = set(re.findall(r'add_parser\(\s*"([a-z-]+)"', src))
    assert registered, "未能从 pipeline.py 解析出任何子命令——解析器该更新了"
    for st in stages():
        for c in st["commands"]:
            assert c in registered, (
                f"{st['id']}: 声明了子命令 {c!r}，但 pipeline.py 未注册"
                f"（已注册：{sorted(registered)}）"
            )


#: 子命令声明被抄进多处：pipeline.py 文件头与 references/PIPELINE.md 是**穷举抄件**
#: （{a|b|c} 清单），SKILL.md（路由壳——使用者从这里抄命令）刻意不复制穷举清单、
#: 只在与 pipeline.py 同现的命令行里提及子命令。抄件无执法就会漂——`stages` 上线
#: 时各处**全部**漏更，而当时的守卫只查 stages.toml→parser 一个方向（声明多于
#: 实现），看不见反向缺口。（旧第四处「子项目 README」随双锚点抽取退役。）
BRACE_LIST_RE = re.compile(r"\{([a-z|-]{20,})\}")
DOCSTRING_LIST_RE = re.compile(r"^子命令：(.+)$", re.MULTILINE)

#: SKILL.md 的提及形态：`…pipeline.py [--project $P] <cmd> …`——捕获入口脚本名
#: （可带 --project 取值）之后的裸 token；`<cmd>` 占位与 flag（-- 开头）不匹配。
SKILL_MD_CMD_RE = re.compile(r"pipeline\.py(?:\s+--project\s+\S+)?\s+([a-z][a-z-]*)")


def documented_subcommand_lists() -> list[tuple[str, set[str], bool]]:
    """→ [(出处, 该处声明的子命令集合, 是否穷举)]。找不到清单即视为检测器失效并报错。

    穷举源断言 == 注册表（两个方向的漂移都拦）；SKILL.md 是指针式路由壳，
    穷举不是它的职责——对它执法「提及即真实」（⊆）：它教出的每条命令都必须
    argparse 认识，反向缺口（新增子命令未写进路由壳）由穷举源兜底。
    """
    out: list[tuple[str, set[str], bool]] = []
    m = DOCSTRING_LIST_RE.search(PIPELINE_PY.read_text(encoding="utf-8"))
    assert m, "pipeline.py 文件头的「子命令：」行形态变了，检测器该更新了"
    out.append(("pipeline.py 文件头", {s.strip() for s in m.group(1).split("/")}, True))
    hits = BRACE_LIST_RE.findall(PIPELINE_MD.read_text(encoding="utf-8"))
    assert hits, "README.md: 未找到 {a|b|c} 形态的子命令清单（检测器失效？）"
    out += [("references/PIPELINE.md", set(h.split("|")), True) for h in hits]
    mentioned = SKILL_MD_CMD_RE.findall(ROUTER.read_text(encoding="utf-8"))
    assert mentioned, "SKILL.md: 未找到任何 pipeline.py 调用行（检测器失效？）"
    out.append(("SKILL.md", set(mentioned), False))
    return out


def test_documented_subcommand_lists_match_the_parser():
    """散文声明与 argparse 注册表对齐：穷举源逐项相等，路由壳提及即须真实。"""
    registered = set(
        re.findall(
            r'add_parser\(\s*"([a-z-]+)"', PIPELINE_PY.read_text(encoding="utf-8")
        )
    )
    assert registered, "未能从 pipeline.py 解析出任何子命令——解析器该更新了"
    for where, listed, exhaustive in documented_subcommand_lists():
        if exhaustive:
            assert listed == registered, (
                f"{where} 的子命令清单与 argparse 注册表不符："
                f"缺 {sorted(registered - listed)} / 多 {sorted(listed - registered)}"
            )
        else:
            assert listed <= registered, (
                f"{where} 教出了 argparse 未注册的子命令：{sorted(listed - registered)}"
            )


# ---------------- 系列扇出白名单 ----------------


def registered_subcommands() -> set[str]:
    src = PIPELINE_PY.read_text(encoding="utf-8")
    return set(re.findall(r'add_parser\(\s*"([a-z-]+)"', src))


def fanout_ok() -> set[str]:
    """从 pipeline.py 源码取 FANOUT_OK 字面量（import 会执行 paths 哨兵搜索，
    在 tmp_path 布局的测试里语义不明；AST 取值与 registered 同族、同样会被
    「找不到 FANOUT_OK 赋值」式的断言兜底）。"""
    import ast

    tree = ast.parse(PIPELINE_PY.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            t.id == "FANOUT_OK" for t in node.targets if isinstance(t, ast.Name)
        ):
            # 形态为 frozenset({...})/set({...})/{...}，取第一个 set 字面量求值
            inner = node.value
            if isinstance(inner, ast.Call):
                inner = inner.args[0]
            return set(ast.literal_eval(inner))
    raise AssertionError("pipeline.py 里找不到 FANOUT_OK 赋值——检测器该更新了")


def test_fanout_whitelist_is_subset_of_registered_subcommands():
    """白名单不得声明未注册的子命令（否则 --series 白名单项跑起来即 argparse 报错）。"""
    assert fanout_ok() <= registered_subcommands(), (
        f"FANOUT_OK 含未注册子命令：{sorted(fanout_ok() - registered_subcommands())}"
    )


def test_fanout_forwards_subcommand_flags_verbatim():
    """扇出必须**逐字转发**子命令自己的 flag。

    回归：此前子进程只拼 `--project <root> <cmd>`，于是
    `--series X check --check-scenes` 里 argparse 正常解析了 flag、五集却全按
    窄检查跑完，而扇出汇总照样逐集打 ✅——输出与「全集全项通过」不可区分。
    与 ISSUE-168 的 `--scene` 单值 store 同一失效形态，只是搬到了编排器这层。

    `sub_argv` 是纯切片函数（无路径依赖），故此处直接 import pipeline；
    FANOUT_OK 那两条判据仍走 AST，因为它们要读源码字面量。
    """
    from pipeline import sub_argv

    base = ["pipeline.py", "--series", "claude-code-explained"]
    assert sub_argv("check", [*base, "check", "--check-scenes"]) == ["--check-scenes"]
    assert sub_argv("status", [*base, "status"]) == []
    # `--opt=value` 单 token 形态自然跳过，无需登记进 GLOBAL_OPTS_WITH_VALUE
    assert sub_argv("check", ["pipeline.py", "--series=x", "check", "-v"]) == ["-v"]
    # 与 --project 共存（仅默认值 "." 时合法，见 main 的互斥判定）也须切对
    assert sub_argv(
        "check", ["pipeline.py", "--project", ".", "--series", "x", "check", "--a"]
    ) == ["--a"]


def test_fanout_slice_skips_global_option_values():
    """系列 id 恰与子命令同名时不得切错位置。

    `--series check check --check-scenes`：朴素的「从左找第一个等于 cmd 的
    token」会命中 `--series` 的**取值**，于是把真正的子命令当成 flag 转发过去，
    每集都收到一条 `check --check-scenes` 的错位命令行。带取值的顶层选项必须
    连值一起跳（GLOBAL_OPTS_WITH_VALUE 的存在理由）。
    """
    from pipeline import GLOBAL_OPTS_WITH_VALUE, sub_argv

    argv = ["pipeline.py", "--series", "check", "check", "--check-scenes"]
    assert sub_argv("check", argv) == ["--check-scenes"]
    # 顶层带取值的选项全部在册——漏一个就会在「取值恰等于子命令名」时切错
    assert set(GLOBAL_OPTS_WITH_VALUE) == {"--series", "--project"}


def test_check_forwards_motion_flag(monkeypatch, tmp_path):
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )

    assert pipeline.cmd_check(tmp_path, {}, motion=True) == 0
    assert "--check-motion" in commands[0]


def test_tts_forwards_no_store_flag(monkeypatch, tmp_path):
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )

    assert (
        pipeline.cmd_tts(
            tmp_path,
            {"tts": {"engine": "edge"}},
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
            no_store=True,
        )
        == 0
    )
    assert "--no-store" in commands[0]


def test_tts_forwards_final_voice_flag(monkeypatch, tmp_path):
    """I-040 具名授权透传：final_voice=True 时 tts.py 命令带 --final-voice；
    缺省不带（edge 草声日常流零多余 token）。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )

    assert (
        pipeline.cmd_tts(
            tmp_path,
            {"tts": {"engine": "edge"}},
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
            final_voice=True,
        )
        == 0
    )
    assert "--final-voice" in commands[0]
    commands.clear()
    assert (
        pipeline.cmd_tts(
            tmp_path,
            {"tts": {"engine": "edge"}},
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
        )
        == 0
    )
    assert "--final-voice" not in commands[0]


def test_all_never_forwards_final_voice(monkeypatch, tmp_path):
    """all 一键链结构性永不实跑克隆（I-040）：链内任何命令不得带 --final-voice。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    # pre-TTS 门走 run_capture（I-122 起读 stdout 的失败项）：补桩，否则真起子进程
    monkeypatch.setattr(
        pipeline, "run_capture", lambda cmd, cwd=None: (0, "{}"), raising=False
    )
    monkeypatch.setattr(pipeline, "cmd_build", lambda *a, **k: 0)
    monkeypatch.setattr(pipeline, "cmd_check", lambda *a, **k: 0)
    monkeypatch.setattr(pipeline, "cmd_render", lambda *a, **k: 0)
    assert pipeline.cmd_all(tmp_path, {"tts": {"engine": "edge"}}) == 0
    assert any("tts.py" in " ".join(c) for c in commands), (
        "存在性 guard：all 链内确有 tts.py 命令，否则本测试空转绿灯"
    )
    assert not any("--final-voice" in c for c in commands)


def test_all_rejects_indextts_engine_at_entry(monkeypatch, tmp_path, capsys):
    """all 是草声链专用：indextts 集在入口 fail-fast（先于 build/check 白跑），
    错误指路 tts 子命令显式授权路径。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    monkeypatch.setattr(pipeline, "cmd_build", lambda *a, **k: 0)
    rc = pipeline.cmd_all(tmp_path, {"tts": {"engine": "indextts"}})
    assert rc != 0
    assert commands == []  # 未跑任何子步骤
    out = capsys.readouterr().out
    assert "--final-voice" in out and "07-tts-voice" in out  # 指路授权路径


def test_pipeline_cli_registers_final_voice_flag():
    """tts 子命令 --help 须注册 --final-voice（用户可发现的授权面）。"""
    result = subprocess.run(
        [sys.executable, str(PIPELINE_PY), "tts", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "--final-voice" in result.stdout


def test_pipeline_cli_registers_forwarded_flags():
    for subcommand, flag in (("check", "--check-motion"), ("tts", "--no-store")):
        result = subprocess.run(
            [sys.executable, str(PIPELINE_PY), subcommand, "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert flag in result.stdout


# ---------------- deliver（⑩ 交付归档） ----------------


def test_deliver_stays_outside_fanout_whitelist():
    """deliver 写 $P 之外的用户目录且累积版本文件：必须显式逐集执行，
    不得被收编进扇出白名单（complement 测试只钉五个既有破坏性命令，
    新增子命令的误收编由此条拦住）。"""
    assert "deliver" in registered_subcommands() - fanout_ok()


def test_final_render_stage_declares_deliver():
    """⑩ 命令声明完整性：test_commands_are_registered_subcommands 只查 ⊆ 注册表，
    反向缺口（⑩ 删漏 deliver）由此条拦住。"""
    by_id = {st["id"]: st for st in stages()}
    assert "deliver" in by_id["final-render"]["commands"]


def test_deliver_forwards_root_and_dry_run_flags(monkeypatch, tmp_path):
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    assert pipeline.cmd_deliver(tmp_path, {}, out_root="/tmp/dv", dry_run=True) == 0
    cmd = commands[0]
    # --root 等号单 token 转发：'-' 开头的取值经分离 token 会被子进程 argparse 拒收
    assert "--root=/tmp/dv" in cmd
    assert "--dry-run" in cmd
    assert cmd[cmd.index("--project") + 1] == str(tmp_path)


def test_deliver_cli_registers_forwarded_flags():
    result = subprocess.run(
        [sys.executable, str(PIPELINE_PY), "deliver", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "--root" in result.stdout and "--dry-run" in result.stdout


def test_fanout_complement_is_nonempty_and_keeps_destructive_out():
    """反向：**未列入白名单**的子命令必须非空，且 tts/render/qa/all/clean-samples
    恰在其中——这是白名单（而非黑名单）的意义：未来新增子命令默认不可扇出，
    不会静默继承「一条命令跑遍全系列」的破坏半径（4 集 × tts = 8 小时不可逆）。
    """
    outside = registered_subcommands() - fanout_ok()
    assert outside, "FANOUT_OK 收编了全部子命令——扇出默认不再安全"
    for destructive in ("tts", "render", "qa", "all", "clean-samples"):
        assert destructive in outside, (
            f"{destructive} 必须留在扇出白名单之外（昂贵/破坏性命令须显式逐集执行）"
        )


def test_ordinals_are_a_contiguous_run_from_one():
    got = [st["ordinal"] for st in stages()]
    assert got == list(ORDINALS[: len(got)]), (
        f"ordinal 应从 ① 起按序无重无缺声明，实际 {got}"
    )


def test_kind_is_known_and_authored_stages_own_no_generation():
    """kind 只有两个取值；tooled 阶段必须至少有一个子命令（否则「工具生成」无从发生）。"""
    for st in stages():
        assert st["kind"] in {"authored", "tooled"}, (
            f"{st['id']}: 未知 kind {st['kind']!r}"
        )
        if st["kind"] == "tooled":
            assert st["commands"], f"{st['id']}: 声明为 tooled 却没有任何子命令"


def test_skill_h1_matches_declaration():
    """H1 形态统一为 `# Stage <序号> <名字>（skill 规格 · <NN>）`。

    这一条把文件号与阶段序号的对应变成文件第一行就说、且改错就红的事实。
    """
    for st in stages():
        p = SKILL_ROOT / st["skill"]
        nn = p.name[:2]
        want = f"# Stage {st['ordinal']} {st['name']}（skill 规格 · {nn}）"
        first = p.read_text(encoding="utf-8").split("\n", 1)[0]
        assert first == want, f"{p.name} H1 不符：\n  实际 {first!r}\n  期望 {want!r}"


def test_stage_numbers_align_spec_files():
    """守住编号对齐：每个阶段的规格文件号 == 其序号（I-009 废除错位，I-013 泛化）。

    历史上 ⑥⑦ 两文件号与序号错位（入链 ≥5 处曾因此保留）；插入新阶段时整段顺移，
    逐条硬编码的旧写法会漏掉新增序号——故按声明逐项推导，不写死任何一对。
    """
    for st in stages():
        want = f"{ORDINALS.index(st['ordinal']) + 1:02d}-"
        assert Path(st["skill"]).name.startswith(want), (
            f"{st['ordinal']} 应对应 {want}*，实际 {st['skill']}——请同步所有入链"
        )


def _router_text() -> str:
    assert ROUTER.is_file(), f"路由壳不存在：{ROUTER}"
    return ROUTER.read_text(encoding="utf-8")


def _quick_reference_section(text: str) -> str:
    """→ 「阶段速查」节正文（该标题起，至下一个同级或更高级标题止）。

    找不到该节即报错——它和「关键不变量」节都是 SKILL.md 完整版的契约结构，
    缺席说明占位版尚未被完整版替换，而非本检测器失效。
    """
    m = re.search(r"^(#{1,6})[^\n]*阶段速查[^\n]*$", text, re.MULTILINE)
    assert m, "SKILL.md 缺「阶段速查」节——占位版尚未落地为完整版"
    rest = text[m.end() :]
    stop = re.search(rf"^#{{1,{len(m.group(1))}}}\s", rest, re.MULTILINE)
    return rest[: stop.start()] if stop else rest


#: 速查表规格链接列的形态：references/NN-name.md（skill 根相对）
SKILL_LINK_RE = re.compile(r"references/(\d{2}-[a-z-]+\.md)")


def test_router_table_covers_every_skill():
    """路由壳（skill 根 SKILL.md）的阶段速查表必须链到全部规格，一一对应。

    判据三层：表内含规格链接的行数 == stages.toml 阶段数（一阶段一行，行数随声明，
    不写死——I-013 插入 ⑤ 时写死的 9 即成错门）；链接文件名无重复；链接集合与
    声明的 skill 文件逐一相等——多链（指向已删文档）、漏链（新阶段未入表）、
    重复（一链两用）三类漂移都会红。
    """
    section = _quick_reference_section(_router_text())
    rows = [ln for ln in section.split("\n") if ln.lstrip().startswith("|")]
    linked_rows = [ln for ln in rows if SKILL_LINK_RE.search(ln)]
    assert len(linked_rows) == len(stages()), (
        f"速查表应 {len(stages())} 行（一阶段一行），实际 {len(linked_rows)} 行含规格链接"
    )
    names = SKILL_LINK_RE.findall(section)
    assert len(names) == len(set(names)), f"速查表规格链接重复：{sorted(names)}"
    want = {Path(st["skill"]).name for st in stages()}
    assert set(names) == want, (
        f"速查表链接与阶段规格不一一对应：缺 {sorted(want - set(names))} / "
        f"多 {sorted(set(names) - want)}"
    )


def test_router_gates_match_stages():
    """速查表「通过门」列与 stages.toml 的 gate 逐字相同（I-008：手抄件曾 6/9 行漂移）。

    比末列整格而非「包含」：漂移当初就是从在门后追加注释、截短括注开始的。门列须
    写纯文本（加反引号即不相等）。
    """
    section = _quick_reference_section(_router_text())
    by_file = {Path(st["skill"]).name: st for st in stages()}
    drift, checked = [], 0
    for ln in section.split("\n"):
        m = SKILL_LINK_RE.search(ln)
        if not (m and ln.lstrip().startswith("|")):
            continue
        checked += 1
        cell = ln.strip().strip("|").split("|")[-1].strip()
        st = by_file[m.group(1)]
        if cell != st["gate"]:
            drift.append(
                f"{st['ordinal']}: 速查表 {cell!r} ≠ stages.toml {st['gate']!r}"
            )
    assert checked == len(by_file), (
        f"只核到 {checked} 行（链接列形态变了？本门不得空转）"
    )
    assert not drift, "速查表门列与 stages.toml 漂移：\n  " + "\n  ".join(drift)


# ---------------- 两处停给用户看（I-147）----------------
#
# 门只能写成文字，机器判不了「用户点头」。用例钉的是整句：只查散词的话，前面加个「不用」
# 照样绿。


def _section(text: str, heading_start: str) -> str:
    """→ 以 heading_start 起头的二级节正文（到下一个 `## ` 止）；找不到即报错。"""
    lines = text.split("\n")
    start = next(
        (i for i, ln in enumerate(lines) if ln.startswith(heading_start)), None
    )
    assert start is not None, f"找不到以 {heading_start!r} 起头的节（节名改了？）"
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start:end])


def _spec(stage_id: str) -> str:
    """→ 该阶段规格全文（按 stages.toml 的 skill 指针取，不写死文件名）。"""
    st = next(s for s in stages() if s["id"] == stage_id)
    return (SKILL_ROOT / st["skill"]).read_text(encoding="utf-8")


def test_prose_gate_needs_user_review_and_05_repeats_it():
    """⑤ 的门写明正集、大集要用户审过文案，05 第十节的通过门与它逐字一致（I-147）。

    只收子代理和机器的结论时，照规格走会从文案一路做到终渲，用户没有机会改稿。
    """
    gate = next(s["gate"] for s in stages() if s["id"] == "prose-refinement")
    assert "正集、大集另须用户审过文案" in gate, gate
    acceptance = _section(_spec("prose-refinement"), "## 十、验收")
    assert gate in acceptance, f"05 第十节的通过门与 stages.toml 不一致，应含：{gate}"


def test_render_gate_needs_user_to_watch_the_draft_and_agree():
    """⑨ 的门写明正集、大集要用户看过草渲并同意终渲；只写「用户」「草渲」两个词不够（I-147）。"""
    gate = next(s["gate"] for s in stages() if s["id"] == "render-qa")
    assert "正集、大集另须用户看过草渲并同意终渲" in gate, gate


@pytest.mark.parametrize(
    "needles",
    [
        pytest.param(("草集两处都不停",), id="drafts-never-stop"),
        pytest.param(("⑤ 之后", "审过策划案和逐字稿，才开始 ⑥"), id="after-prose"),
        pytest.param(("⑨ 之后", "看过草渲并同意，才做 ⑩"), id="after-draft"),
        pytest.param(("产物的完整路径，和要用户定的事",), id="what-to-hand-over"),
        pytest.param(("没人在场", "就停在那里", "不自己往下走"), id="unattended"),
        pytest.param(
            ("上次已经问过、产物也没变的，只写一句还在等用户定",), id="asked-already"
        ),
        pytest.param(("没写档位", "判不准就按正集停"), id="tier-missing"),
        pytest.param(("草渲出来以后说「出终版」，就算看过并同意终渲",), id="consent"),
        pytest.param(
            ("「改完这处就出终版」", "另外还动了别的，就再给用户看"),
            id="conditional-consent",
        ),
        pytest.param(("亲自给了改好的句子，就是审过这句",), id="own-words"),
        pytest.param(
            ("开工时说的", "「直接出终版」都不算"), id="kickoff-is-not-consent"
        ),
        pytest.param(
            ("「不用给我看」只对说到的那一处、这一集有效", "没说清是哪一处就照停"),
            id="opt-out-scope",
        ),
        pytest.param(
            (
                "记号写在 planning.md 头部",
                "接手的人先看",
                "没有记号就是还没同意（归档过的旧集，文案算审过",
            ),
            id="marks",
        ),
        pytest.param(("`等用户定: <日期>", "<产物的修改时间>`"), id="mark-pending"),
        pytest.param(
            ("`草渲同意: <日期>", "<用户原话>", "<修改时间>`", "草渲重出就作废"),
            id="mark-consent",
        ),
        pytest.param(
            ("`不用给我看: <日期>", "<用户原话>", "<哪一处>`"), id="mark-opt-out"
        ),
    ],
)
def test_planning_tier_spells_out_the_two_stops(needles):
    """怎么停只写在 02 的档位一节，逐句钉住（I-147）。"""
    tier = _section(_spec("planning"), "## 成本档位与开工门")
    assert lines_with(tier, *needles), f"02 档位一节没有同时含 {needles} 的一行"


@pytest.mark.parametrize(
    "needles",
    [
        pytest.param(
            (
                "正集、大集停下来请用户审文案",
                "02-planning.md",
                "由主 Agent 来问，子代理不直接问用户",
            ),
            id="who-asks",
        ),
        pytest.param(
            (
                "`script/planning.md` 和 `script/narration.md` 的完整路径",
                "要用户定的事：开篇钩子用哪条",
            ),
            id="what",
        ),
        pytest.param(
            ("`script/narration.en.md`", "译好后再给用户看一遍"), id="english"
        ),
        pytest.param(
            ("用户审过后", "补上「用户已审」", "成文优化，用户已审）"), id="mark"
        ),
        pytest.param(
            ("又改稿的，去掉「用户已审」，改的句子再请用户看一遍",), id="mark-expires"
        ),
        pytest.param(("只动读音标注不算改稿",), id="marks-only-edit"),
        pytest.param(
            ("机器门逼出来的小改（超时减字之类）", "跟草渲一起给用户看，列出改前改后"),
            id="forced-by-a-gate",
        ),
        pytest.param(("归档过的旧集算审过，只看这次改的句子",), id="archived-episode"),
        pytest.param(
            ("用户说「改完就往下做」的，改完这处就算审过",), id="edit-then-go"
        ),
    ],
)
def test_prose_acceptance_spells_out_the_user_review(needles):
    """05 第十节写清给用户什么、谁来问、审过怎么标、审过又改稿的哪些要再问（I-147）。"""
    acceptance = _section(_spec("prose-refinement"), "## 十、验收")
    assert lines_with(acceptance, *needles), f"05 第十节没有同时含 {needles} 的一行"


def test_storyboard_waits_for_user_review():
    """06 开头写明正集、大集等用户审过文案再动笔，停法指回 02（I-147）。"""
    quote = next(
        ln for ln in _spec("storyboard").split("\n") if ln.startswith("> Stage ⑥")
    )
    assert "正集、大集等用户审过文案再动笔" in quote, quote
    assert "02-planning.md" in quote, "06 开头没有指回 02 的停法"


@pytest.mark.parametrize(
    "needles",
    [
        pytest.param(
            ("先停下来请用户看草渲，用户同意了才做 ⑩ 终渲", "02-planning.md"),
            id="stop",
        ),
        pytest.param(("`$P/out/draft.mp4`", "完整路径"), id="what"),
        pytest.param(("`$P/out/draft.en.mp4`", "同意哪份就终渲哪份"), id="english"),
        pytest.param(
            ("要用户定的事**：能不能终渲", "由主 Agent 来问，子代理不直接问用户"),
            id="decide",
        ),
        pytest.param(("文案审过以后又动过的句子", "列出改前改后"), id="forced-edits"),
        pytest.param(
            ("用户同意后", "头部记一行「草渲同意」", "02-planning.md", "两份各记一行"),
            id="mark",
        ),
        pytest.param(("草渲重出，这一行就作废，再给用户看",), id="consent-expires"),
        pytest.param(
            ("说过「改完这处就出终版」的除外（怎么算也在 02 那一节）", "新草渲的"),
            id="exception",
        ),
    ],
)
def test_render_qa_spells_out_the_user_viewing(needles):
    """09 有「给用户看草渲」一节，写清停、给什么、定什么、改过以后重新看（I-147）。"""
    show = _section(_spec("render-qa"), "## 给用户看草渲")
    assert lines_with(show, *needles), f"09 该节没有同时含 {needles} 的一行"


def test_final_render_prerequisite_needs_user_watching_draft():
    """10 的前置写明用户看过草渲并同意、Agent 目检没有遗留问题，并指到 09（I-147）。

    整句比对：链接文字「给用户看草渲」里就有「用户」和「草渲」，查散词会被它蒙混过去。
    """
    first_quote = next(
        ln for ln in _spec("final-render").split("\n") if ln.startswith("> 前置")
    )
    assert "正集、大集另须用户本人看过草渲并同意终渲" in first_quote, first_quote
    assert "看过抽帧，没有遗留问题" in first_quote, first_quote
    assert "09-render-qa.md" in first_quote, "10 的前置没有指到 09"


#: 命令清单里「先过 ⑤ / ⑨ 门」的写法；SKILL.md 受字数上限，⑨ 写在同一条注释开头。
PROSE_GATE_RE = re.compile(r"(?<!不用)过(?:了|流水线的)? ⑤ 门")
DRAFT_GATE_RE = re.compile(r"(?<!不用)过(?:了|流水线的)? ⑨ 门|⑨ .*过门才终渲")
#: 清单里真去配音的那一步。话里提到的「index tts 2.5」不算。
DUB_RE = re.compile(r"(?:→ `?|\$P )tts\b")
FENCE_RE = re.compile(r"^ *```.*?^ *```", re.MULTILINE | re.DOTALL)


def _final_step() -> str:
    """→ 「接工作流第 N 步」，N 是 SKILL.md 工作流里终渲那一步。现查：编号重排后，
    还指着旧编号的行就扫不到，下面的条数断言会红。"""
    flow = _section(_router_text(), "## 工作流")
    steps = re.findall(r"^# (\d+)\) ", flow[: flow.index("render --final")], re.M)
    return f"接工作流第 {steps[-1]} 步"


def _orders_ending_in_final_render() -> dict[str, str]:
    """→ {出处: 终渲那一步之前的那段}：能照抄的命令清单（代码块），和一行写完的步骤。

    终渲有三种写法：经编排入口、在 video/ 里直调 remotion、让人接到工作流的终渲那一步。
    扫 SKILL.md、references/ 与两份工程 README 模板；描述性的提及（表格、括注）不在内。
    仓根 README 不扫：它的 quickstart 是三句话的草集，本来就不停。
    """
    go_on = _final_step()
    final = re.compile(
        rf"render --final|remotion render Main \S*out/final\.mp4|{go_on}"
    )
    chain = re.compile(rf"(?:→ `?|\$P )render --final|{go_on}")
    found: dict[str, str] = {}
    for doc in (
        ROUTER,
        *sorted((SKILL_ROOT / "references").glob("*.md")),
        *sorted((SKILL_ROOT / "assets").glob("*/README.md.tmpl")),
    ):
        text = doc.read_text(encoding="utf-8")
        chains = [ln for ln in FENCE_RE.sub("", text).split("\n") if chain.search(ln)]
        for chunk in (*FENCE_RE.findall(text), *chains):
            if m := final.search(chunk):
                no = text[: text.index(chunk)].count("\n") + 1
                found[f"{doc.relative_to(SKILL_ROOT)}:{no}"] = chunk[: m.start()]
    return found


def test_every_copyable_order_passes_the_draft_gate_before_final_render():
    """照抄哪份清单都会先碰到 ⑨ 门：终渲命令之前的那段里写着它（I-147）。

    门只写在规格里不够：Agent 多半是抄命令往下跑，清单里没有这一步就会直接终渲。
    """
    orders = _orders_ending_in_final_render()
    assert len(orders) >= 11, f"只扫到 {sorted(orders)}（写法变了？本门不得空转）"
    missing = sorted(
        k for k, before in orders.items() if not DRAFT_GATE_RE.search(before)
    )
    assert not missing, f"这些清单抄下来会跳过 ⑨ 门直接终渲：{missing}"


def test_every_copyable_order_passes_the_prose_gate_before_dubbing():
    """照抄哪份清单，配音之前都会先碰到 ⑤ 门；零改稿的重配音没有新文案，不在内（I-147）。"""
    orders = {
        k: before[: m.start()]
        for k, before in _orders_ending_in_final_render().items()
        if (m := DUB_RE.search(before)) and "零改稿" not in before
    }
    assert len(orders) >= 5, f"只扫到 {sorted(orders)}（写法变了？本门不得空转）"
    missing = sorted(
        k for k, before in orders.items() if not PROSE_GATE_RE.search(before)
    )
    assert not missing, f"这些清单抄下来，没给用户看过的稿子会直接配音：{missing}"


def test_editing_an_old_episode_stops_twice():
    """改稿迭代：SKILL.md 那一行和 PIPELINE 第五节教人重跑的几处，都带着两道门（I-147）。"""
    (row,) = lines_with(_router_text(), "| 改稿迭代")
    assert (
        "`check` → 过 ⑤ 门 → `tts` → `render` + `qa` → 过 ⑨ 门 → 接工作流第 7 步" in row
        and "只改画面跳过 ⑤ 门和 `tts`" in row  # check 照跑：画面文字复述口播的门在那里
    ), row
    guide = PIPELINE_MD.read_text(encoding="utf-8")
    (rerun,) = lines_with(guide, "改稿后只需重跑：build → tts → render")
    assert "正集、大集 `tts` 前先过 ⑤ 门，终渲前先过 ⑨ 门" in rerun, rerun
    (chain,) = lines_with(guide, "- **配音链**（改 narration 后）")
    assert "改稿后先过 ⑤ 门，再走 `tts` 再生" in chain, chain
    # 增删句以后，全量 check 在 tts 之前必红一条，提示的修法就是重跑 tts：不能顺着它越过 ⑤ 门
    assert "「改稿后未重跑 tts」" in chain and "不能拿它当理由跳过 ⑤ 门" in chain, chain
    (one_key,) = lines_with(guide, "`all` 一键链（")
    assert "正集、大集过了 ⑤ 门才跑它" in one_key, one_key


def test_revoicing_shows_the_new_draft_to_the_user():
    """评审后重配音：换声后的草渲也要给用户看，换声前的同意不算；换过 take 的再看一遍（I-147）。"""
    spec = _spec("tts-voice")
    step = next(ln for ln in spec.split("\n") if ln.startswith("5. 下游全量重推"))
    assert "正集、大集请用户看这版草渲" in step and "换声前的同意不算" in step, step
    takes = next(ln for ln in spec.split("\n") if ln.startswith("6. 完成后按"))
    assert "换过 take 的，从第 5 步重走，⑨ 门也重过" in takes, takes
    assert lines_with(spec, "**延续条款（I-040）**", "改稿后增量重配（先过 ⑤ 门；")


def test_english_script_is_shown_before_it_is_dubbed():
    """英文追配：没给用户看过的英文稿不进几小时的克隆配音（I-147）。"""
    (chain,) = lines_with(_spec("tts-voice"), "- **追配触发**")
    shown = (
        "`check --lang en` → 过 ⑤ 门（正集、大集先把 `narration.en.md` 给用户看过，"
        "见 [05 第十节](./05-prose-refinement.md)）→ **跨语种试听"
    )
    assert shown in chain, chain
    bilingual = _section(PIPELINE_MD.read_text(encoding="utf-8"), "### 双语渲染")
    assert lines_with(
        bilingual, "英文稿先给用户看过再配音", "05-prose-refinement.md"
    ), "PIPELINE 双语渲染一节没有指到 05 第十节"
    (row,) = lines_with(_router_text(), "| 出英文版 / 双语")
    assert "英文稿过 ⑤ 门才配音，英文草渲过 ⑨ 门才终渲" in row, row


def test_taking_over_starts_from_the_marks():
    """换会话接手：SKILL.md 有这一行，先跑 status，再按 02 查两处记号（I-147）。"""
    (row,) = lines_with(_router_text(), "| 换会话接手")
    assert "先跑 `status`" in row and "references/02-planning.md" in row, row
    assert "用户审过文案没有、同意终渲没有" in row, row


def test_rebuilt_worktree_passes_the_draft_gate_before_final_render():
    """10 的重建清单：换机、换 worktree 重出草渲后，先过 ⑨ 门再终渲（I-147）。"""
    step = next(
        ln for ln in _spec("final-render").split("\n") if ln.startswith("6. **render**")
    )
    assert "→ 过 ⑨ 门 → 终渲" in step, step


def test_storyboard_comes_after_the_prose_gate_wherever_the_order_is_listed(capsys):
    """写着「逐字稿之后写分镜」的清单，中间都有「过 ⑤ 门」（I-147）。

    scaffold 建集后打印的步骤、SKILL.md 工作流和 PIPELINE 新集清单，都是 Agent 照着往下做的。
    """
    import engines
    import scaffold

    orders = {
        "SKILL.md 工作流": lines_with(_router_text(), "narration.md →", "storyboard.md")
    }
    for engine, steps in (
        ("remotion", scaffold._next_steps_remotion),
        ("hyperframes", scaffold._next_steps_hyperframes),
    ):
        template = engines.TEMPLATES[engine]
        skel = tomllib.loads((template / "skeleton.toml").read_text(encoding="utf-8"))
        assert steps(template, skel) == 0
        out = capsys.readouterr().out
        orders[f"scaffold（{engine}）"] = lines_with(
            out, "narration.md", "storyboard.md"
        )
    for where, lines in orders.items():
        assert lines, f"{where} 里没找到「逐字稿 → 分镜」那一行（写法变了？）"
        for ln in lines:
            between = ln[ln.index("narration.md") : ln.index("storyboard.md")]
            assert "→ 过 ⑤ 门" in between, f"{where} 没写分镜前先过 ⑤ 门：{ln.strip()}"
    checklist = _section(
        PIPELINE_MD.read_text(encoding="utf-8"), "## 六、新集脚手架清单"
    )
    assert lines_with(checklist, "定稿，过 ⑤ 门再写 ⑥ 分镜"), (
        "PIPELINE 新集清单没写先过 ⑤ 门"
    )


def test_router_sends_script_edits_to_the_prose_gate():
    """改稿迭代也要读 ⑤：审过以后又改的句子，要再请用户看（I-147）。"""
    (row,) = lines_with(_router_text(), "| 改稿迭代")
    assert "⑤" in row.split("|")[3], row


#: SKILL.md 的 qa 调用行：取子命令后的实参（止于行尾注释）。
ROUTER_QA_RE = re.compile(r"pipeline\.py\s+--project\s+\S+\s+qa\b([^#`\n]*)")


def test_router_qa_commands_pass_both_parsers(monkeypatch, tmp_path):
    """SKILL.md 的 qa 命令须过 pipeline.py 与 qa_frames.py 两层 argparse 且带 --check
    （I-008 评审：裸 `qa` 在 qa_frames 处 parser.error，⑨ 修复循环到不了零 FAIL）。

    用真解析器判定而非文本启发式：「有 --video 却缺选择器」同样会红。
    """
    import pipeline
    import qa_frames

    tails = ROUTER_QA_RE.findall(_router_text())
    assert tails, "SKILL.md 里没找到 qa 命令（检测器失效？）"
    monkeypatch.setattr(pipeline, "load_config", lambda root: ({}, {}))
    for tail in tails:
        forwarded: list[list[str]] = []
        monkeypatch.setattr(
            pipeline, "run", lambda cmd, cwd=None: forwarded.append(cmd) or 0
        )
        argv = ["pipeline.py", "--project", str(tmp_path), "qa", *shlex.split(tail)]
        monkeypatch.setattr(sys, "argv", argv)
        with pytest.raises(SystemExit) as outer:
            pipeline.main()
        assert outer.value.code == 0, f"pipeline.py 拒收参数：qa{tail}"
        (cmd,) = forwarded
        inner = cmd[next(i for i, a in enumerate(cmd) if a.endswith("qa_frames.py")) :]
        monkeypatch.setattr(sys, "argv", inner)
        with pytest.raises(SystemExit) as ei:
            qa_frames.main()
        # 过了参数校验即去读 manifest（tmp 工程没有）；parser.error 的退出码是 2
        assert "manifest.json 不存在" in str(ei.value.code), (
            f"qa_frames 拒收参数：qa{tail}"
        )
        assert "--check" in inner, f"qa 未带 --check，过不了 ⑨ 门：qa{tail}"


def test_router_declares_key_invariants_section():
    """路由壳须含「关键不变量」节——速查表答「做什么」，不变量答「什么不能破」。"""
    text = _router_text()
    assert re.search(r"^#{1,6}[^\n]*关键不变量", text, re.MULTILINE), (
        "SKILL.md 缺「关键不变量」节——占位版尚未落地为完整版"
    )


def test_router_declares_subproject_ssot_paths():
    """路由壳自称「内容 SSOT 在 references/、工具 SSOT 在 scripts/」，
    这两条路径须真实。

    双锚点抽取会一次性打断它的全部相对链接，而搬迁前**没有任何检查**覆盖它。
    """
    text = _router_text()
    for rel in ("references/", "scripts/"):
        assert rel in text, f"路由壳未声明 SSOT 路径 {rel}"
        assert (SKILL_ROOT / rel).is_dir(), f"SSOT 路径不存在：{rel}"


def test_render_and_all_never_chain_deliver(monkeypatch, tmp_path):
    """「刻意不串联」是有测试钉住的设计决策——完成行 `>> render 完成` 是 references/10
    钉死的判完成信号，串联外部写操作会在失败时产生混合信号（见 cmd_deliver 注释）。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    # pre-TTS 门走 run_capture（I-122 起读 stdout 的失败项）：补桩，否则真起子进程
    monkeypatch.setattr(
        pipeline, "run_capture", lambda cmd, cwd=None: (0, "{}"), raising=False
    )
    pipeline.cmd_render(tmp_path, {}, final=True)
    # engine=edge：cmd_tts 的 indextts 分支会触 paths.WORKSPACE（pytest CWD 无
    # 哨兵即大声退出），本测试只关心链条里有没有 deliver，不锚工作区。
    pipeline.cmd_all(tmp_path, {"tts": {"engine": "edge"}})
    assert not any("deliver.py" in " ".join(c) for c in commands)


def test_doctor_reports_deliver_root_presence(monkeypatch, tmp_path, capsys):
    """doctor 的 deliver root ℹ️ 行两分支：已配置显示生效值，未配置显示两渠道提示。"""
    import pipeline

    monkeypatch.setenv("VIBE_VIDEO_DELIVER_ROOT", "/tmp/some-dv")
    pipeline.cmd_doctor(tmp_path, {}, None)
    assert "交付归档根: /tmp/some-dv" in capsys.readouterr().out
    monkeypatch.delenv("VIBE_VIDEO_DELIVER_ROOT")
    pipeline.cmd_doctor(tmp_path, {}, None)
    assert "交付归档未配置" in capsys.readouterr().out


def test_doctor_offline_tts_server_is_warning_not_failure(
    monkeypatch, tmp_path, capsys
):
    """服务按需启停（references/07「服务生命周期」）：离线是常态，doctor 报 ⚠️ 不置失败。

    其余检查全绿时退出码必须为 0——离线计入失败会让 doctor 在正常关停态恒红，
    反过来诱导 Agent 预启动服务。
    """
    import pipeline

    cfg = offline_doctor_project(tmp_path, monkeypatch)
    rc = pipeline.cmd_doctor(tmp_path, cfg, None)
    out = capsys.readouterr().out
    assert rc == 0, out
    assert "⚠️  IndexTTS 服务未在线" in out and "按需拉起" in out, out
    assert "❌" not in out, out


# ---------------- 语言维度（--lang：注册 / 转发 / 缺省语义 / 完成行 / 预检） ----------------

#: 挂 --lang 的九个子命令（doctor/stages/clean-samples 刻意不挂）
LANG_CMDS = (
    "build",
    "check",
    "tts",
    "captions",
    "render",
    "qa",
    "deliver",
    "status",
    "all",
)
TMPL = SKILL_ROOT / "assets" / "video-skeleton"


@pytest.mark.parametrize("subcommand", LANG_CMDS)
def test_cli_registers_lang_flag(subcommand):
    result = subprocess.run(
        [sys.executable, str(PIPELINE_PY), subcommand, "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "--lang" in result.stdout


def test_cli_doctor_stages_clean_samples_have_no_lang_flag():
    """doctor 打印全部声明语言（无需选择）、stages/clean-samples 与工程语言无关。"""
    for subcommand in ("doctor", "stages", "clean-samples"):
        result = subprocess.run(
            [sys.executable, str(PIPELINE_PY), subcommand, "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert "--lang" not in result.stdout


def test_lang_default_policy_split_by_cost():
    """缺省语义按命令代价分类：build/check/captions/status 全部声明语言；
    tts/render/deliver/all 仅主语言，声明多语言而未指定时报错点名 --lang。"""
    import pipeline

    multi = {"narration": {"langs": ["zh", "en"]}}
    single = {"narration": {"langs": ["zh"]}}
    for cheap in ("build", "check", "captions", "status"):
        assert pipeline.resolve_langs(cheap, None, multi) == ["zh", "en"]
    for expensive in ("tts", "render", "deliver", "all"):
        with pytest.raises(ValueError, match="--lang"):
            pipeline.resolve_langs(expensive, None, multi)
        assert pipeline.resolve_langs(expensive, None, single) == ["zh"]
    # 显式给值恒优先（含昂贵命令的多值/all）
    assert pipeline.resolve_langs("tts", "en", multi) == ["en"]
    assert pipeline.resolve_langs("tts", "zh,en", multi) == ["zh", "en"]
    assert pipeline.resolve_langs("tts", "all", multi) == ["zh", "en"]
    with pytest.raises(ValueError, match="未在本集 narration.langs 声明"):
        pipeline.resolve_langs("tts", "en", single)


def test_expensive_multi_lang_errors_at_cli(tmp_path):
    """端到端：声明多语言的集缺省跑 tts ⇒ argparse 报错退出、stderr 指点 --lang。"""
    ep = tmp_path / "ep"
    ep.mkdir()
    (ep / "pipeline.toml").write_text(
        '[episode]\nslug = "ep"\n[narration]\ntarget_minutes = [1.0, 2.0]\n'
        'langs = ["zh", "en"]\n[tts]\nengine = "edge"\n',
        encoding="utf-8",
    )
    r = subprocess.run(
        [sys.executable, str(PIPELINE_PY), "--project", str(ep), "tts"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode != 0
    assert "--lang" in r.stderr


def test_build_check_default_all_declared_langs(monkeypatch, tmp_path):
    """build/check 缺省逐语言顺序执行（cfg mock 双语 ⇒ 两次调用、flag 逐语言）。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    cfg = {"narration": {"langs": ["zh", "en"]}}
    pipeline.cmd_build(tmp_path, cfg)
    seen = [c[c.index("--lang") + 1] for c in commands]
    assert seen == ["zh", "en"]
    pipeline.cmd_check(tmp_path, cfg)
    # check_script 每语言一次 + archify 覆盖门一次（语言无关）
    assert len(commands) == 5
    assert all("build_narration.py" not in " ".join(c) for c in commands[2:])


def test_build_accept_forwards_to_translation_langs_only(monkeypatch, tmp_path):
    """build --accept 只转发给译稿语言；选中语言全是主语言时报错而非静默丢弃。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    cfg = {"narration": {"langs": ["zh", "en"]}}
    assert pipeline.cmd_build(tmp_path, cfg, accept="p0-01") == 0
    by_lang = {c[c.index("--lang") + 1]: c for c in commands}
    assert "--accept" not in by_lang["zh"]
    assert by_lang["en"][by_lang["en"].index("--accept") + 1] == "p0-01"
    commands.clear()
    assert pipeline.cmd_build(tmp_path, cfg, ["zh"], accept="all") != 0
    assert commands == []


def test_diagnostics_survive_unregistered_declared_lang(tmp_path, capsys):
    """narration.langs 含未注册语言码：config FAIL 已报，status/doctor（配置有病
    也必须能跑）不得在路径派生处以 traceback 结束——未注册码被滤除。"""
    import pipeline

    assert pipeline.declared_langs({"narration": {"langs": ["zh", "EN"]}}) == ["zh"]
    assert pipeline.declared_langs({"narration": {"langs": "zh"}}) == ["zh"]
    (tmp_path / "script").mkdir()
    cfg = {"narration": {"langs": ["zh", "EN"]}, "tts": {"engine": "edge"}}
    assert pipeline.cmd_status(tmp_path, cfg) == 0
    pipeline.cmd_doctor(tmp_path, cfg)
    assert "声明语言：zh（" in capsys.readouterr().out


def test_tts_lang_en_forwards_narration_lang_not_lang(monkeypatch, tmp_path):
    """tts --lang en：薄包装收 --narration-lang en，且**不再传 --lang**
    （tts.py 自解析，zh digest 不变）。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    cfg = {"narration": {"langs": ["zh", "en"]}, "tts": {"engine": "edge"}}
    assert (
        pipeline.cmd_tts(
            tmp_path,
            cfg,
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
            langs=["en"],
        )
        == 0
    )
    cmd = commands[0]
    assert cmd[cmd.index("--narration-lang") + 1] == "en"
    assert "--lang" not in cmd


def test_tts_en_engine_view_overrides(monkeypatch, tmp_path):
    """en 的引擎/音色走 for_lang 覆写视图：edge→indextts 换档、voice 透传；
    zh 无覆写时不传 --voice（命令 token 与现状一致）。"""
    import pipeline

    monkeypatch.setenv("VIBE_VIDEO_WORKSPACE", str(tmp_path))
    (tmp_path / ".vibe-video-root").touch()  # 工作区哨兵：tts.ref 相对工作区根解析
    (tmp_path / "voices").mkdir()
    (tmp_path / "voices" / "en.wav").write_bytes(b"ref")
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    cfg = {
        "narration": {"langs": ["zh", "en"]},
        "tts": {
            "engine": "edge",
            "en": {
                "engine": "indextts",
                "ref": "voices/en.wav",
                "ref_sha1": "abc123def456",
                "style": "sunny",
            },
        },
    }
    assert (
        pipeline.cmd_tts(
            tmp_path,
            cfg,
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
            langs=["en"],
        )
        == 0
    )
    en_cmd = commands[0]
    assert en_cmd[en_cmd.index("--engine") + 1] == "indextts"
    assert en_cmd[en_cmd.index("--ref") + 1] == str(tmp_path / "voices" / "en.wav")
    assert en_cmd[en_cmd.index("--expect-ref-sha1") + 1] == "abc123def456"
    assert en_cmd[en_cmd.index("--style") + 1] == "sunny"
    assert (
        pipeline.cmd_tts(
            tmp_path,
            cfg,
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
            langs=["zh"],
        )
        == 0
    )
    zh_cmd = commands[1]
    assert zh_cmd[zh_cmd.index("--engine") + 1] == "edge"
    assert "--voice" not in zh_cmd
    assert "--ref" not in zh_cmd

    cfg2 = {"tts": {"engine": "edge", "en": {"voice": "en-US-GuyNeural"}}}
    assert (
        pipeline.cmd_tts(
            tmp_path,
            cfg2,
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
            langs=["en"],
        )
        == 0
    )
    voice_cmd = commands[2]
    assert voice_cmd[voice_cmd.index("--voice") + 1] == "en-US-GuyNeural"


def test_render_zh_tokens_unchanged_en_gets_props(monkeypatch, tmp_path):
    """zh 渲染命令 token 序列与单语言时代逐字一致（无 --props、draft.mp4）；
    en 追加 --props '{"lang":"en"}' 且输出名 draft.en.mp4。"""
    import pipeline

    _renderable_lang_project(tmp_path)  # en 侧需过旧骨架预检
    (tmp_path / "video" / "node_modules").mkdir(parents=True)  # 跳过 install 分支
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    pipeline.cmd_render(tmp_path, {"narration": {"langs": ["zh"]}}, final=False)
    zh = commands[0]
    assert "../out/draft.mp4" in zh
    assert "--props" not in zh
    pipeline.cmd_render(
        tmp_path, {"narration": {"langs": ["zh", "en"]}}, final=True, langs=["en"]
    )
    en = commands[1]
    assert "../out/final.en.mp4" in en
    assert en[en.index("--props") + 1] == '{"lang":"en"}'


def _renderable_lang_project(root: Path) -> None:
    """构造能通过旧骨架预检的 en 渲染面：模板五文件 + i18n.tsx + 对齐句 id。"""
    import json
    import shutil

    import pipeline

    for rel in pipeline._SKELETON_I18N_FILES:
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(TMPL / rel, dst)
    (root / "video" / "src" / "i18n.tsx").write_text(
        "// i18n stub（预检只查存在）\n", encoding="utf-8"
    )
    items = [{"id": "p0-01", "scene": "P0", "text": "Hello.", "durationSec": 1.0}]
    (root / "script").mkdir(exist_ok=True)
    (root / "script" / "narration.en.json").write_text(
        json.dumps(items), encoding="utf-8"
    )
    (root / "video" / "public" / "audio" / "en").mkdir(parents=True, exist_ok=True)
    (root / "video" / "public" / "audio" / "en" / "manifest.json").write_text(
        json.dumps(items), encoding="utf-8"
    )


def test_render_en_skeleton_preflight_missing_i18n(monkeypatch, tmp_path, capsys):
    """旧骨架预检三态之一：缺 i18n.tsx ⇒ 大声失败、不启动渲染命令。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    rc = pipeline.cmd_render(
        tmp_path, {"narration": {"langs": ["zh", "en"]}}, final=False, langs=["en"]
    )
    assert rc == 1
    out = capsys.readouterr().out
    assert "i18n.tsx" in out and "静默产出中文版" in out
    assert not commands  # 预检失败 ⇒ 不进渲染


def test_render_en_skeleton_preflight_fingerprint_mismatch(
    monkeypatch, tmp_path, capsys
):
    """旧骨架预检三态之二：骨架文件与模板指纹不符（旧代集）⇒ 失败并点名文件。"""
    import pipeline

    _renderable_lang_project(tmp_path)
    # 改动一个 frozen 文件的内容 ⇒ 指纹失配（模拟停在旧代的集）
    sub = tmp_path / "video" / "src" / "components" / "Subtitle.tsx"
    sub.write_text(
        sub.read_text(encoding="utf-8") + "\n// local drift\n", encoding="utf-8"
    )
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    rc = pipeline.cmd_render(
        tmp_path, {"narration": {"langs": ["zh", "en"]}}, final=False, langs=["en"]
    )
    assert rc == 1
    out = capsys.readouterr().out
    assert "Subtitle.tsx" in out and "指纹" in out
    assert not commands


def test_render_en_skeleton_preflight_passes(monkeypatch, tmp_path):
    """旧骨架预检三态之三：新代骨架（模板一致 + 句 id 对齐）⇒ 放行进渲染。"""
    import pipeline

    _renderable_lang_project(tmp_path)
    (tmp_path / "video" / "node_modules").mkdir(parents=True)
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    assert (
        pipeline.cmd_render(
            tmp_path, {"narration": {"langs": ["zh", "en"]}}, final=False, langs=["en"]
        )
        == 0
    )
    assert commands and "--props" in commands[0]


def test_resolve_qa_lang_infer_and_conflict():
    """qa 恒单语言：显式优先；文件名 .<lang>.mp4 推断、无后缀 = 主语言产物；
    推断与显式冲突即报错（含「--lang en + 无后缀的 zh 槽位」——en 时间轴抽 zh
    视频会句边界静默错位）；推断出的语言同样须已声明。"""
    import pipeline

    multi = {"narration": {"langs": ["zh", "en"]}}
    assert pipeline.resolve_qa_lang(None, "out/draft.mp4", multi) == "zh"
    assert pipeline.resolve_qa_lang(None, "out/draft.en.mp4", multi) == "en"
    assert pipeline.resolve_qa_lang(None, None, multi) == "zh"
    assert pipeline.resolve_qa_lang("en", "out/draft.en.mp4", multi) == "en"
    with pytest.raises(ValueError, match="无语言后缀"):
        pipeline.resolve_qa_lang("en", "out/draft.mp4", multi)
    with pytest.raises(ValueError, match="冲突"):
        pipeline.resolve_qa_lang("zh", "out/draft.en.mp4", multi)
    with pytest.raises(ValueError, match="恒单语言"):
        pipeline.resolve_qa_lang("zh,en", None, multi)
    with pytest.raises(ValueError, match="未在本集 narration.langs 声明"):
        pipeline.resolve_qa_lang(
            None, "out/draft.en.mp4", {"narration": {"langs": ["zh"]}}
        )
    # --compare 两路径同等参与推断：此前只看 --video，en 对拍会静默用 zh 时间轴
    ab_en = ["out/final.en.mp4", "out/draft.en.mp4"]
    assert pipeline.resolve_qa_lang(None, None, multi, ab_en) == "en"
    assert pipeline.resolve_qa_lang("en", None, multi, ab_en) == "en"
    with pytest.raises(ValueError, match="冲突"):
        pipeline.resolve_qa_lang("zh", None, multi, ab_en)
    with pytest.raises(ValueError, match="指向不同语言"):
        pipeline.resolve_qa_lang(None, None, multi, ["out/final.mp4", ab_en[1]])


def test_qa_scale_inference_accepts_draft_en(monkeypatch, tmp_path):
    """--check 的 scale 推断按 draft 前缀（兼容 draft.en.mp4），非全名相等。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    cfg = {"narration": {"langs": ["zh", "en"]}, "render": {"draft_scale": 0.5}}
    pipeline.cmd_qa(
        tmp_path, cfg, "out/draft.en.mp4", None, None, [], True, None, lang="en"
    )
    cmd = commands[0]
    assert cmd[cmd.index("--scale") + 1] == "0.5"
    assert cmd[cmd.index("--lang") + 1] == "en"


def test_per_lang_completion_lines(monkeypatch, tmp_path, capsys):
    """完成行按语言分打：多语言逐语言打 `>> <cmd> 完成（<lang>，…s）`；
    单语言不打语言完成行（保持 main 总行的现状形态）。"""
    import pipeline

    monkeypatch.setattr(pipeline, "run", lambda cmd, cwd=None: 0)
    cfg = {"narration": {"langs": ["zh", "en"]}}
    assert pipeline.cmd_build(tmp_path, cfg) == 0
    out = capsys.readouterr().out
    assert ">> build 完成（zh，" in out
    assert ">> build 完成（en，" in out
    assert pipeline.cmd_build(tmp_path, {"narration": {"langs": ["zh"]}}) == 0
    assert "完成（zh，" not in capsys.readouterr().out


def test_per_lang_failure_names_language(monkeypatch, tmp_path, capsys):
    """某语言失败：不打该语言完成行、即断不跑后续语言、点名失败语言与退出码。"""
    import pipeline

    calls: list[list[str]] = []

    def flaky(cmd, cwd=None):
        calls.append(cmd)
        return 1 if len(calls) == 2 else 0  # en（第二次）失败

    monkeypatch.setattr(pipeline, "run", flaky)
    rc = pipeline.cmd_build(tmp_path, {"narration": {"langs": ["zh", "en"]}})
    assert rc == 1
    out = capsys.readouterr().out
    assert "❌ build 语言 en 失败" in out
    assert "完成（en" not in out
    assert pipeline._FAILED_LANGS == ["en"]
    assert len(calls) == 2  # 失败即断


def test_main_summary_line_aggregates_languages(monkeypatch, tmp_path, capsys):
    """main 总行 = 汇总：全部语言成功才 `>> <cmd> 完成`；失败语言点名 `未完成`。"""
    import pipeline

    monkeypatch.setattr(pipeline, "load_config", lambda root: ({}, {}))
    monkeypatch.setattr(pipeline, "run", lambda cmd, cwd=None: 0)
    monkeypatch.setattr(
        sys, "argv", ["pipeline.py", "--project", str(tmp_path), "build"]
    )
    with pytest.raises(SystemExit) as ei:
        pipeline.main()
    assert ei.value.code == 0
    out = capsys.readouterr().out
    assert ">> build 完成（" in out and "未完成" not in out

    monkeypatch.setattr(pipeline, "run", lambda cmd, cwd=None: 1)
    monkeypatch.setattr(
        sys, "argv", ["pipeline.py", "--project", str(tmp_path), "build"]
    )
    with pytest.raises(SystemExit) as ei2:
        pipeline.main()
    assert ei2.value.code == 1
    out2 = capsys.readouterr().out
    assert ">> build 未完成（失败语言：zh，" in out2


def test_status_reports_per_language_and_lock(monkeypatch, tmp_path, capsys):
    """status 按声明语言分行；en 加译稿基线锁新鲜度行（失配点名）。"""
    import hashlib
    import json

    import pipeline

    (tmp_path / "video" / "src").mkdir(parents=True)
    (tmp_path / "video" / "src" / "timing.json").write_text(
        json.dumps(timing_constants()),
        encoding="utf-8",
    )
    zh_items = [{"id": "p0-01", "scene": "P0", "text": "你好。"}]
    (tmp_path / "script").mkdir()
    (tmp_path / "script" / "narration.json").write_text(
        json.dumps(zh_items), encoding="utf-8"
    )
    digest = hashlib.sha1("你好。".encode()).hexdigest()[:12]
    # 锁与主稿一致 ⇒ ✅（锁形态同 build_narration：{句id: {zh, en}}）
    (tmp_path / "script" / "narration.en.lock.json").write_text(
        json.dumps({"p0-01": {"zh": digest, "en": "0" * 12}}), encoding="utf-8"
    )
    assert pipeline.cmd_status(tmp_path, {"narration": {"langs": ["zh", "en"]}}) == 0
    out = capsys.readouterr().out
    assert "阶段新鲜度（en，" in out  # 多语言标题带语言名
    assert "与主稿一致" in out
    assert "narration.en.json" in out and "audio/en/manifest.json" in out
    # 主稿改稿 ⇒ 锁失配 ⇒ ⚠️ 点名
    (tmp_path / "script" / "narration.json").write_text(
        json.dumps([{"id": "p0-01", "scene": "P0", "text": "你好，改稿。"}]),
        encoding="utf-8",
    )
    assert pipeline.cmd_status(tmp_path, {"narration": {"langs": ["zh", "en"]}}) == 0
    assert "主稿已改" in capsys.readouterr().out


def test_scan_and_clean_orphan_browsers_respects_safety_boundaries():
    """I-033：只识别 Headless 与自动化可见 Chrome 主进程，只杀 ppid==1 孤儿，绝不触碰日常个人 Chrome（含 Browser Validation Protocol 调试端口）与在途实例。"""
    import signal
    import pipeline

    fake_ps = "\n".join(
        [
            # 1. 用户日常个人 Chrome（ppid=1，但无 --headless 且无自动化临时 profile）——绝不命中
            "1001    1 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome --profile-directory=Default",
            # 2. 用户按 Browser Validation Protocol 启用了 --remote-debugging-port=9222 的日常 Chrome 主 profile——绝不命中（白名单保护）
            "1002    1 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome --remote-debugging-port=9222 --user-data-dir=/Users/demo/Library/Application Support/Google/Chrome",
            # 3. Renderer/GPU 子进程（含 --type=）——绝不命中
            "1003    1 /Applications/Google Chrome.app/Contents/Frameworks/Google Chrome Helper.app/Contents/MacOS/Google Chrome Helper --type=renderer --headless",
            # 4. chrome_crashpad_handler 辅助进程（无 --type= 但非主浏览器 exe）——绝不命中
            "1004    1 /Applications/Google Chrome.app/Contents/Frameworks/Google Chrome Framework.framework/Versions/134.0.0.0/Helpers/chrome_crashpad_handler --monitor-self-annotation=ptype=crashpad-handler",
            # 5. 用户在终端执行的 grep / zsh / python 命令含有 'Google Chrome --headless' 文本——绝不命中
            "1005    1 /bin/zsh -c grep 'Google Chrome --headless'",
            # 6. 在途 Headless 自动化主进程（ppid=4321 != 1）——命中为 active，绝不清理
            "1006 4321 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome --headless --user-data-dir=/var/folders/xx/playwright_chromiumdev_profile-live",
            # 7. 孤儿 Headless 主进程（ppid=1）——命中且应被 SIGTERM 回收
            "1007    1 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome --headless --user-data-dir=/var/folders/xx/playwright_chromiumdev_profile-orphan1",
            # 8. 孤儿自动化可见 Chrome 主进程（ppid=1，无 --headless，但带临时 /tmp 目录）——命中且应被 SIGTERM 回收
            "1008    1 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome --user-data-dir=/tmp/browser-data-demo",
        ]
    )
    found = pipeline.scan_automation_browsers(fake_ps)
    by_pid = {p["pid"]: p for p in found}
    assert set(by_pid) == {1006, 1007, 1008}
    assert by_pid[1006]["orphan"] is False
    assert by_pid[1007]["orphan"] is True and by_pid[1007]["kind"] == "headless"
    assert (
        by_pid[1008]["orphan"] is True and by_pid[1008]["kind"] == "visible-automation"
    )

    killed: list[tuple[int, int]] = []
    cleaned = pipeline.clean_orphan_browsers(
        found, kill_fn=lambda pid, sig: killed.append((pid, sig))
    )
    assert [p["pid"] for p in cleaned] == [1007, 1008]
    assert killed == [(1007, signal.SIGTERM), (1008, signal.SIGTERM)]


def test_doctor_clean_browsers_flag_cleans_orphans(monkeypatch, tmp_path, capsys):
    """I-033：doctor 缺省对孤儿进程打 ⚠️ 告警，传 clean_browsers=True 时一键回收并打 ✅。"""
    import json
    import pipeline

    (tmp_path / "video" / "src").mkdir(parents=True)
    (tmp_path / "video" / "src" / "timing.json").write_text(
        json.dumps(timing_constants()),
        encoding="utf-8",
    )
    fake_orphans = [
        {
            "pid": 2001,
            "ppid": 1,
            "kind": "headless",
            "orphan": True,
            "cmd": "Google Chrome --headless",
        }
    ]
    monkeypatch.setattr(pipeline, "scan_automation_browsers", lambda: fake_orphans)
    monkeypatch.setattr(pipeline, "clean_orphan_browsers", lambda procs: list(procs))

    assert pipeline.cmd_doctor(tmp_path, {}, None, clean_browsers=False) == 0
    out_warn = capsys.readouterr().out
    assert "检测到自动化浏览器孤儿进程 1 个" in out_warn
    assert "doctor --clean-browsers" in out_warn

    assert pipeline.cmd_doctor(tmp_path, {}, None, clean_browsers=True) == 0
    out_clean = capsys.readouterr().out
    assert "已清理自动化浏览器孤儿进程 1 个" in out_clean


# ---------------- tts.duration_factor 透传（I-044 语速校准通道） ----------------


def _indextts_cfg(duration_factor=None) -> dict:
    tts = {
        "engine": "indextts",
        "ref": "voices/me.wav",
        "ref_sha1": "abc123def456",
        "style": "story",
    }
    if duration_factor is not None:
        tts["duration_factor"] = duration_factor
    return {"tts": tts}


def _indextts_workspace(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("VIBE_VIDEO_WORKSPACE", str(tmp_path))
    (tmp_path / ".vibe-video-root").touch()
    (tmp_path / "voices").mkdir()
    (tmp_path / "voices" / "me.wav").write_bytes(b"ref")


def test_tts_command_bytes_unchanged_without_duration_factor(monkeypatch, tmp_path):
    """I-044 最大回归风险钉：键缺省 ⇒ 命令行字节不变 ⇒ 摘要不变 ⇒ 存量集零重合成。
    命令列表与通道落地前的历史形态逐 token 相等（不是只查「不含 df token」——
    那样插入位置漂移会漏网）。"""
    import pipeline

    _indextts_workspace(monkeypatch, tmp_path)
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    assert (
        pipeline.cmd_tts(
            tmp_path,
            _indextts_cfg(),
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
        )
        == 0
    )
    expected = [
        "uv",
        "run",
        "--no-project",
        "--with",
        "mutagen",
        str(tmp_path / "scripts" / "tts.py"),
        "--engine",
        "indextts",
        "--narration-lang",
        "zh",
        "--ref",
        str(tmp_path / "voices" / "me.wav"),
        "--expect-ref-sha1",
        "abc123def456",
        "--style",
        "story",
    ]
    assert commands[0] == expected


def test_tts_forwards_duration_factor_from_config(monkeypatch, tmp_path):
    """显式校准值透传 tts.py（值随 cfg），落点与 --style 同分支。"""
    import pipeline

    _indextts_workspace(monkeypatch, tmp_path)
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    assert (
        pipeline.cmd_tts(
            tmp_path,
            _indextts_cfg(1.24),
            plan=False,
            force=False,
            steady=None,
            style=None,
            skip_pre_tts=True,
        )
        == 0
    )
    cmd = commands[0]
    assert cmd[cmd.index("--duration-factor") + 1] == "1.24"
    # 紧跟 --style 的值之后（与直调 tts.py 的参数形态同构）
    assert cmd[cmd.index("--style") + 2] == "--duration-factor"


def test_tts_en_inherits_base_duration_factor(monkeypatch, tmp_path):
    """df 是整集校准（不进逐语言覆写表白名单）：en 经 for_lang 视图继承基础层。"""
    import pipeline

    _indextts_workspace(monkeypatch, tmp_path)
    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    cfg = _indextts_cfg(1.24)
    cfg["narration"] = {"langs": ["zh", "en"]}
    for i, lang in enumerate(("en", "zh")):
        assert (
            pipeline.cmd_tts(
                tmp_path,
                cfg,
                plan=False,
                force=False,
                steady=None,
                style=None,
                skip_pre_tts=True,
                langs=[lang],
            )
            == 0
        )
        cmd = commands[i]
        assert cmd[cmd.index("--duration-factor") + 1] == "1.24"
        assert cmd[cmd.index("--narration-lang") + 1] == lang


def test_all_chain_never_carries_duration_factor(monkeypatch, tmp_path):
    """all 一键链结构性与 df 无涉：edge 集走 edge 分支（df 不被读取）；
    indextts 集在入口预检即拦（既有测试），链内永不出现 df token。"""
    import pipeline

    commands: list[list[str]] = []
    monkeypatch.setattr(
        pipeline, "run", lambda cmd, cwd=None: commands.append(cmd) or 0
    )
    # pre-TTS 门走 run_capture（I-122 起读 stdout 的失败项）：补桩，否则真起子进程
    monkeypatch.setattr(
        pipeline, "run_capture", lambda cmd, cwd=None: (0, "{}"), raising=False
    )
    monkeypatch.setattr(pipeline, "cmd_build", lambda *a, **k: 0)
    monkeypatch.setattr(pipeline, "cmd_check", lambda *a, **k: 0)
    monkeypatch.setattr(pipeline, "cmd_render", lambda *a, **k: 0)
    cfg = {"tts": {"engine": "edge", "duration_factor": 1.24}}
    assert pipeline.cmd_all(tmp_path, cfg) == 0
    assert any("tts.py" in " ".join(c) for c in commands), "存在性 guard 防空转"
    assert not any("--duration-factor" in c for c in commands)


# ---------------- pre-TTS 前置门 × 改稿再生（I-122）----------------
#
# cmd_tts 先过 check_script --pre-tts；check_budget 曾把「manifest 与现稿一致」这道合成后
# 才成立的不变式带进合成前门集，改稿增删或改写句子后重跑 tts（正是让两者重新一致的动作）
# 被它自己拦下。本节让门真跑（sys.executable 直调 check_script，不依赖 uv 二进制），
# tts.py 命令进程内跑 tts.main()，合成进计数替身：门红 ⇒ 合成调用数为 0 可以直接数出来。

CFG_WIDE = "[narration]\ntarget_minutes = [0.0, 99.0]\nchars_per_min = 280\n"
TRAP_ADDED = {"id": "p1-03", "scene": "P1", "text": "论文发表于 2026 年六月。"}


def _gate_real_tts_fake(monkeypatch, root: Path):
    """→ (synth_ids, dispatched)：pre-TTS 门真跑；tts.py 命令进程内跑 tts.main()，
    synth_edge 换成只记句 id、写 mp3/.sha、回 manifest 行的替身。run 也一并替换：
    基线代码的门调用走 run，替身须两头都接住，红才红在断言而非 AttributeError。"""
    import asyncio

    import pipeline
    import tts

    synth_ids: list[str] = []
    dispatched: list[list[str]] = []

    async def fake_synth(sem, item, force, voice, rate, out_dir, lang):
        synth_ids.append(item["id"])
        (out_dir / f"{item['id']}.mp3").write_bytes(b"ID3" + item["id"].encode())
        (out_dir / f"{item['id']}.sha").write_text("0" * 40, encoding="utf-8")
        return {**item, "durationSec": 2.5}

    monkeypatch.setattr(tts, "synth_edge", fake_synth)

    def gate(cmd: list[str]) -> tuple[int, str]:
        # cmd = uv run --no-project <check_script.py> --project <root> …：剥 uv 三 token 直调
        r = subprocess.run(
            [sys.executable, *cmd[3:]], capture_output=True, text=True, check=False
        )
        out = r.stdout + r.stderr
        print(out)  # 真 run / run_capture 都回显子进程输出，替身保同形态
        return r.returncode, out

    def run(cmd: list[str], cwd: Path | None = None) -> int:
        if any(t.endswith("check_script.py") for t in cmd):
            return gate(cmd)[0]
        dispatched.append(cmd)
        k = next(i for i, t in enumerate(cmd) if t.endswith("tts.py"))
        monkeypatch.setattr(
            sys, "argv", ["tts.py", "--project", str(root), *cmd[k + 1 :]]
        )
        asyncio.run(tts.main())
        return 0

    def run_capture(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
        return gate(cmd)

    monkeypatch.setattr(pipeline, "run", run)
    monkeypatch.setattr(pipeline, "run_capture", run_capture, raising=False)
    return synth_ids, dispatched


def _tts(root: Path) -> int:
    import pipeline

    return pipeline.cmd_tts(root, {"tts": {"engine": "edge"}}, False, False, None, None)


def test_tts_reruns_after_script_edit_despite_stale_manifest(project, monkeypatch):
    """I-122 核心钉子：改稿新增一句、manifest 仍是旧稿四句——cmd_tts 必须下达合成，
    且合成后 manifest 与现稿重新一致（全量 check 的句 id 集门随即转绿）。"""
    (project / "pipeline.toml").write_text(CFG_WIDE, encoding="utf-8")
    edit_narration(project, lambda items: items.append(dict(ADDED_SENTENCE)))
    synth_ids, dispatched = _gate_real_tts_fake(monkeypatch, project)
    assert _tts(project) == 0
    assert len(dispatched) == 1
    assert synth_ids == ["p0-01", "p0-02", "p1-01", "p1-02", "p1-03"]
    man = json.loads(
        (project / "video/public/audio/manifest.json").read_text(encoding="utf-8")
    )
    assert [i["id"] for i in man] == synth_ids


def test_tts_pre_gate_still_blocks_on_reading_trap(project, monkeypatch):
    """前置门其余文本门照常拦截：新增句带读法陷阱 ⇒ 不下达 tts.py、合成调用数为 0。
    陷阱句同时是新增句（句集也过期）：过期只免掉实测口径，免不掉文本门——
    「过期即跳过全部前置门」的过度修复会在本例露头。"""
    (project / "pipeline.toml").write_text(CFG_WIDE, encoding="utf-8")
    edit_narration(project, lambda items: items.append(dict(TRAP_ADDED)))
    synth_ids, dispatched = _gate_real_tts_fake(monkeypatch, project)
    assert _tts(project) == 1
    assert dispatched == []
    assert synth_ids == []


def test_tts_pre_gate_failure_message_lists_actual_fails(project, monkeypatch, capsys):
    """失败文案从门的 --json 输出派生：逐条点名实际失败项，不再手抄成因清单。"""
    (project / "pipeline.toml").write_text(CFG_WIDE, encoding="utf-8")
    edit_narration(project, lambda items: items[0].update(text=TRAP_ADDED["text"]))
    _gate_real_tts_fake(monkeypatch, project)
    assert _tts(project) == 1
    out = capsys.readouterr().out
    tail = out[out.rindex("pre-TTS 前置门未过") :]
    assert "pre-TTS 前置门未过（1 项）：" in tail and "两千零二十六" in tail
    assert "预算超窗/读法陷阱/非法标注任一命中" not in tail


def test_tts_pre_gate_falls_back_when_gate_emits_no_json(project, monkeypatch, capsys):
    """门崩溃或没产出 JSON：编排层照样子进程退出码返回，并说明未拿到失败项清单。"""
    import pipeline

    (project / "pipeline.toml").write_text(CFG_WIDE, encoding="utf-8")
    monkeypatch.setattr(pipeline, "run", lambda cmd, cwd=None: 0)
    monkeypatch.setattr(
        pipeline, "run_capture", lambda cmd, cwd=None: (2, ""), raising=False
    )
    assert _tts(project) == 2
    assert "pre-TTS 前置门未过（退出码 2，未产出失败项清单）" in capsys.readouterr().out


def _tts_help() -> str:
    """`tts --help` 的 stdout；COLUMNS 钉宽，防 argparse 在连字符处折行（断言按整句锚）。"""
    env = {**os.environ, "COLUMNS": "200"}
    result = subprocess.run(
        [sys.executable, str(PIPELINE_PY), "tts", "--help"],
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert result.returncode == 0
    return result.stdout


def test_pipeline_cli_registers_skip_pre_tts_flag():
    """tts 子命令 --help 须注册 --skip-pre-tts：逃生口的唯一规格出处（references 不登记）。"""
    assert "--skip-pre-tts" in _tts_help()


def test_skip_pre_tts_help_points_to_gate_list():
    """--skip-pre-tts 的括注不再手抄门清单，指向 check_script.py --pre-tts（清单的唯一定义处）。"""
    help_out = _tts_help()
    assert "清单以 check_script.py --pre-tts 为准" in help_out
    assert "预算/读法陷阱/标注合法性" not in help_out


def test_last_json_object_reads_tail_object_and_falls_back():
    """run_capture 的机读面解析：顶层 `{` / `}` 独占一行；解析不出或不是对象 → 空字典。"""
    import pipeline

    gate_out = (
        '>> pre-TTS 前置门 · x · 4 句\n  估算口径：4 字\n{\n "fails": [\n'
        '  "FAIL 甲"\n ],\n "warns": []\n}\n'
    )
    assert pipeline.last_json_object(gate_out) == {"fails": ["FAIL 甲"], "warns": []}
    assert pipeline.last_json_object("没有任何 JSON 的输出\n") == {}
    assert pipeline.last_json_object('{\n "fails": [\n') == {}
    assert pipeline.last_json_object("[1, 2]") == {}


def test_run_capture_echoes_output_and_returns_rc(capsys):
    """run_capture 是新的子进程入口，契约三条一并钉住：退出码透传、stdout 交给调用方读
    机读面、stdout 与 stderr 照 run() 的形态回显（不吞 traceback）。"""
    import pipeline

    rc, out = pipeline.run_capture(
        [
            sys.executable,
            "-c",
            "import sys; print('gate-out'); sys.stderr.write('gate-err\\n'); sys.exit(3)",
        ]
    )
    assert (rc, out) == (3, "gate-out\n")
    shown = capsys.readouterr()
    assert shown.out.startswith("\n$ ") and "gate-out" in shown.out
    assert "gate-err" in shown.err
