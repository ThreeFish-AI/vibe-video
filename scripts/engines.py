"""渲染引擎的单一分派点：分集 `render.engine` → 事实行（ENGINES），外加 ffmpeg 解析与策划声明一致性门。

机制与策略分离：引擎之间的差异写成 ENGINES 里的一行事实（策略）；调用方经 spec() 查字段、经 pick()
按引擎取实现、经 tool() / ffmpeg_cmd() 取 ffmpeg（机制），不自己按引擎名写分支（结构门见
tests/test_engine_dispatch.py）。取值域与默认值住 config（SCHEMA 单一事实源）。Remotion 行逐字保持既有
命令且不读任何新环境变量：存量集零行为变化的担保落在这里。
"""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import langs  # noqa: E402
import paths  # noqa: E402


@dataclass(frozen=True)
class EngineSpec:
    """一个渲染引擎的事实行。路径字段相对分集工程根（$P），在模板里同位。"""

    #: 骨架模板根（scaffold 复制源、verify_skeleton 比对源）
    template: Path
    #: 场景源目录与 glob（check_script 的场景扫描）
    scene_dir: str
    scene_glob: str
    #: 字幕实现文件，与 zh 单行前提的标记串（含它即当代模板，字幕宽度门生效）
    subtitle: str
    zh_single_line: str
    #: 主题令牌文件（撞色与对比度门）
    theme: str
    #: 内置 ffmpeg 的 node CLI（经分集 node_modules 调）；None = 要 VIBE_VIDEO_FFMPEG 指向的完整构建
    ffmpeg_cli: str | None
    #: 草渲抽帧体检的固定像素折算；None = 降采样草渲，按 render.draft_scale 折算
    qa_scale: float | None
    #: 能出的语言；None = langs 注册表全部（路由 R3）
    langs: tuple[str, ...] | None
    #: target_minutes 上限的路由前提，单位分钟（路由 R6 / F9）；None = 不限
    max_minutes: float | None
    #: 有逐帧 still 渲染（⑨ 分幕复检 --stills-plan）
    stills: bool
    #: scaffold 额外建的空内容目录
    content_dirs: tuple[str, ...]


ENGINES: dict[str, EngineSpec] = {
    "remotion": EngineSpec(
        template=paths.SKILL / "assets" / "video-skeleton",
        scene_dir="video/src/scenes",
        scene_glob="*.tsx",
        subtitle="video/src/components/Subtitle.tsx",
        zh_single_line="twoLine = !isZh",
        theme="video/src/design/theme.ts",
        ffmpeg_cli="remotion",
        qa_scale=None,
        langs=None,
        max_minutes=None,
        stills=True,
        content_dirs=(),
    ),
    "hyperframes": EngineSpec(
        template=paths.SKILL / "assets" / "hyperframes-skeleton",
        scene_dir="video/compositions",
        scene_glob="*.html",
        subtitle="video/chrome/vv-runtime.js",
        zh_single_line="ZH_SINGLE_LINE",
        theme="video/src/design/theme.css",
        ffmpeg_cli=None,  # 裁剪版缺 psnr/afade/alimiter，HF 只认完整构建
        qa_scale=1.0,  # HyperFrames 不做降采样渲染，草渲也是 1080p
        langs=(langs.PRIMARY,),  # 骨架没有 i18n 层，双语集走 Remotion
        max_minutes=10.0,  # 长集走 Remotion
        stills=False,
        content_dirs=("video/compositions",),
    ),
}
#: 缺 `[render] engine` 时的引擎（SCHEMA 默认值）；存量集都在这一行上。
DEFAULT: str = config.default("render.engine")
#: 引擎 → 骨架模板根（ENGINES 的投影，供只关心模板的调用方）。
TEMPLATES: dict[str, Path] = {name: s.template for name, s in ENGINES.items()}
#: HyperFrames 集的完整 ffmpeg 路径（机器属性，ffprobe 取同目录）。
FFMPEG_ENV = "VIBE_VIDEO_FFMPEG"


