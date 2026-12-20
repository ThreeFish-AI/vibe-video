"""渲染引擎分派面：分集 `render.engine` → 骨架模板根与 ffmpeg 命令，外加策划声明一致性门。

取值域与默认值住 config（SCHEMA 单一事实源），本模块只做按引擎分派。Remotion
分支逐字保持既有命令且不读任何新环境变量：存量集零行为变化的担保落在这里。
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import paths  # noqa: E402

#: 引擎 → 骨架模板根（scaffold 复制源、verify_skeleton 比对源）。
TEMPLATES: dict[str, Path] = {
    "remotion": paths.SKILL / "assets" / "video-skeleton",
    "hyperframes": paths.SKILL / "assets" / "hyperframes-skeleton",
}
#: Remotion 集的 ffmpeg：经分集 node_modules 调 remotion 内置二进制（既有口径）。
REMOTION_FFMPEG = ("pnpm", "exec", "remotion", "ffmpeg")
#: HyperFrames 集的完整 ffmpeg 路径（机器属性，ffprobe 取同目录）。
FFMPEG_ENV = "VIBE_VIDEO_FFMPEG"
#: 规则 → 声明可配的引擎：决策表的「推荐引擎」加「回退路径」里的引擎（第五章回退后，声明行
#: 换成回退引擎、规则 ID 不变）；R0、R1 由 owner 或系列定，两种都认。
#: tests/test_engine_routing.py 从决策表解析出同一张映射钉住。
RULE_ENGINES: dict[str, tuple[str, ...]] = {
    "R0": ("remotion", "hyperframes"),
    "R1": ("remotion", "hyperframes"),
    "R2": ("remotion",),
    "R3": ("remotion",),
    "R4": ("remotion",),
    "R5": ("remotion", "hyperframes"),
    "R6": ("remotion",),
    "R7": ("hyperframes", "remotion"),
    "R8": ("hyperframes", "remotion"),
    "R9": ("remotion",),
}
#: 路由规则 ID 取值域（与决策表、流程图同集）。
RULE_IDS = tuple(RULE_ENGINES)
#: planning.md 渲染引擎声明行（ENGINE-ROUTING.md 第四章）：括号与分号全角半角都认，
#: 右括号之后是回退说明，不解析。
DECLARATION_RE = re.compile(
    r"^渲染引擎[:：]\s*(?P<engine>[^\s（(]+)\s*[（(]\s*(?P<rule>R\d+)\s*[；;]"
    r"\s*回退\s*(?P<fallback>[^）)]+?)\s*[）)]"
)
PLANNING = Path("script") / "planning.md"


def engine_of(project: Path) -> str:
    """→ 分集引擎；取值域外大声退出（不落回默认引擎）。"""
    try:
        return config.render_engine(project)
    except ValueError as e:
        sys.exit(f"FAIL: {e}")


def ffmpeg_cmd(project: Path) -> list[str]:
    """→ 该集抽帧与编码用的 ffmpeg 命令前缀。"""
    if engine_of(project) == "remotion":
        return list(REMOTION_FFMPEG)
    return [str(full_ffmpeg())]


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


def _declaration_line(planning: Path) -> str | None:
    """→ planning.md 头部的渲染引擎声明行；没有返回 None。

    头部指首个 `##` 级标题或表格行之前。H1 标题与引用块可以在上面：真实语料多以
    `# 策划案…` 与引用块打头、成本档位写在其后，遇到 H1 就停会漏掉整段头部。引用块里
    的同格式行去掉 `>` 后照认，写在那里也不会被静默跳过。"""
    for raw in planning.read_text(encoding="utf-8").splitlines():
        text = raw.strip()
        if text.startswith(("##", "|")):
            return None
        text = text.lstrip(">").strip()
        if re.match(r"渲染引擎[:：]", text):
            return text
    return None


def check_declaration(project: Path) -> list[str]:
    """planning.md 渲染引擎声明 × `[render] engine` 一致性门 → 问题清单（空即通过）。

    没有 planning.md 跳过（建集早于 ② 定案）；Remotion 集缺声明不报（存量集与缺省
    路径）；hyperframes 集缺声明即报：HF 是 opt-in，须写明命中的规则。规则与引擎的
    组合按 RULE_ENGINES 执法。"""
    planning = project / PLANNING
    if not planning.is_file():
        return []
    engine = engine_of(project)
    line = _declaration_line(planning)
    form = "`渲染引擎: <remotion|hyperframes>（<规则 ID>；回退 <remotion|hyperframes|无>）`"
    if line is None:
        if engine == "remotion":
            return []
        return [
            f"{PLANNING} 缺渲染引擎声明：hyperframes 集须在头部（首个 `##` 节标题之前）"
            f"写 {form}（references/ENGINE-ROUTING.md 第四章）"
        ]
    m = DECLARATION_RE.match(line)
    if not m:
        return [f"{PLANNING} 渲染引擎声明格式不对：{line!r}，应为 {form}"]
    declared, rule, fallback = m["engine"], m["rule"], m["fallback"]
    problems = []
    if declared not in config.RENDER_ENGINES:
        problems.append(
            f"{PLANNING} 声明的引擎 {declared!r} 不在 {' | '.join(config.RENDER_ENGINES)} 之内"
        )
    if rule not in RULE_IDS:
        problems.append(f"{PLANNING} 规则 ID {rule!r} 不在 R0 至 R9 之内")
    elif declared in config.RENDER_ENGINES and declared not in RULE_ENGINES[rule]:
        problems.append(
            f"{PLANNING} 规则 {rule} 只能配 {' 或 '.join(RULE_ENGINES[rule])}，声明的是"
            f" {declared}：按决策表重判（references/ENGINE-ROUTING.md 第二章），"
            "owner 指定走 R0"
        )
    if fallback not in (*config.RENDER_ENGINES, "无"):
        problems.append(
            f"{PLANNING} 回退取值 {fallback!r} 应为 remotion、hyperframes 或「无」"
        )
    if declared in config.RENDER_ENGINES and declared != engine:
        problems.append(
            f"{PLANNING} 声明 {declared}，pipeline.toml [render] engine 生效值是 {engine}"
            "（缺键即 remotion）：两处须一致，改判步骤见 references/ENGINE-ROUTING.md 第五章"
        )
    return problems
