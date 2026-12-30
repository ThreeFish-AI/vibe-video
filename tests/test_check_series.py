"""check_series 八条规则的判定（tmp 平铺工作区，不依赖真实剧集状态）。

双锚点自证：脚本在 skill 仓**真位置**原地运行（SKILL 锚自 `__file__` 向上找
SKILL.md 解析），工作区锚由 CWD 哨兵搜索提供——旧「把脚本链路拷进假仓再跑」
的镜像法在新 paths.py 下会在导入期就大声退出（tmp 里没有 SKILL.md），拷不动
恰是双锚点架构的行为签名。多系列语义（2026-08 起 series.json 顶层为
seriesList[]）也在此固定：规则 1 跨系列全局，规则 2/3/4 按系列内判定。

PROJECT 锚（工作区所在 git 仓库根）的两种形态各有专门用例：tmp 树无 .git 时
回退工作区自身；宿主层 .git 为**文件**（git worktree 指针，内容 `gitdir: …`）
时锚到宿主层——FAIL 消息里的 `relative_to(PROJECT)` 路径形态即锚点的可观测
证据。工程级受检面（project_globs）、规则 7/8 的系列 id 集与规则 7 的署源
豁免位（source_credit，I-080）都住工作区 vibe-video.toml（内容策略随内容走），
空默认的「不激活」态同样被钉住。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from helpers import vibe_video_stripped_env

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
SCRIPT = SCRIPTS_DIR / "check_series.py"

EP1 = {
    "episode": 1,
    "slug": "ep-a",
    "path": "episodes/ep-a",
    "title": "甲集标题",
    "accents": ["#F5C542"],
    "paper": {},
}
EP2 = {
    "episode": 2,
    "slug": "ep-b",
    "path": "episodes/ep-b",
    "title": "乙集标题",
    "accents": ["#4A9EFF"],
    "paper": {},
}
#: 另一个系列的第 1 集——用于验证「各系列各自都有第 1 集」不误报
OTHER1 = {
    "episode": 1,
    "slug": "ep-x",
    "path": "episodes/ep-x",
    "title": "丙集标题",
    "accents": ["#D97757"],
    "paper": {},
}


def S(sid: str, *eps: dict) -> dict:
    return {"id": sid, "title": sid, "rule": "", "episodes": list(eps)}


def ep_root(ws: Path, ep: dict) -> Path:
    """分集工程根。ep["path"] 是**工作区根相对**（与真 series.json 同义）。"""
    return ws / ep["path"]


def main_tsx(*scenes: str) -> str:
    """按真 Main.tsx（regioned 档）的两处可变区域生成镜像。

    形状锚定真实的 `Record<string, React.FC<{scene: SceneRange}>>` 注解——
    泛型注解自带花括号，是规则 6 注册表解析的已知锚点坑（见其
    SCENE_REGISTRY_BODY_RE 注释），此处必须如实复刻，否则测不到那条路径。
    """
    imports = "\n".join(f"import {{{s}}} from './scenes/{s}';" for s in scenes)
    entries = "\n".join(f"  P{i}: {s}," for i, s in enumerate(scenes))
    return (
        f"{imports}\n"
        "const SCENE_COMPONENTS: Record<string, React.FC<{scene: SceneRange}>> = {\n"
        f"{entries}\n"
        "};\n"
    )


def scene_file(name: str) -> str:
    """最小场景组件——规则 6 只看存在性与注册对齐，不读内容。"""
    return f"export const {name} = () => null;\n"


#: 规则 7「去站点化」的课程型系列 id 集（「站点」一词只对课程系执法）。
#: 内容策略随工作区 vibe-video.toml 走，skill 不携带具体系列身份。
COURSE_TOML = '[check_series]\ncourse_series_ids = ["claude-code-explained"]\n'
#: 规则 8「下期卡同步」的系列 id 集（配了统一收尾装置的系列才进门）。
NEXT_CARD_TOML = '[check_series]\nnext_card_series_ids = ["claude-code-explained"]\n'


def build_workspace(
    tmp_path: Path,
    series_list: list[dict],
    files: dict[str, str],
    scene_names: dict[str, tuple[str, ...]] | None = None,
    *,
    sentinel: str = ".vibe-video-root",
    git_host: bool = False,
    toml: str | None = None,
) -> Path:
    """搭建平铺假工作区 → 返回工作区根。

    - sentinel：`.vibe-video-root`。
    - git_host：True 时把工作区嵌进一个上层放 **.git 文件**（git worktree 指针
      形态，内容 `gitdir: …`）的宿主目录——PROJECT 锚到宿主层（negentropy 式
      嵌套工作区同款）；False 时 tmp 树内无任何 .git，PROJECT 回退工作区自身。
      两种都是 project_root 文档化的真实路径，须各自走到。
    - files：键为**工作区相对**。宿主仓库层文件（project_globs 受检面）由调用方
      自行落到 `ws.parent`——那层在工作区之外，正是工程级受检面存在的意义。
    - toml：工作区 vibe-video.toml 内容；None = 不落盘 = 全空默认（新独立工作区
      的初始态，规则 7/8 与工程级受检面均不激活）。

    scene_names：slug → 场景组件名元组；值 `None` 表示该集**完全无场景层**
    （连 storyboard 也不落——脚手架期形态），`()` 表示落 storyboard 但场景为空。
    缺省对每集落 P0Hook/P1Ending 并配齐 storyboard / Main.tsx / scenes/——
    与真树的「已上线集」同构，规则 6 静默。负例用例覆盖个别 slug 构造违规形态。
    """
    if git_host:
        host = tmp_path / "host"
        host.mkdir()
        # git worktree 指针：.git 是文件不是目录，project_root 对二者皆认
        # （内容无须指向真实仓库——锚点判据只看存在性）
        (host / ".git").write_text(
            "gitdir: /nonexistent/worktree.git\n", encoding="utf-8"
        )
        ws = host / "ws"
    else:
        ws = tmp_path / "ws"
    (ws / "episodes").mkdir(parents=True)
    (ws / sentinel).write_text("# 假工作区哨兵\n", encoding="utf-8")
    for series in series_list:
        for ep in series["episodes"]:
            # path 是工作区根相对（与真 series.json 同义）
            root = ws / ep["path"]
            # exist_ok：重复 slug/path 的负例用例会两次落到同一目录
            (root / "script").mkdir(parents=True, exist_ok=True)
            (root / "script" / "narration.md").write_text(
                "## P0\n\n- [p0-01] 独立成片。\n", encoding="utf-8"
            )
            (root / "README.md").write_text(f"# {ep['title']}\n", encoding="utf-8")
            theme = root / "video/src/design/theme.ts"
            theme.parent.mkdir(parents=True, exist_ok=True)
            # 只落第一个 accent：让「清单多出的色」可被规则 4 抓到
            theme.write_text(
                f"export const theme = {{\n  x0: '{ep['accents'][0]}',\n}} as const;\n",
                encoding="utf-8",
            )
            scenes = (scene_names or {}).get(ep["slug"], ("P0Hook", "P1Ending"))
            if scenes is not None:
                # storyboard + Main.tsx + scenes/ 三件齐 = 规则 6 的执法前提
                (root / "script" / "storyboard.md").write_text(
                    "## P0\n\n- 开场\n", encoding="utf-8"
                )
                src = root / "video/src"
                (src / "scenes").mkdir(parents=True, exist_ok=True)
                (src / "Main.tsx").write_text(main_tsx(*scenes), encoding="utf-8")
                for s in scenes:
                    (src / "scenes" / f"{s}.tsx").write_text(
                        scene_file(s), encoding="utf-8"
                    )
    (ws / "series.json").write_text(
        json.dumps({"seriesList": series_list}, ensure_ascii=False),
        encoding="utf-8",
    )
    if toml is not None:
        (ws / "vibe-video.toml").write_text(toml, encoding="utf-8")
    for rel, content in files.items():
        dest = ws / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
    return ws


def run_series_check(ws: Path, *args: str) -> tuple[int, str]:
    """真脚本原地运行：SKILL 锚自脚本真实位置解析，CWD 落工作区内 → 哨兵搜索锚定。

    env 刻意剥掉 VIBE_VIDEO_*：workspace_root 的 env 优先级高于 CWD 搜索，外部
    环境残留（如集成模式的 VIBE_VIDEO_WORKSPACE）会让所有用例静默锚去别处。
    """
    env = vibe_video_stripped_env()
    r = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=ws,
        env=env,
    )
    return r.returncode, r.stdout + r.stderr


@pytest.mark.parametrize("sentinel", [".vibe-video-root"])
def test_clean_repo_passes(tmp_path, sentinel):
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {"docs/other.md": "无关内容\n"},
        sentinel=sentinel,
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_spoken_other_title_fails(tmp_path):
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    (ep_root(ws, EP1) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 上期我们讲过《乙集标题》。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "乙集标题" in out


def test_spoken_own_title_passes(tmp_path):
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    (ep_root(ws, EP1) / "script/narration.md").write_text(
        f"## P0\n\n- [p0-02] 欢迎来到《{EP1['title']}》。\n- [p0-03] 我们下期再见。\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out  # 自身标题 + 「下期」白名单


def test_title_order_inverted_fails(tmp_path):
    # 中性位置（非本集工程内）出现 ≥2 集标题时按首现位置判序——knowledge-map/CHANGELOG 场景
    files = {"notes.md": "先提《乙集标题》再提《甲集标题》，顺序倒置。\n"}
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则2" in out


def test_ordinal_binding_fails(tmp_path):
    files = {"notes.md": "第一集是《乙集标题》。\n"}
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则3" in out


def test_dead_link_fails(tmp_path):
    files = {
        "episodes/ep-a/README.md": "# 甲集标题\n[已删除](../../video-package/README.md)\n"
    }
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则5" in out and "video-package" in out


# ------------------------------------------------- 规则 5 判据两盲区（I-089）


def test_bare_relative_dead_link_fails(tmp_path):
    """盲区①：裸相对链接（无 ./ 前缀）此前整体漏检——287 条漏网形态的钉子。

    裸链按链接所在文件的深度解析：`series.json` 从嵌套 README 出发指向不
    存在的 episodes/ep-a/series.json，同为死链（作者「以为在根」正是漏网
    语境），一并钉住。"""
    files = {
        "episodes/ep-a/README.md": (
            "# 甲集标题\n[裸死链](docs/missing.md)、[根误链](series.json)\n"
        )
    }
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则5" in out and "docs/missing.md" in out
    assert "series.json" in out


def test_bare_link_external_forms_and_existing_target_not_flagged(tmp_path):
    """裸匹配辖域钉子：scheme/锚点/站绝对不做磁盘判定；按深度解析存在的裸链静默。"""
    files = {
        "episodes/ep-a/README.md": (
            "# 甲集标题\n[外链](https://example.com/x)、[锚](#sec)、"
            "[站绝对](/ThreeFish-AI/vibe-video)、[现存](script/narration.md)\n"
        )
    }
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_md_code_span_and_fence_links_not_flagged(tmp_path):
    """示例链接不是真链接：code span 与围栏块内的 `](./x)` 剥除后不执法。"""
    files = {
        "episodes/ep-a/README.md": (
            "# 甲集标题\n`[示例](./missing.md)` 与围栏：\n\n"
            "```\n[围栏示例](./gone.md)\n```\n"
        )
    }
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_cross_paragraph_stray_backticks_keep_links_scanned(tmp_path):
    """I-089 评审订正：跨段落的孤立反引号不构成 code span——其间真实渲染的
    链接不得被剥出扫描面（修前 `+[^`]*`+ 跨行吞链：前缀形态相对 main 属
    执法面回归——base 原文直扫能抓、修前分支漏；裸形态随 BARE_LINK_RE 新增）。"""
    files = {
        "episodes/ep-a/README.md": (
            "# 甲集标题\n\n段一有孤立反引号 `\n\n"
            "[前缀死链](./missing.md) 与 [裸死链](docs/gone.md)\n\n"
            "段二再一个孤立反引号 `\n"
        )
    }
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则5" in out, out
    assert "./missing.md" in out and "docs/gone.md" in out