class Rule(NamedTuple):
    """决策表一行（ENGINE-ROUTING.md 第二章）：recommended 为 None 即由 F0/F1 定、两种都认；
    fallback 是回退路径里的引擎（第五章回退后声明换成它、规则 ID 不变），没有为 None。"""

    recommended: str | None
    fallback: str | None


#: tests/test_engine_routing.py 从决策表逐格解析出同一张表钉住。
RULES: dict[str, Rule] = {
    "R0": Rule(None, None),
    "R1": Rule(None, None),
    "R2": Rule("remotion", None),
    "R3": Rule("remotion", None),
    "R4": Rule("remotion", None),
    "R5": Rule("remotion", "hyperframes"),
    "R6": Rule("remotion", None),
    "R7": Rule("hyperframes", "remotion"),
    "R8": Rule("hyperframes", "remotion"),
    "R9": Rule("remotion", None),
}
#: 路由规则 ID 取值域（与决策表、流程图同集）。
RULE_IDS = tuple(RULES)
#: planning.md 渲染引擎声明行（ENGINE-ROUTING.md 第四章）：括号与分号全角半角都认。
DECLARATION_RE = re.compile(
    r"^渲染引擎[:：]\s*(?P<engine>[^\s（(]+)\s*[（(]\s*(?P<rule>R\d+)\s*[；;]"
    r"\s*回退\s*(?P<fallback>[^）)]+?)\s*[）)]"
)
#: 回退后声明行右括号之后的说明（第五章）：`回退自 <原引擎>，原因：<一句话>`，标点全角半角都认。
FALLBACK_NOTE_RE = re.compile(
    r"回退自\s*(?P<origin>[^\s，,]+)\s*[，,]\s*原因\s*[:：]\s*\S"
)
PLANNING = Path("script") / "planning.md"


def engine_of(project: Path) -> str:
    """→ 分集引擎；取值域外或 pipeline.toml 解析失败即大声退出（不落回默认引擎）。"""
    try:
        return config.render_engine(project)
    except ValueError as e:
        sys.exit(f"FAIL: {e}")


def spec(project: Path) -> EngineSpec:
    """→ 分集引擎的事实行。"""
    return ENGINES[engine_of(project)]


def spec_from_cfg(cfg: dict) -> EngineSpec | None:
    """已解析的配置 → 事实行；缺键按默认引擎，取值域外返回 None（诊断与校验路径只报不退，
    越界由 config.validate 点名）。"""
    return ENGINES.get(cfg.get("render", {}).get("engine", DEFAULT))


def pick(engine: str, **impl):
    """按引擎取调用方给的实现。必须给全每个引擎：新增引擎时各分派点在测试里一起变红，
    而不是静默落进某个 else。"""
    if set(impl) != set(ENGINES):
        raise TypeError(
            f"pick 须覆盖全部引擎 {sorted(ENGINES)}，实际给了 {sorted(impl)}"
        )
    return impl[engine]


def config_problems(cfg: dict) -> tuple[list[str], list[str]]:
    """引擎的路由前提 × 本集配置 → (FAIL, WARN)。pipeline 读配置时与 config.validate 一并执法，
    在合成配音、渲染之前拦下（R3 双语、R6 长集）。"""
    eng = cfg.get("render", {}).get("engine", DEFAULT)
    s = ENGINES.get(eng)
    fails: list[str] = []
    warns: list[str] = []
    if s is None:
        return fails, warns
    narration = cfg.get("narration", {})
    lang_list = narration.get("langs")  # 形状错（非 list）归 config.validate 报
    if s.langs is not None and isinstance(lang_list, list):
        if extra := [x for x in lang_list if x not in s.langs]:
            fails.append(
                f"{eng} 集只出 {'、'.join(s.langs)} 版，narration.langs 含 {extra}：双语集走"
                " Remotion（references/ENGINE-ROUTING.md R3），改判步骤见第五章"
            )
    tm = narration.get("target_minutes")
    if (
        s.max_minutes is not None
        and isinstance(tm, list)
        and len(tm) == 2
        and isinstance(tm[1], (int, float))
        and tm[1] > s.max_minutes
    ):
        warns.append(
            f"{eng} 集 narration.target_minutes 上限 {tm[1]:g} 分钟，超过 {s.max_minutes:g}："
            "长集按 references/ENGINE-ROUTING.md R6 走 Remotion，确需长集先按第五章改判"
        )
    return fails, warns


def ffmpeg_cmd(project: Path) -> list[str]:
    """→ 该集抽帧与编码用的 ffmpeg 前缀（包管理器 exec 形态，调用方在 video/ 下跑）。"""
    cli = spec(project).ffmpeg_cli
    return ["pnpm", "exec", cli, "ffmpeg"] if cli else [str(full_ffmpeg())]


def bundled_cli(project: Path) -> Path | None:
    """→ 本集 node_modules 里内置 ffmpeg 的 CLI 路径（不查装没装）；引擎要完整构建时 None。"""
    cli = spec(project).ffmpeg_cli
    return None if cli is None else project / "video" / "node_modules" / ".bin" / cli


class Tool(NamedTuple):
    """直调形态的命令前缀；cwd 非空时须在该目录下跑（内置 CLI 认分集 video/）。"""

    argv: list[str]
    cwd: Path | None


def tool(project: Path, name: str = "ffmpeg") -> Tool | None:
    """→ 本集 ffmpeg 或 ffprobe 的直调前缀；内置 CLI 没装返回 None，由调用方给各自的补救提示。"""
    exe = bundled_cli(project)
    if exe is None:
        full = full_ffmpeg() if name == "ffmpeg" else full_ffprobe()
        return Tool([str(full)], None)
    return Tool([str(exe), name], project / "video") if exe.is_file() else None


def full_ffmpeg() -> Path:
    """→ `VIBE_VIDEO_FFMPEG` 指向的完整 ffmpeg；未设或不是文件即大声退出。

    remotion 内置的裁剪版缺 psnr、afade、alimiter，HyperFrames 的音频混流在它上面
    以 exit 8 失败（审计报告 3.3）；HyperFrames 又不信任 node_modules 里的二进制，
    所以 HF 集只认显式指派的完整构建。"""
    raw = os.environ.get(FFMPEG_ENV, "").strip()
    if not raw:
        sys.exit(
            f"FAIL: hyperframes 集需要完整 ffmpeg（含 psnr/afade/alimiter）：设 "
            f"{FFMPEG_ENV}=<ffmpeg 路径>（如 Homebrew 的 /opt/homebrew/bin/ffmpeg），"
            "见 references/PIPELINE.md「环境变量」"
        )
    p = Path(raw).expanduser()
    if not p.is_file():
        sys.exit(f"FAIL: {FFMPEG_ENV}={raw} 不是文件")
    return p


def full_ffprobe() -> Path:
    """→ 与完整 ffmpeg 同目录的 ffprobe；缺失即大声退出。"""
    p = full_ffmpeg().with_name("ffprobe")
    if not p.is_file():
        sys.exit(
            f"FAIL: 缺 {p}：{FFMPEG_ENV} 指向的 ffmpeg 须与 ffprobe 同目录"
            "（Homebrew 与静态构建都成对分发）"
        )
    return p


def header_lines(planning: Path) -> Iterator[str]:
    """planning.md 头部逐行：首个 `##` 级标题或表格行之前。

    H1 标题与引用块可以在上面：真实语料多以 `# 策划案…` 与引用块打头、成本档位写在其后，
    遇到 H1 就停会漏掉整段头部。引用块里的行去掉 `>` 后照给，写在那里也不会被静默跳过。"""
    for raw in planning.read_text(encoding="utf-8").splitlines():
        text = raw.strip()
        if text.startswith(("##", "|")):
            return
        yield text.lstrip(">").strip()


def _declaration_line(planning: Path) -> str | None:
    """→ planning.md 头部的渲染引擎声明行；没有返回 None。"""
    return next(
        (t for t in header_lines(planning) if re.match(r"渲染引擎[:：]", t)), None
    )