def test_ts_call_shape_not_flagged_as_bare_link(tmp_path):
    """.ts/.tsx 刻意不放宽裸匹配：`cells[i](row)` 调用形状与裸链接同形。"""
    files = {
        "episodes/ep-a/video/src/rows.ts": (
            "export const pick = (cells: unknown[], i: number, row: unknown) =>\n"
            "  (cells[i] as (r: unknown) => unknown)(row);\n"
        )
    }
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], files)
    rc, out = run_series_check(ws)
    assert rc == 0, out


def _init_git_repo(root: Path) -> None:
    """fixture 内真 git 仓：init + 全量首提交。身份内联给，全局与系统配置整个隔离
    （同 test_init_workspace）：本机开了提交签名、全局 hook 也不受影响。"""
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_SYSTEM": os.devnull,
    }
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t"]
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "fixture baseline"]):
        subprocess.run([*git, *args], env=env, check=True)


def test_git_fixture_ignores_the_machine_config(tmp_path, monkeypatch):
    """维护者的机器开了提交签名，fixture 里的首提交照样过。"""
    cfg = tmp_path / "gitconfig"
    cfg.write_text(
        "[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = /usr/bin/false\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(cfg))
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.md").write_text("a\n", encoding="utf-8")
    _init_git_repo(repo)


def test_untracked_target_warns_in_git_workspace(tmp_path):
    """盲区②：目标留盘但未跟踪 → WARN（作者本地全绿、净 clone 即死链的假绿）；
    已跟踪目标静默。WARN 不改退出码（稳定后转 FAIL 的过渡语义）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {"draft.md": "素材\n"})
    _init_git_repo(tmp_path)
    (ws / "notes.md").write_text("个人草稿\n", encoding="utf-8")  # commit 后落盘=未跟踪
    (ep_root(ws, EP1) / "README.md").write_text(
        "# 甲集标题\n[未跟踪](../../notes.md)、[已跟踪](../../draft.md)\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out
    assert out.count("目标未入库") == 1 and "notes.md" in out


def test_ignored_target_warns_in_git_workspace(tmp_path):
    """盲区②同族：.gitignore 挡住的目标留盘假绿 → WARN。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    (tmp_path / ".gitignore").write_text("ws/local-cache.log\n", encoding="utf-8")
    (ws / "local-cache.log").write_text("cache\n", encoding="utf-8")
    _init_git_repo(tmp_path)  # add -A 遵循 .gitignore：log 不入库
    (ep_root(ws, EP1) / "README.md").write_text(
        "# 甲集标题\n[忽略文件](../../local-cache.log)\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out
    assert "目标未入库" in out and "local-cache.log" in out


@pytest.mark.parametrize("slash", ["", "/"], ids=["不带斜杠", "带斜杠"])
def test_link_to_a_directory_with_tracked_files_is_quiet(tmp_path, slash):
    """I-162：git 只跟踪文件、不记目录，拿目录去跟踪清单里找必然找不到，指向目录的
    链接曾条条误报未入库。目录里有入库文件就算入库；仓库根也是目录；子模块目录在清单里
    自己就占一条。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {"docs/a/b.md": "素材\n"})
    _init_git_repo(ws)
    (ws / "vendor").mkdir()
    gitlink = ("update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},vendor")
    subprocess.run(["git", *gitlink], cwd=ws, check=True)
    (ep_root(ws, EP1) / "README.md").write_text(
        f"# 甲集标题\n[场景](./video/src/scenes{slash})、[资料](../../docs{slash})、"
        f"[仓库根](../..{slash})、[子模块](../../vendor{slash})\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0 and "目标未入库" not in out, out


def test_link_to_a_directory_without_tracked_files_still_warns(tmp_path):
    """I-162 的另一半：空目录、只装着未入库文件的目录、名字只是前缀相同的目录，净 clone
    下来都没有，照样要报。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {"docs-old/a.md": "素材\n"})
    _init_git_repo(ws)
    (ws / "empty").mkdir()
    (ws / "docs").mkdir()  # 与入库的 docs-old/ 只是前缀相同
    (ws / "docs/draft.md").write_text("个人草稿\n", encoding="utf-8")
    (ep_root(ws, EP1) / "README.md").write_text(
        "# 甲集标题\n[空目录](../../empty/)、[没入库](../../docs/)\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0 and out.count("目标未入库") == 2, out


@pytest.mark.parametrize("engine", ["remotion", "hyperframes"])
def test_new_episode_has_no_dead_links_in_either_layout(tmp_path, engine):
    """脚手架刚建的集、挪进一级系列子文件夹以后的集，规则 5 都不报（I-155）：README 指工作区根
    series.json 的那处写成行内代码，用相对链接的话挪一层就是死链。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {})
    subprocess.run(
        [
            *(sys.executable, str(SCRIPTS_DIR / "scaffold.py"), "fresh"),
            *("--title", "新的一集", "--engine", engine),
        ],
        cwd=ws,
        env=vibe_video_stripped_env(),
        capture_output=True,
        check=True,
    )
    for path in ("episodes/fresh", "episodes/demo/fresh"):
        if not (ws / path).exists():
            (ws / path).parent.mkdir()
            (ws / "episodes/fresh").rename(ws / path)
        fresh = {**EP2, "slug": "fresh", "path": path}
        (ws / "series.json").write_text(
            json.dumps({"seriesList": [S("t", EP1, fresh)]}), encoding="utf-8"
        )
        _rc, out = run_series_check(ws)
        assert not [ln for ln in out.splitlines() if "规则5" in ln], (path, out)


def test_no_untracked_warn_without_git_repo(tmp_path):
    """非 git 环境（独立工作区）：无跟踪态可判，只做磁盘存在性判定。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {"notes.md": "n\n"})
    (ep_root(ws, EP1) / "README.md").write_text(
        "# 甲集标题\n[本地](../../notes.md)\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0 and "目标未入库" not in out


def test_accent_not_in_theme_fails(tmp_path):
    bad = {**EP1, "accents": ["#F5C542", "#123456"]}
    ws = build_workspace(tmp_path, [S("t", bad, EP2)], {})
    rc, out = run_series_check(ws)
    assert rc == 1 and "#123456" in out


@pytest.mark.parametrize(
    "toml, reason",
    [
        ("[narration]\nx = 1\n[narration]\ny = 2\n", "TOML 解析失败"),
        ('[render]\nengine = "lottie"\n', "'lottie'"),
        # 非 UTF-8（第四轮评审 M1）：原先只有 codec 报错、不带文件路径
        ('[render]\nengine = "remotion"\n'.encode("utf-16"), "ep-a/pipeline.toml"),
    ],
    ids=["toml-syntax", "engine-out-of-domain", "not-utf8"],
)
def test_unreadable_engine_fails_that_episode_and_keeps_checking(
    tmp_path, toml, reason
):
    """某集读不出渲染引擎（pipeline.toml 语法错、非 UTF-8、引擎名不在取值域内）：点名该集记 FAIL，
    其余集照常检查、汇总行照常输出，不整体退出（第三轮评审 N1）。"""
    other = {**EP2, "accents": ["#4A9EFF", "#123456"]}
    rel = "episodes/ep-a/pipeline.toml"
    text = isinstance(toml, str)
    ws = build_workspace(tmp_path, [S("t", EP1, other)], {rel: toml} if text else {})
    if not text:  # build_workspace 只写 UTF-8 文本
        (ws / rel).write_bytes(toml)
    rc, out = run_series_check(ws)
    assert rc == 1
    hit = [line for line in out.splitlines() if "ep-a" in line and reason in line]
    assert len(hit) == 1 and hit[0].lstrip().startswith("FAIL"), out
    assert "#123456" in out, out  # ep-b 的 accents 漏项照常被规则 4 抓到
    assert ">> 系列一致性" in out, out


# ---------------------------------------------------------------- 多系列语义


def test_two_series_each_numbered_from_one_passes(tmp_path):
    """规则 4 的 1..N 连续性按系列内判定——两个系列各自都有第 1 集是合法的。"""
    ws = build_workspace(tmp_path, [S("alpha", EP1, EP2), S("beta", OTHER1)], {})
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_cross_series_title_order_not_compared(tmp_path):
    """规则 2 只在系列内比顺序：先提 beta 首集再提 alpha 首集不构成倒置。"""
    files = {"notes.md": "先提《丙集标题》，再提《甲集标题》。\n"}
    ws = build_workspace(tmp_path, [S("alpha", EP1, EP2), S("beta", OTHER1)], files)
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_cross_series_spoken_title_fails(tmp_path):
    """规则 1 跨系列全局：beta 的口播提到 alpha 的片名仍然 FAIL。"""
    ws = build_workspace(tmp_path, [S("alpha", EP1, EP2), S("beta", OTHER1)], {})
    (ep_root(ws, OTHER1) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 这和《甲集标题》讲的是一回事。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "甲集标题" in out


def test_ordinal_binding_matches_own_series_episode(tmp_path):
    """规则 3 判据是「标题 → 它自己的序号」：beta 首集旁写第一集合法。"""
    files = {"notes.md": "第一集是《丙集标题》。\n"}
    ws = build_workspace(tmp_path, [S("alpha", EP1, EP2), S("beta", OTHER1)], files)
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_duplicate_slug_across_series_fails(tmp_path):
    """slug 是工程目录名，跨系列也必须唯一（否则两系列指向同一工程）。"""
    dup = {**OTHER1, "slug": EP1["slug"], "path": EP1["path"], "title": "丁集标题"}
    ws = build_workspace(tmp_path, [S("alpha", EP1), S("beta", dup)], {})
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则4" in out and "重复" in out


def test_series_without_episodes_exits(tmp_path):
    ws = build_workspace(tmp_path, [S("alpha", EP1)], {})
    (ws / "series.json").write_text(
        json.dumps({"seriesList": [{"id": "empty", "episodes": []}]}),
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc != 0 and "无 episodes" in out


# ---------------------------------------------------------------- 反向登记（规则 4 反向）
#
# scaffold 刻意不写 series.json（登记是内容决策），漏登因此是高概率人祸——
# 旧门只遍历 series.json 对孤儿目录**结构性失明**。判据按 narration.md 是否
# 落盘分级（死锁分析见 check_series.rule_manifest_integrity）。


def test_orphan_with_narration_fails(tmp_path):
    """narration.md 已落盘的未登记目录必须 FAIL：规则 1 的反串线扫描看不见它。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {})
    orphan = ws / "episodes" / "orphan-video"
    (orphan / "script").mkdir(parents=True)
    (orphan / "script" / "narration.md").write_text(
        "## P0\n\n- [p0-01] 独立成片。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则4" in out and "orphan-video" in out
    assert "已有 narration.md" in out


def test_orphan_scaffold_warns_not_fails(tmp_path):
    """脚手架期（无 narration.md）只 WARN：一概 FAIL 会与规则 4 的 accents
    校验前后夹死 scaffold→登记窗口（死锁注释的机器化复述）。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {})
    orphan = ws / "episodes" / "orphan-video"
    (orphan / "script").mkdir(parents=True)  # 只有空 script/，narration 未落盘
    rc, out = run_series_check(ws)
    assert rc == 0 and "WARN 规则4" in out and "orphan-video" in out
    assert "转 FAIL" in out


def test_registered_episode_no_orphan_message(tmp_path):
    """已登记集不触发反向登记消息（默认 fixture 即此形态，显式锁死）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    rc, out = run_series_check(ws)
    assert rc == 0 and "未登记到 series.json" not in out


def test_orphan_under_group_named_like_registered_slug(tmp_path):
    """同名组目录不豁免下钻（I-090）：组 ctx 与已登记 slug ctx 撞名时，
    判型（组目录无 script/ 直接子目录）先于名字判重——组下未登记新集照常
    FAIL，同名已登记集自身不误报。"""
    nested = {**EP1, "slug": "ctx", "path": "episodes/ctx/ctx"}
    ws = build_workspace(tmp_path, [S("t", nested)], {})
    orphan = ws / "episodes" / "ctx" / "new-unreg"
    (orphan / "script").mkdir(parents=True)
    (orphan / "script" / "narration.md").write_text(
        "## P0\n\n- [p0-01] 独立成片。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则4" in out and "new-unreg" in out
    assert "已有 narration.md" in out
    assert "ctx 未登记到 series.json" not in out


# ---------------------------------------------------------------- 撞色（规则 4 系列内）


def test_same_hex_within_series_fails(tmp_path):
    """系列内两集共用同一 accent 是视觉契约违规（references/08「已用色错开」）。"""
    clash = {**EP2, "accents": [EP1["accents"][0]]}
    ws = build_workspace(tmp_path, [S("t", EP1, clash)], {})
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则4" in out and "撞色" in out and EP1["accents"][0] in out
    assert "ep-a" in out and "ep-b" in out


def test_same_hex_across_series_passes(tmp_path):
    """跨系列撞色是接受态：两系列发布顺序与视觉契约各自独立（docstring 已固定）。"""
    clash = {**OTHER1, "accents": [EP1["accents"][0]]}
    ws = build_workspace(tmp_path, [S("alpha", EP1), S("beta", clash)], {})
    rc, out = run_series_check(ws)
    assert rc == 0 and "撞色" not in out


def test_occupied_hex_info_line_present(tmp_path):
    """每系列刷一行已用色登记（references/08 登记表的机器化输出）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    rc, out = run_series_check(ws)
    assert rc == 0 and "INFO 规则4：t 已用色" in out
    assert EP1["accents"][0] in out and EP2["accents"][0] in out


# ---------------------------------------------------------------- 概念色对比度预检（规则 4，I-086）

#: 带 bg 底座的 theme 模板——真树底座恒定 #0E1116（references/08 契约 1，
#: 冻结模板复制而来必含 bg）；默认 build_workspace 模板无 bg，恰覆盖
#: 「theme.ts 在但缺 bg 令牌」的中间态降级路径。
THEME_BG = """export const theme = {{
  bg: '#0E1116',
  v1: '{accent}',
}} as const;
"""


def test_accent_contrast_below_threshold_fails(tmp_path):
    """accents 概念色对 theme bg <4.5:1 登记即拦（I-086）——不等 QA 末端。

    #8260E8 对 #0E1116 = 4.31:1 是触发本规则的实案色值；错误信息须给全
    现值 / 比值 / 阈值 / 建议方向（提亮该色或换系列空槽）。"""
    bad = {**EP1, "accents": ["#8260E8"]}
    ws = build_workspace(
        tmp_path,
        [S("t", bad)],
        {
            f"episodes/{EP1['slug']}/video/src/design/theme.ts": THEME_BG.format(
                accent="#8260E8"
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则4" in out and "#8260E8" in out
    assert "4.31" in out and "4.5" in out and "≥4.5:1" in out


def test_accent_contrast_ok_passes(tmp_path):
    """达标概念色零噪音：金色 #F5C542 对 #0E1116 ≈11.6:1，不刷对比度行。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1)],
        {
            f"episodes/{EP1['slug']}/video/src/design/theme.ts": THEME_BG.format(
                accent=EP1["accents"][0]
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out
    assert "对比度" not in out


def test_theme_without_bg_token_warns_and_skips(tmp_path):
    """theme.ts 在但未解析出 bg 令牌（默认 fixture 模板即此形态）：WARN 跳过
    预检、不 FAIL——与「缺 theme.ts」同档分级执法，硬拦会重造登记期死锁
    （真树冻结模板必含 bg；qa_frames --check-theme 末端仍执法兜底）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    rc, out = run_series_check(ws)
    assert rc == 0 and "WARN 规则4" in out and "未解析出 bg" in out
    assert "跳过 accents 对比度预检" in out


# ---------------------------------------------------------------- 可渲染性（规则 6）


def test_storyboard_with_empty_scenes_fails(tmp_path):
    """storyboard 定稿后 scenes/ 仍空：口播已定、画面未写，规则 6 第一判据。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {}, scene_names={EP1["slug"]: ()})
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则6" in out and EP1["slug"] in out and "为空" in out


def test_registry_entry_without_scene_file_fails(tmp_path):
    """注册表条目指向不存在的场景文件——tsc/build 必炸的形态。

    必须保留一个在档场景文件（P1Ending）使「scenes/ 为空」判据先行放行，
    才能测到「注册 → import → 文件」这条链路本身。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {})
    # 删掉注册表里的 P0Hook 的实体文件：注册与 import 都在，文件没了
    (ep_root(ws, EP1) / "video/src/scenes/P0Hook.tsx").unlink()
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则6" in out and "P0Hook" in out


def test_registry_entry_without_import_fails(tmp_path):
    """注册表值无对应 import（标识符未定义）——与文件缺失同为渲染必炸形态。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {})
    src = ep_root(ws, EP1) / "video/src"
    # 注册表保留 P0: P0Hook，但抹掉它的 import 行
    main = (src / "Main.tsx").read_text(encoding="utf-8")
    (src / "Main.tsx").write_text(
        main.replace("import {P0Hook} from './scenes/P0Hook';\n", ""),
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则6" in out and "P0Hook" in out and "import" in out


def test_scene_file_not_registered_warns(tmp_path):
    """场景文件未进注册表只 WARN：可能是被其他场景 import 的合法辅助组件。"""
    ws = build_workspace(
        tmp_path, [S("t", EP1)], {}, scene_names={EP1["slug"]: ("P0Hook",)}
    )
    (ep_root(ws, EP1) / "video/src/scenes/HelperCard.tsx").write_text(
        scene_file("HelperCard"), encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0 and "WARN 规则6" in out and "HelperCard" in out


def test_no_storyboard_rule6_silent(tmp_path):
    """storyboard 未落盘（阶段②完成前）是合法脚手架期，规则 6 整体不执法。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {}, scene_names={EP1["slug"]: None})
    rc, out = run_series_check(ws)
    assert rc == 0 and "规则6" not in out


# ---------------------------------------------------------------- PROJECT 锚（双锚点）


def test_project_falls_back_to_workspace_without_git(tmp_path):
    """tmp 树内无任何 .git：PROJECT 回退**工作区自身**——此路径必须真实走到。

    证据是 FAIL 消息的 `relative_to(PROJECT)` 形态：锚在工作区 ⇒ 路径无
    「ws/」前缀（若误锚到 tmp_path 层则会带前缀）。"""
    ws = build_workspace(tmp_path, [S("t", EP1)], {})
    (ep_root(ws, EP1) / "README.md").write_text(
        "# 甲集标题\n[死链](../../video-package/README.md)\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "FAIL 规则5：episodes/ep-a/README.md 死链" in out


def test_project_anchors_to_git_file_pointer_above_workspace(tmp_path):
    """宿主层 .git 是**文件**（git worktree 指针，内容 `gitdir: …`）：PROJECT
    锚到宿主层——`(p/".git").is_dir()` 式判据会在此形态失效，文件/目录皆认
    是 paths.project_root 的承重契约（negentropy 式嵌套工作区即此形态）。"""
    ws = build_workspace(
        tmp_path, [S("t", EP1)], {}, sentinel=".vibe-video-root", git_host=True
    )
    (ep_root(ws, EP1) / "README.md").write_text(
        "# 甲集标题\n[死链](../../video-package/README.md)\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    # 「ws/」前缀 = PROJECT 锚在宿主层（工作区相对路径拼上了工作区目录名）
    assert rc == 1 and "FAIL 规则5：ws/episodes/ep-a/README.md 死链" in out


def test_project_globs_cover_host_repo_files(tmp_path):
    """工程级受检面：vibe-video.toml 声明 project_globs 后，**宿主仓库层**文件
    （工作区之外）进门受检——knowledge-map/CHANGELOG 整目录迁移断链的执法点。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {},
        git_host=True,
        toml='[check_series]\nproject_globs = ["docs/knowledge-map.md"]\n',
    )
    host = ws.parent
    (host / "docs").mkdir()
    (host / "docs" / "knowledge-map.md").write_text(
        "第一集是《乙集标题》。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    # 消息路径相对 PROJECT（宿主层）：无「ws/」前缀
    assert rc == 1 and "规则3" in out and "docs/knowledge-map.md" in out


def test_project_globs_default_empty_host_files_uncovered(tmp_path):
    """空默认（vibe-video.toml 缺席）：宿主层文件不进门——独立工作区没有宿主
    文档层，刻意的空默认而非全收（连带执法宿主既存债只会促使有人删配置）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {}, git_host=True)
    host = ws.parent
    (host / "docs").mkdir()
    (host / "docs" / "knowledge-map.md").write_text(
        "第一集是《乙集标题》。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0 and "规则3" not in out


# ── 规则 7 · 去站点化（2026-08-23 系列改造引入）──────────────────────────────
#: 强标识（learn.shareai / Learn Claude Code / shareAI / 课程 / 章号 s01–s20）
#: 全系列执法（**不随配置**）；「站点」一词只对 course_series_ids 中的课程系
#: 执法（论文系用它指论文配套网站）。COURSE_S 走 COURSE_TOML 配置后的形态，
#: 「不配置不执法」的空默认负测见 test_rules_7_8_inactive_without_workspace_config。
COURSE_S = {
    "episode": 1,
    "slug": "ep-course",
    "path": "episodes/ep-course",
    "title": "课程系首集",
    "accents": ["#F5C542"],
    "paper": {},
}


def test_rule7_course_word_in_narration_fails(tmp_path):
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 课程作者拆解过源码，他说……\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "课程" in out


def test_rule7_chapter_id_in_storyboard_fails(tmp_path):
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/storyboard.md").write_text(
        "## P0\n\n- 0-A 开场（对应 s01）\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "s01" in out


def test_rule7_site_url_in_scene_fails(tmp_path):
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    scene = ep_root(ws, COURSE_S) / "video/src/scenes/P0Hook.tsx"
    scene.write_text(
        "export const P0Hook = () => null;\n// 信源：learn.shareai.run/zh/s01/\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "learn.shareai" in out


def test_rule7_anonymized_attribution_passes(tmp_path):
    """三级证据归属匿名化后的合法形态：有人拆解过它的源码。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 有人拆解过它的源码，他说……\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_research_layer_not_policed(tmp_path):
    """内部取证层保留具名归属（research/ 不进门）——两层口径的执法边界。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "research").mkdir(parents=True)
    (ep_root(ws, COURSE_S) / "research/source-notes.md").write_text(
        "课程作者拆解过源码（具名归属，仓内义务）。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_zhandian_word_course_series_fails(tmp_path):
    """「站点」在课程系（course_series_ids 已配置）是站点指称——FAIL。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 配套站点上还有一张图。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "站点" in out


def test_rule7_zhandian_word_paper_series_passes(tmp_path):
    """「站点」在论文系指论文配套网站——正常用法，静默（课程 id 集不含它）。"""
    ws = build_workspace(tmp_path, [S("self-evolution", EP1)], {}, toml=COURSE_TOML)
    (ep_root(ws, EP1) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 官方工程站点统计出的三张活地图。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_strong_marker_in_paper_series_fails(tmp_path):
    """强标识全系列执法（**不随 vibe-video.toml 配置**）：论文系出现课程章号
    同样异常——不落 toml 即钉住「无配置也执法」的强标识口径。"""
    ws = build_workspace(tmp_path, [S("self-evolution", EP1)], {})
    (ep_root(ws, EP1) / "script/storyboard.md").write_text(
        "## P0\n\n- 0-A 开场（对应 s13 后台任务）\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "s13" in out


def test_rule7_chapter_id_cjk_adjacent_fails(tmp_path):
    """章号贴邻汉字（无空格）同样命中——`\b` 在 CJK 邻接下不成立（评审修复），
    改用 ASCII 侧环视后「对应s01」这类中文最自然的笔误形态不再逃过执法。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/storyboard.md").write_text(
        "## P0\n\n- 0-A 开场（对应s01的循环）\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "s01" in out


def test_rule7_chapter_id_cjk_adjacent_trailing_fails(tmp_path):
    """章号后紧跟汉字（「看s13的后台」）同样命中。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 看s13的后台任务。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "s13" in out


def test_rule7_chapter_id_prefix_suffix_ascii_still_exempt(tmp_path):
    """ASCII 词符贴邻（`s01e02` / `as01` / `s01_agent_loop` 目录名）仍豁免——
    环视排除集与原 `\b` 行为对齐，仅补上 CJK 贴邻盲区。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/storyboard.md").write_text(
        "## P0\n\n- 0-A 开场（对比 as01 / s01e02 / s01_agent_loop 三种写法）\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


# ── 规则 7 · 署源豁免（I-080，2026-10-29「首尾署源」审批）─────────────────────
#: 用户审批政策：视频首尾部各设一个既定署源位（片头署源角标 + 片尾署源句，
#: 说明源信息来自 Learn Claude Code），其余观众层保持零信源痕迹。豁免是白名单
#: 双键（narration_ids 句 id + scene_stems 场景 stem），住工作区
#: vibe-video.toml——与 course_series_ids 同构的内容策略分置。「无配置 =
#: 现状」由本文件既有规则 7 用例（全部不带 source_credit）整体回归钉住。


def credit_toml(
    ids: str = 'narration_ids = ["p0-02"]',
    stems: str = 'scene_stems = ["P0Hook"]',
    slug: str = "ep-course",
) -> str:
    """署源豁免 toml 生成器——键形态对齐真配置面（嵌套表带引号 slug 键）。"""
    return (
        "[check_series]\n"
        'course_series_ids = ["claude-code-explained"]\n'
        "\n"
        f'[check_series.source_credit."{slug}"]\n'
        f"{ids}\n"
        f"{stems}\n"
    )


#: 署源用例的基准 narration：p0-02 是登记句，其 beat 备注块随之豁免——
#: note 内容保持干净（「豁免面吃掉禁词」的判定走各用例自己的注入）。
CREDIT_NARRATION = (
    "## P0 冷开场\n"
    "\n"
    "> 画面：干净 beat 备注\n"
    "\n"
    "- [p0-01] 普通句。\n"
    "- [p0-02] 既定署源位句。\n"
    "- [p0-03] 普通句。\n"
)


def test_rule7_credit_line_and_beat_note_pass(tmp_path):
    """豁免句口播行 + 其 beat 画面备注块同随豁免——署源角标与署源句的合法形态。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0 冷开场\n"
        "\n"
        "> 画面：片头署源角标——learn.shareai 出处在既定位展示\n"
        "\n"
        "- [p0-01] 普通句。\n"
        "- [p0-02] 本片改编自开源课程 Learn Claude Code。\n"
        "- [p0-03] 普通句。\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_credit_same_beat_other_line_fails(tmp_path):
    """同一 beat 内未登记句照常执法——豁免是句 id 白名单，不是 beat 全免。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION.replace("- [p0-03] 普通句。\n", "- [p0-03] 课程作者说……\n"),
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "课程" in out


def test_rule7_credit_header_note_still_policed(tmp_path):
    """文件头部格式约定 note 不属于任何 beat——不因首句豁免被连带（边界钉死）。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "# 逐字稿\n\n> **格式约定**：参照课程站点规范。\n\n" + CREDIT_NARRATION,
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "课程" in out


def test_rule7_credit_zhandian_word_also_exempt(tmp_path):
    """「站点」词（课程系执法）与强标识共用同一豁免滤网——登记句内允许站点指称。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION.replace(
            "- [p0-02] 既定署源位句。\n", "- [p0-02] 课程站点上还有一张图。\n"
        ),
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_credit_en_narration_same_ids_pass(tmp_path):
    """en 译稿按同一句 id 豁免（zh/en 同 id 契约）；未登记句在 en 仍执法。
    zh 主稿须同步落 p0-02——句 id 存在性校验以 zh 主稿为准（规格：防 typo）。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    (ep_root(ws, COURSE_S) / "script/narration.en.md").write_text(
        "## P0\n\n- [p0-02] Adapted from Learn Claude Code.\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out
    (ep_root(ws, COURSE_S) / "script/narration.en.md").write_text(
        "## P0\n\n- [p0-02] Adapted from Learn Claude Code.\n"
        "- [p0-03] See learn.shareai for more.\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "learn.shareai" in out


def test_rule7_credit_storyboard_row_passes(tmp_path):
    """storyboard 行内句 id token 与白名单有交集即整行豁免（句的派生面跟随）。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    (ep_root(ws, COURSE_S) / "script/storyboard.md").write_text(
        "## P0\n"
        "\n"
        "| 镜 | 句区间 | 画面 |\n"
        "|---|---|---|\n"
        "| 0-A | p0-01..p0-02 | 片头署源角标（learn.shareai） |\n"
        "| 0-B | p0-03..p0-04 | 普通镜 |\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_credit_storyboard_other_row_fails(tmp_path):
    """未登记句区间的 storyboard 行照常执法——行级豁免不外溢。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    (ep_root(ws, COURSE_S) / "script/storyboard.md").write_text(
        "## P0\n"
        "\n"
        "| 镜 | 句区间 | 画面 |\n"
        "|---|---|---|\n"
        "| 0-A | p0-01..p0-02 | 片头署源角标（learn.shareai） |\n"
        "| 0-B | p0-03..p0-04 | 对照 s01 讲解 |\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "s01" in out


def test_rule7_credit_scene_stem_passes(tmp_path):
    """具名场景文件（片头角标组件）整文件豁免；同集其他场景仍执法（下一用例）。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        scene_names={COURSE_S["slug"]: ("P0ColdOpen", "P1Ending")},
        toml=credit_toml(stems='scene_stems = ["P0ColdOpen"]'),
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    (ep_root(ws, COURSE_S) / "video/src/scenes/P0ColdOpen.tsx").write_text(
        "export const P0ColdOpen = () => null;\n"
        "// 片头署源角标：learn.shareai.run/zh/\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule7_credit_scene_other_stem_fails(tmp_path):
    """未登记 stem 的场景文件出现站点标识照常 FAIL。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        scene_names={COURSE_S["slug"]: ("P0ColdOpen", "P1Ending")},
        toml=credit_toml(stems='scene_stems = ["P0ColdOpen"]'),
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    (ep_root(ws, COURSE_S) / "video/src/scenes/P1Ending.tsx").write_text(
        "export const P1Ending = () => null;\n// 信源：learn.shareai\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "learn.shareai" in out


def test_rule7_credit_unknown_id_fails(tmp_path):
    """白名单句 id 在该集口播行中找不到——响亮 FAIL（防 typo 静默空转）。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        toml=credit_toml(ids='narration_ids = ["p0-99"]'),
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "p0-99" in out and "找不到" in out


def test_rule7_credit_unknown_slug_fails(tmp_path):
    """source_credit 引用 series.json 之外的 slug——响亮 FAIL。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        toml=credit_toml(slug="ep-ghost"),
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "ep-ghost" in out


def test_rule7_credit_missing_narration_fails(tmp_path):
    """已登记署源位但该集 narration.md 未落盘——前置条件缺失，响亮 FAIL。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=credit_toml()
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").unlink()
    rc, out = run_series_check(ws)
    assert rc == 1 and "已登记署源位但缺 script/narration.md" in out


def test_rule7_credit_unknown_stem_fails_when_storyboard_exists(tmp_path):
    """stem 无对应 .tsx 且 storyboard 已定稿——响亮 FAIL（与规则 6 触发条件同构）。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        toml=credit_toml(stems='scene_stems = ["P0Ghost"]'),
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        CREDIT_NARRATION, encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "P0Ghost" in out and ".tsx" in out


def test_rule7_credit_unknown_stem_tolerated_before_storyboard(tmp_path):
    """storyboard 未落盘时 scenes/ 留空是合法脚手架期——stem 存在性不校验。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        scene_names={COURSE_S["slug"]: None},
        toml=credit_toml(
            ids='narration_ids = ["p0-01"]', stems='scene_stems = ["P0Ghost"]'
        ),
    )
    rc, out = run_series_check(ws)
    assert rc == 0 and "P0Ghost" not in out


@pytest.mark.parametrize(
    "toml",
    [
        # narration_ids 非字符串列表（裸字符串是最顺手的 typo 形态）
        '[check_series]\n\n[check_series.source_credit."ep-course"]\nnarration_ids = "p0-02"\n',
        # 列表元素非字符串
        '[check_series]\n\n[check_series.source_credit."ep-course"]\nnarration_ids = [1]\n',
        # source_credit 本体非表
        '[check_series]\nsource_credit = ["ep-course"]\n',
        # 条目值非表（slug 键直接取字符串值）
        '[check_series]\n\n[check_series.source_credit]\nep-course = "x"\n',
    ],
)
def test_rule7_credit_bad_shape_fails(tmp_path, toml):
    """配置形态错（非字符串列表 / 非表）→ FAIL，不静默忽略——豁免是删执法
    的操作，坏形态静默等于门变松而无人知晓。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=toml
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "source_credit" in out


def test_rule7_credit_empty_table_behaves_as_absent(tmp_path):
    """`[check_series.source_credit]` 显式空表 = 未声明任何署源位——全量执法，
    与无配置的现状一致（既有规则 7 用例整体回归「完全无键」形态，此处钉空表）。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S)],
        {},
        toml='[check_series]\ncourse_series_ids = ["claude-code-explained"]\n\n[check_series.source_credit]\n',
    )
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 课程作者拆解过源码。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "课程" in out


# ── 规则 8 · 下期卡与 series.json 同步（2026-08-23 评审修复引入）──────────────
#: P6 文本须含本集标题与下集标题的主段（「：」后半）；标题带主副结构时画面卡
#: 只放副题。系列 id 须在 next_card_series_ids（配了统一收尾装置的系列）。
#: accent 与 COURSE_S 错开（规则 4 系列内禁撞色）。
NEXT_EP2 = {
    "episode": 2,
    "slug": "ep-next2",
    "path": "episodes/ep-next2",
    "title": "规划层：视野是安排出来的",
    "accents": ["#9C90EE"],
    "paper": {},
}


def _write_p6(ws: Path, ep: dict, body: str) -> None:
    p6 = ep_root(ws, ep) / "video/src/scenes"
    p6.mkdir(parents=True, exist_ok=True)
    (p6 / "P6Ending.tsx").write_text(
        "export const P6Ending = () => null;\n" + body, encoding="utf-8"
    )


def test_rule8_next_card_stale_title_fails(tmp_path):
    """下期卡硬编码的旧标题与 series.json 不符——系列更名时的陈旧预告，FAIL。"""
    ws = build_workspace(
        tmp_path,
        [
            S(
                "claude-code-explained",
                {**COURSE_S, "title": "执行层：一个循环"},
                NEXT_EP2,
            )
        ],
        {},
        toml=NEXT_CARD_TOML,
    )
    # 用 series.json 的最新标题替换画面卡的旧串 → 陈旧
    _write_p6(
        ws,
        COURSE_S,
        "// {'下期 · 规划层'} {'旧标题占位'}",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则8" in out and "视野是安排出来的" in out


def test_rule8_own_identity_card_missing_fails(tmp_path):
    """身份卡缺本集标题（更名后只改了下期卡）——FAIL。"""
    ws = build_workspace(
        tmp_path,
        [S("claude-code-explained", COURSE_S, NEXT_EP2)],
        {},
        toml=NEXT_CARD_TOML,
    )
    _write_p6(
        ws,
        COURSE_S,
        "// 只有下期卡：{'视野是安排出来的'}，身份卡标题没更新",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则8" in out and "身份卡缺本集标题" in out


def test_rule8_synced_cards_pass(tmp_path):
    """身份卡 + 下期卡都与 series.json 主段一致——静默。"""
    ws = build_workspace(
        tmp_path,
        [
            S(
                "claude-code-explained",
                {**COURSE_S, "title": "执行层：一个循环"},
                NEXT_EP2,
            )
        ],
        {},
        toml=NEXT_CARD_TOML,
    )
    _write_p6(
        ws,
        COURSE_S,
        "// {'执行层：一个循环'} {'下期 · 规划层'} {'视野是安排出来的'}",
    )
    _write_p6(
        ws,
        NEXT_EP2,
        "// {'视野是安排出来的'}（末集，无下期断言）",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule8_paper_series_not_policed(tmp_path):
    """self-evolution 系无身份卡装置（旧版论文型收尾）——规则 8 不进门。"""
    ws = build_workspace(
        tmp_path, [S("self-evolution", EP1, EP2)], {}, toml=NEXT_CARD_TOML
    )
    # EP1 的 P6 只有「我们下期再见」，无任何标题卡
    _write_p6(ws, EP1, "// {'我们下期再见'}")
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rules_7_8_inactive_without_workspace_config(tmp_path):
    """空默认（vibe-video.toml 缺席）：系列 id 集为空 → 规则 7 的「站点」判据与
    规则 8 整体不激活——独立新工作区在声明内容策略前不被误伤。

    与 test_rule7_zhandian_word_course_series_fails / 规则 8 各 FAIL 用例
    构成「同一违规、配置前后」的对拍；强标识（课程/章号）不在此列——它不随
    配置，全系列执法（见 test_rule7_strong_marker_in_paper_series_fails）。"""
    ws = build_workspace(tmp_path, [S("claude-code-explained", COURSE_S, NEXT_EP2)], {})
    (ep_root(ws, COURSE_S) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 配套站点上还有一张图。\n", encoding="utf-8"
    )
    _write_p6(ws, COURSE_S, "// {'下期 · 规划层'} {'旧标题占位'}")
    rc, out = run_series_check(ws)
    assert rc == 0 and "规则7" not in out and "规则8" not in out


# ── en 译稿：规则 1 英文顺序词 + 规则 7 受检面（I-004）──────────────────────


def test_rule1_en_ordinal_word_fails(tmp_path):
    """en 译稿口播出现英文顺序词（previous episode 等）——序号只允许存在于
    视觉层与 series.json，en 侧同理执法。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    (ep_root(ws, EP1) / "script/narration.en.md").write_text(
        "## P0\n\n- [p0-01] In the previous episode we covered the loop.\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "previous episode" in out


def test_rule1_en_next_time_closing_passes(tmp_path):
    """白名单：`see you next time` 收尾语放行——顺序无关的告别语（与 zh「下期」
    同一先例），正则只收 next episode 而不收裸 next。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    (ep_root(ws, EP1) / "script/narration.en.md").write_text(
        "## P0\n\n- [p0-01] That is the whole picture. See you next time!\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule1_en_ordinal_word_boundaries(tmp_path):
    """词边界 + 惯用法：`this series of …`（「这一连串」）放行；zh「上一集」最常见
    的英文说法 last episode 命中。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    en_md = ep_root(ws, EP1) / "script/narration.en.md"
    en_md.write_text(
        "## P0\n\n- [p0-01] This series of commands builds the index.\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out
    en_md.write_text(
        "## P0\n\n- [p0-01] In the last episode we built the index.\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "last episode" in out


def test_rule7_en_narration_in_audience_globs(tmp_path):
    """AUDIENCE_GLOBS 增 narration.en.md：英文稿里的站点标识同样进门（ASCII
    章号在英文稿更易顺手写出）；他集标题互查对 en 跳过（标题仅 zh，已知边界）。"""
    ws = build_workspace(
        tmp_path, [S("claude-code-explained", COURSE_S)], {}, toml=COURSE_TOML
    )
    (ep_root(ws, COURSE_S) / "script/narration.en.md").write_text(
        "## P0\n\n- [p0-01] See the course site for details (s01).\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则7" in out and "s01" in out and "narration.en.md" in out


# ── 组件口播字面量容器（I-050）──────────────────────────────────────────────
#: 系列片头等组件的口播是独立音轨资产、设计上不入 narration.md——规则 1 若只扫
#: narration.md，组件 NARRATION/SUBS 字面量即执法盲区（上游 ISSUE-208：「本系列」
#: 在 series-intro.tsx NARRATION 漏网，人工核对才发现、重配音收口）。判据与
#: narration 扫描同源：zh/en 顺序词 + 他集标题互查（宿主集路径段排除自身）；
#: 视觉层（不在容器内的场景内联序数词）结构性不进门——序号活在视觉层。
INTRO_TSX = "episodes/ep-a/video/src/components/series-intro.tsx"


def test_rule1_component_narration_ordinal_word_fails(tmp_path):
    """NARRATION 容器含「本系列」——上游事故形态的机器复刻：扩面前此处全绿
    漏放行（本用例即红），扩面后必须 FAIL。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const NARRATION = '本系列视频讲一个循环。';\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "本系列" in out
    assert "series-intro.tsx" in out and "NARRATION" in out


def test_rule1_component_subs_ordinal_word_fails(tmp_path):
    """SUBS 数组（…as const 形态）含「第N集」序数词——容器体到分号截断后逐串受检。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: ("const SUBS = [\n  '开场',\n  '第三集讲什么',\n] as const;\n")},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "第三集" in out and "SUBS" in out


def test_rule1_visual_layer_ordinal_word_passes(tmp_path):
    """场景内联 `ep: '第一集'` 是视觉层进度卡（序号活在视觉层）——不在
    NARRATION/SUBS 容器内的序数词必须放行。方案比选反例：全量扫 tsx 观众层
    文本会误伤 self-evolving 系 P6Ending 的合法进度卡、逼出逃逸口
    （常假报的门等于被关掉的门）。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {
            "episodes/ep-a/video/src/scenes/P0Hook.tsx": (
                "export const P0Hook = () => null;\n"
                "const EPS = [\n"
                "  {title: '甲集标题', ep: '第一集'},\n"
                "  {title: '乙集标题', ep: '第二集'},\n"
                "];\n"
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule1_clean_spoken_containers_pass(tmp_path):
    """干净容器（修订后的口播文案）静默——扩面不制造存量假报。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {
            INTRO_TSX: (
                "const NARRATION =\n"
                "  '这套视频讲一个循环，' +\n"
                "  '机制层层递进。';\n"
                "const SUBS = ['这套视频讲一个循环', '机制层层递进'] as const;\n"
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule1_component_en_ordinal_word_fails(tmp_path):
    """容器内英文顺序词（next episode 等）——en 侧与 narration.en.md 同权执法。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const NARRATION = 'In the next episode we cover the loop.';\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "next episode" in out


def test_rule1_component_other_title_fails(tmp_path):
    """容器内他集标题——宿主集（ep-a）之外的同系列他集标题互查。
    跨系列语义由 test_rule1_component_cross_series_title_fails 单独钉住。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const SUBS = ['我们接着《乙集标题》讲'] as const;\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "乙集标题" in out and "他集标题" in out


def test_rule1_component_own_title_passes(tmp_path):
    """宿主集自身标题放行——与 narration 扫描「欢迎来到《本集》」同一先例
    （场景组件的字幕容器复述本集标题是合法形态）。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const SUBS = ['欢迎来到《甲集标题》'] as const;\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


# ── 组件口播容器加固（PR #42 评审 15 条）──────────────────────────────────────
#: 容器正则的边界形态：评审用内存变异实证，下列每条都能让 I-050 首版 7 例仍全绿。
#: 分「修复型」（首版红）与「钉住型」（首版也绿，防加固后又被改坏——变异杀手）两类。
SCENE_TSX = "episodes/ep-a/video/src/scenes/P0Hook.tsx"
EP_X_TITLE_SUBS = "const SUBS = ['我们接着《丙集标题》讲'] as const;\n"


def test_rule1_component_empty_string_literal_does_not_crash(tmp_path):
    """单引号空串曾让 `lit.group(1) or lit.group(2)` 得到 None，`t in s` 抛
    TypeError——整个 check_series 裸 Traceback 退出、其余规则不再执行。
    空串必须被跳过，且不影响同容器内其余字面量的执法。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const SUBS = ['开场', '', '本系列'] as const;\n"},
    )
    rc, out = run_series_check(ws)
    assert "Traceback" not in out, out
    assert rc == 1 and "规则1" in out and "本系列" in out


def test_rule1_component_empty_string_only_passes(tmp_path):
    """`SUBS.join('')` 之类派生写法里只有空串——静默放行而非崩溃。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const NARRATION = ['开场', '收尾'].join('');\n"},
    )
    rc, out = run_series_check(ws)
    assert "Traceback" not in out and rc == 0, out


@pytest.mark.parametrize(
    "decl",
    [
        "const NARRATION: string = '本系列视频';\n",
        "const SUBS: readonly string[] = ['本系列'];\n",
    ],
)
def test_rule1_component_type_annotation_fails(tmp_path, decl):
    """带类型注解的容器（`const X: T = …`）曾整块逃出执法面。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {INTRO_TSX: decl})
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "本系列" in out


def test_rule1_component_en_suffixed_container_fails(tmp_path):
    """en 口播容器 `NARRATION_EN` / `SUBS_EN`——双语共存时 en 同权执法的锚点。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const NARRATION_EN = 'In the next episode we cover it.';\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "next episode" in out
    assert "NARRATION_EN" in out


def test_rule1_component_unrelated_const_not_captured(tmp_path):
    """`NARRATION_FOO` 不是口播容器（后缀只认两位大写语种码）——不误捕。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const NARRATION_FOO = '本系列';\nconst T = {a: '第一集'};\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule1_component_semicolonless_does_not_swallow_visual_layer(tmp_path):
    """无分号写法（合法 TS）：容器后紧跟视觉层 `ep: '第一集'` 进度卡——曾被
    `.*?;` 一路吞到下个分号，造成假 FAIL。容器必须在下一条声明处终止。
    这是仓内价值观「常假报的门等于被关掉的门」的直接回归。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {
            INTRO_TSX: (
                "const NARRATION = '这套视频讲一个循环'\n"
                "const CARDS = [{ep: '第一集'}, {ep: '第二集'}];\n"
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule1_component_semicolonless_still_enforced(tmp_path):
    """无分号容器内的顺序词仍必须 FAIL——终止条件放宽不得变成漏检。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {
            INTRO_TSX: (
                "const NARRATION = '本系列视频讲一个循环'\n"
                "const CARDS = [{ep: '第一集'}];\n"
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "本系列" in out
    assert "第一集" not in out, "视觉层 `ep: '第一集'` 不应被卷进容器体"


@pytest.mark.parametrize(
    ("body", "expect_fail"),
    [
        # 注释里的 `;` 不得截断容器体——其后的「本系列」仍须被抓到
        ("const SUBS = [\n  // 注意; 这里\n  '本系列',\n];\n", True),
        ("const SUBS = [\n  /* 旧稿; 删 */\n  '本系列',\n];\n", True),
        # 注释掉的字符串不是口播——不得误收
        ("const SUBS = [\n  // '本系列'\n  '干净',\n];\n", False),
        ("const SUBS = [\n  /* '第一集' */\n  '干净',\n];\n", False),
    ],
)
def test_rule1_component_comments_are_not_spoken(tmp_path, body, expect_fail):
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {INTRO_TSX: body})
    rc, out = run_series_check(ws)
    assert (rc == 1 and "规则1" in out) if expect_fail else rc == 0, out


def test_rule1_component_title_split_across_literals_fails(tmp_path):
    """他集标题被 `+` 折行 / SUBS 切窗切在两个字面量之间——真实 NARRATION 正是
    在「，」「：」后折行，且多数标题自带这类标点。他集标题须在容器内字面量
    按序拼接后的串上判；顺序词仍逐字面量判（防 SUBS 窗口边界假命中）。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {INTRO_TSX: "const NARRATION = '接着《乙集' + '标题》讲';\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "乙集标题" in out and "他集标题" in out


def test_rule1_component_container_boundary_exempts_rest_of_file(tmp_path):
    """钉住型：同一 series-intro.tsx 内，干净容器之后的视觉层 `ep: '第一集'`
    进度卡必须放行——这才是真实 series-intro.tsx 的形态。把扫描改成贪婪匹配
    或扫到文件尾，本例立刻变红（I-050 首版的 P0Hook 用例里根本没有容器，
    只证明了「无容器文件不扫」，没证明「同文件容器之外豁免」）。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {
            INTRO_TSX: (
                "const NARRATION = '这套视频讲一个循环';\n"
                "const SUBS = ['这套视频', '讲一个循环'] as const;\n"
                "const CARD = {ep: '第一集', next: '第二集'};\n"
            )
        },
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_rule1_scenes_container_ordinal_word_fails(tmp_path):
    """钉住型：SPOKEN_CONTAINER_GLOBS 含 scenes/*.tsx，但首版 4 条 FAIL 用例
    全走 components/——把 glob 收窄为只扫 components，首版 7 例仍全绿，
    scenes/ 内的 NARRATION 顺序词静默放行。本例钉死 scenes/ 的执法路径。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, EP2)],
        {SCENE_TSX: "const NARRATION = '本系列视频讲一个循环。';\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "本系列" in out
    assert "scenes/P0Hook.tsx" in out and "NARRATION" in out


def test_rule1_component_cross_series_title_fails(tmp_path):
    """钉住型：他集标题互查跨系列全局同权——ep-a（alpha 系）的组件容器提到
    beta 系的标题仍 FAIL。把候选标题收窄为宿主所在系列，同系列用例仍绿而
    本例变红。仿 narration 侧 test_cross_series_spoken_title_fails。"""
    ws = build_workspace(
        tmp_path,
        [S("alpha", EP1, EP2), S("beta", OTHER1)],
        {INTRO_TSX: EP_X_TITLE_SUBS},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "丙集标题" in out and "他集标题" in out


# ── 一级系列子文件夹布局（I-081）──────────────────────────────────────────────
#: episodes/<组>/<集目录>（series.json 以 path 字段登记）。判据：嵌套集与平面
#: 集同权执法（规则 7 受检 / 组件容器受检 / 孤儿点名），组目录自身不当孤儿
#: 点名。旧单层 glob 与 parts[1] 归因对嵌套集零扫描——静默假绿比 FAIL 更危险。
NESTED_EP = {
    "episode": 2,
    "slug": "ep-n1",
    "path": "episodes/demo-group/ep-n1",
    "title": "丁集标题",
    "accents": ["#4A9EFF"],
    "paper": {},
}
NESTED_INTRO_TSX = "episodes/demo-group/ep-n1/video/src/components/series-intro.tsx"
#: 嵌套用例的课程系 toml（系列 id 与 S("t", …) 对齐）；「站点」词的执法需要它，
#: 强标识（课程/章号）则不随配置。
NESTED_COURSE_TOML = '[check_series]\ncourse_series_ids = ["t"]\n'


def nested_credit_toml(slug: str = "ep-n1") -> str:
    """嵌套集署源豁免 toml——归因验证需豁免与课程系两键齐走。"""
    return (
        "[check_series]\n"
        'course_series_ids = ["t"]\n'
        "\n"
        f'[check_series.source_credit."{slug}"]\n'
        'narration_ids = ["p0-01"]\n'
        "scene_stems = []\n"
    )


def test_nested_layout_clean_passes(tmp_path):
    """嵌套集干净工作区整体全绿——布局支持本身不制造任何假报（含组目录）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, NESTED_EP)], {})
    rc, out = run_series_check(ws)
    assert rc == 0, out
    assert "未登记到 series.json" not in out  # 组目录不是孤儿


def test_rule7_nested_episode_marker_fails(tmp_path):
    """防盲区回归核心断言：嵌套集 narration 的站点标识照常被抓。「站点」词
    同时钉住 is_course 归因——组内集须随其所属系列吃到课程系执法，而不是按
    组名（旧 parts[1] 口径）判空放行。"""
    ws = build_workspace(
        tmp_path, [S("t", EP1, NESTED_EP)], {}, toml=NESTED_COURSE_TOML
    )
    (ep_root(ws, NESTED_EP) / "script/narration.md").write_text(
        "## P0\n\n- [p0-02] 课程作者拆解过源码，他说……\n"
        "- [p0-03] 配套站点上还有一张图。\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and out.count("规则7") == 2
    assert "demo-group/ep-n1/script/narration.md" in out
    assert "「课程」" in out and "「站点」" in out


def test_rule7_nested_credit_exempt_passes(tmp_path):
    """嵌套集署源豁免生效 = 归因正确：登记句按 slug 命中豁免白名单。归因若取
    组名（旧 parts[1] 口径），credit.get(组名) 落空、登记句照常 FAIL。"""
    ws = build_workspace(
        tmp_path, [S("t", EP1, NESTED_EP)], {}, toml=nested_credit_toml()
    )
    (ep_root(ws, NESTED_EP) / "script/narration.md").write_text(
        "## P0\n\n- [p0-01] 本片改编自开源课程 Learn Claude Code。\n",
        encoding="utf-8",
    )
    rc, out = run_series_check(ws)
    assert rc == 0, out


def test_nested_orphan_with_narration_fails(tmp_path):
    """组目录下的未登记集（narration.md 已落盘）必须 FAIL 点名——旧口径对组内
    一级不可见；组目录自身不进消息（布局容器不是工程）。"""
    ws = build_workspace(tmp_path, [S("t", EP1, NESTED_EP)], {})
    orphan = ws / "episodes" / "demo-group" / "orphan-n-video"
    (orphan / "script").mkdir(parents=True)
    (orphan / "script" / "narration.md").write_text(
        "## P0\n\n- [p0-01] 独立成片。\n", encoding="utf-8"
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则4" in out and "orphan-n-video" in out
    assert "已有 narration.md" in out
    assert "demo-group 未登记" not in out


def test_rule1_nested_component_container_fails(tmp_path):
    """嵌套集的组件口播容器（SPOKEN_CONTAINER_GLOBS 第二档）照常受检——旧
    单层 glob 对 episodes/<组>/ 内的 NARRATION/SUBS 零扫描。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, NESTED_EP)],
        {NESTED_INTRO_TSX: "const NARRATION = '本系列视频讲一个循环。';\n"},
    )
    rc, out = run_series_check(ws)
    assert rc == 1 and "规则1" in out and "本系列" in out
    assert "demo-group/ep-n1" in out


# ---------------- --project 只查一集（I-161）----------------

EP4 = {**OTHER1, "episode": 3, "slug": "ep-c", "path": "episodes/ep-c"}
#: (规则, 乙集里改哪个文件, 改成什么)：每条都只让乙集自己犯规，甲、丙两集干净。
BREAKS = [
    ("规则1", "script/narration.md", "## P0\n\n- [p0-01] 上一集讲过。\n"),
    ("规则1", "video/src/components/Intro.tsx", "const NARRATION = '本系列讲循环';\n"),
    ("规则2", "notes.md", "先是《丙集标题》，再是《甲集标题》。\n"),
    ("规则3", "notes.md", "第三集是《甲集标题》。\n"),
    ("规则4", "video/src/design/theme.ts", "export const theme = {} as const;\n"),
    ("规则5", "README.md", "# 乙集标题\n[坏链](./nope.md)\n"),
    ("规则6", "video/src/Main.tsx", main_tsx("P0Hook", "P1Ending", "P2Ghost")),
    ("规则7", "script/storyboard.md", "## P0\n\n- learn.shareai 首页\n"),
]


@pytest.mark.parametrize(
    ("rule", "rel", "text"), BREAKS, ids=[f"{r}-{Path(p).name}" for r, p, _ in BREAKS]
)
def test_project_reports_only_that_episode(tmp_path, rule, rel, text):
    """毛病在乙集：点甲集放行且一个字不提乙集，点乙集照拦，不点照旧全查。"""
    ws = build_workspace(
        tmp_path, [S("t", EP1, EP2, EP4)], {f"{EP2['path']}/{rel}": text}
    )
    rc, out = run_series_check(ws, "--project", str(ep_root(ws, EP1)))
    assert rc == 0 and "ep-b" not in out and "只查 ep-a" in out, out
    for args in (("--project", str(ep_root(ws, EP2))), ()):
        rc, out = run_series_check(ws, *args)
        assert rc == 1 and f"FAIL {rule}" in out, out


def test_project_skips_workspace_level_debt(tmp_path):
    """工作区根文档、未登记目录、别的集的序号断档，都不算点到的那集的毛病。"""
    ws = build_workspace(
        tmp_path,
        [S("t", EP1, {**EP2, "episode": 5})],
        {
            "notes.md": "[坏链](./nope.md)\n",
            "episodes/orphan/script/narration.md": "## P0\n\n- [p0-01] 独立成片。\n",
        },
    )
    rc, out = run_series_check(ws, "--project", str(ep_root(ws, EP1)))
    assert rc == 0 and "FAIL 0" in out and "orphan" not in out, out
    rc, out = run_series_check(ws)
    assert rc == 1 and "FAIL 3" in out and "orphan" in out, out


def test_project_still_compares_with_the_whole_series(tmp_path):
    """收窄的是「查谁」不是「拿什么比」：他集标题、系列配色、下集标题照样取自整份清单，
    点一集就查不出它跟别集撞车，等于放水。"""
    ws = build_workspace(
        tmp_path,
        [
            S(
                "claude-code-explained",
                {**COURSE_S, "accents": NEXT_EP2["accents"]},
                NEXT_EP2,
            )
        ],
        {
            f"{COURSE_S['path']}/script/narration.md": (
                f"## P0\n\n- [p0-01] 见《{NEXT_EP2['title']}》。\n"
            )
        },
        toml=NEXT_CARD_TOML,
    )
    _write_p6(ws, COURSE_S, f"// {{'{COURSE_S['title']}'}} {{'旧的下集标题'}}")
    rc, out = run_series_check(ws, "--project", str(ep_root(ws, COURSE_S)))
    assert rc == 1, out
    assert "口播出现他集标题" in out
    assert "系列内撞色" in out and "下期卡缺下集标题" in out


def test_project_not_registered_exits_loudly(tmp_path):
    """路径打错或还没登记：点名已登记的集并退出，不当成「查过了，没毛病」。"""
    ws = build_workspace(tmp_path, [S("t", EP1, EP2)], {})
    rc, out = run_series_check(ws, "--project", str(ws / "episodes/ep-typo"))
    assert rc != 0 and "episodes/ep-a" in out and "FAIL 0" not in out, out


# ---------------- 句行文法单一事实源（I-118）----------------


def test_spoken_line_grammar_literal_only_in_build_narration():
    """句行文法只保留一份：`scripts/*.py` 里句行文法字面量只许出现在
    build_narration.py（LINE_RE）。check_series 的 SPOKEN_LINE_RE 借它的 pattern
    再加 re.M——两份正则各自演化时，规则 1 的口播扫描、规则 7 的署源回溯会和
    build 的读法分叉。"""
    literal = "(?P<id>[a-z0-9-]+)"
    hits = sorted(
        p.name
        for p in SCRIPTS_DIR.glob("*.py")
        if literal in p.read_text(encoding="utf-8")
    )
    assert hits == ["build_narration.py"], hits