def check_declaration(project: Path) -> list[str]:
    """planning.md 渲染引擎声明 × `[render] engine` 一致性门 → 问题清单（空即通过）。

    没有 planning.md 跳过（建集早于 ② 定案）；默认引擎的集缺声明不报（存量集与缺省路径）；
    其余引擎缺声明即报：HF 是 opt-in，须写明命中的规则。规则、引擎与回退槽按 RULES 对表执法。"""
    planning = project / PLANNING
    if not planning.is_file():
        return []
    engine = engine_of(project)
    line = _declaration_line(planning)
    form = "`渲染引擎: <remotion|hyperframes>（<规则 ID>；回退 <remotion|hyperframes|无>）`"
    if line is None:
        if engine == DEFAULT:
            return []
        return [
            f"{PLANNING} 缺渲染引擎声明：{engine} 集须在头部（首个 `##` 节标题或表格行之前）"
            f"写 {form}（references/ENGINE-ROUTING.md 第四章）"
        ]
    m = DECLARATION_RE.match(line)
    if not m:
        return [f"{PLANNING} 渲染引擎声明格式不对：{line!r}，应为 {form}"]
    declared, rule, slot = m["engine"], m["rule"], m["fallback"]
    problems = []
    if declared not in config.RENDER_ENGINES:
        problems.append(
            f"{PLANNING} 声明的引擎 {declared!r} 不在 {' | '.join(config.RENDER_ENGINES)} 之内"
        )
    if rule not in RULE_IDS:
        problems.append(f"{PLANNING} 规则 ID {rule!r} 不在 R0 至 R9 之内")
    if slot not in (*config.RENDER_ENGINES, "无"):
        problems.append(
            f"{PLANNING} 回退取值 {slot!r} 应为 remotion、hyperframes 或「无」"
        )
    if not problems:
        problems += _rule_problems(declared, rule, slot, line[m.end() :])
    if declared in config.RENDER_ENGINES and declared != engine:
        problems.append(
            f"{PLANNING} 声明 {declared}，pipeline.toml [render] engine 生效值是 {engine}"
            "（缺键即 remotion）：两处须一致，改判步骤见 references/ENGINE-ROUTING.md 第五章"
        )
    return problems


def _rule_problems(declared: str, rule_id: str, slot: str, note: str) -> list[str]:
    """规则 × 引擎 × 回退槽 × 右括号后说明，按决策表对表 → 至多一条问题。"""
    r = RULES[rule_id]
    allowed = (
        config.RENDER_ENGINES
        if r.recommended is None
        else tuple(e for e in (r.recommended, r.fallback) if e)
    )
    if declared not in allowed:
        return [
            f"{PLANNING} 规则 {rule_id} 只能配 {' 或 '.join(allowed)}，声明的是 {declared}："
            "按决策表重判（references/ENGINE-ROUTING.md 第二章），owner 指定走 R0"
        ]
    if slot == declared:
        return [
            f"{PLANNING} 回退槽写的是声明的引擎本身（{declared}）：写回退时换成的另一种引擎，"
            "没有就写「无」"
        ]
    if r.recommended is not None and declared == r.fallback:  # 第五章回退后的声明
        hit = FALLBACK_NOTE_RE.search(note)
        if hit is None or hit["origin"] != r.recommended:
            return [
                f"{PLANNING} {declared} 是规则 {rule_id} 的回退引擎：右括号后须写"
                f"「回退自 {r.recommended}，原因：…」（references/ENGINE-ROUTING.md 第五章，"
                "回退原因计入撤销条件统计）"
            ]
        if slot != "无":
            return [
                f"{PLANNING} 回退后的回退槽写「无」，实际是 {slot}"
                "（references/ENGINE-ROUTING.md 第五章）"
            ]
        return []
    if r.recommended is not None and slot not in {r.fallback or "无", "无"}:
        ok = f" {r.fallback} 或「无」" if r.fallback else "「无」"
        return [
            f"{PLANNING} 规则 {rule_id} 的回退槽只能写{ok}，实际是 {slot}"
            "（references/ENGINE-ROUTING.md 第二章回退路径列）"
        ]
    return []
