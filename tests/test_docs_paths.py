"""文档命令的路径锚定执法（双锚点架构：skill 根与工作区根物理分离）。

抽取为独立技能后，机制（skill 仓）与内容（工作区）不再同址，文档里的命令
一律用四变量组合，定义 SSOT 在 references/PIPELINE.md 的路径变量约定节：

  - ``$T`` = skill 根（机制所在，随安装位置变化：``~/.claude/skills/vibe-video``
    软链 / ``VIBE_VIDEO_HOME`` / 任意 clone 路径）
  - ``$W`` / ``$P`` / ``$V`` = 工作区根 / 分集工程 / 音色样本目录（内容所在，
    随用户把工作区放在哪变化）

本文件执法三类纪律（方向各不相同）：
  1. 变量定义 SSOT：$T/$W/$P/$V 各自在 references/PIPELINE.md 定义且仅定义一次；
     skills 与 SKILL.md 只引用不定义——重复定义意味着搬迁/改名时要同步 N 处。
  2. 命令锚定：$T 锚定的命令行里不得混入工作区相对字面量（voices/、episodes/
     裸前缀）——$T 是 skill 根，配上工作区相对路径在任何安装位置都不成立
     （混锚）。$W/$P/$V 引用合法。注意 `vibe-video.toml` 的 tts.ref 与
     series.json 的 path 是工作区根相对的**配置契约**，不是命令，不在受检面。
  3. 散文里的 Markdown 相对链接必须落到 skill 仓内真实文件——AGENTS.md 强制
     可跳转链接；把链接变量化会一次性造出十几条死链。

受检面：references/PIPELINE.md + references/NN-*.md（各篇阶段规格）+ SKILL.md + 根 RSI.md
（自改进协议，散文链接最密集的文档，纳入即受围栏/链接/变量/混锚四类执法）
+ references/MODELING-PLAYBOOK.md（RSI 建模经验沉淀面，条目指针须可跳转）。
references/ 下的手册（VOICE-CLONING.md 等，非 NN- 阶段规格）与根 README（门面）暂不在面内
——根 README 快速上手中的 T=/W=/P= 赋值块是 quickstart 实例化而非第二
定义处；若未来扩面把它纳入，须先为该块设豁免。
"""

from __future__ import annotations

import ast
import functools
import re
from pathlib import Path

import pytest

from paths import skill_root  # noqa: E402

REFERENCES = skill_root() / "references"
#: 阶段规格（显式 NN- glob：同目录的手册不进变量/混锚规则的受检面）
STAGE_SPECS = "[0-9][0-9]-*.md"
PIPELINE_MD = REFERENCES / "PIPELINE.md"
SKILL_MD = skill_root() / "SKILL.md"
RSI_MD = skill_root() / "RSI.md"
PLAYBOOK_MD = REFERENCES / "MODELING-PLAYBOOK.md"

FENCE_RE = re.compile(r"^```")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
#: 行内代码跨算「命令」的判据：经典命令调用形态，或直接引用了任何路径变量——
#: 把 $ 变量写进行内跨就意味着它在充当命令（references/07 的命令历史上就写成
#: 行内跨而非围栏块，只扫围栏会漏）。
COMMAND_SPAN_RE = re.compile(r"uv run|\.venv/bin/python|\$[TWPV]\b")

#: 工作区相对字面量的**裸前缀**形态：前一字符是字母/数字/_/$/./-// 时，视为
#: 更长路径的一部分（`$W/voices/…` 合法）；前是空白或引号才是从任何锚点都
#: 拼不上的裸前缀。
WORKSPACE_LITERAL_RE = re.compile(r"(?<![\w$./~-])(?:voices|episodes)/")
#: $T 锚定的命令行：引用了 $T（含 `$T/` 前缀路径）即视为以 skill 根为锚。
T_ANCHORED_RE = re.compile(r"\$T\b")

#: 路径变量定义形态：行首 `X=`（bash 块内赋值；容忍缩进与 = 两侧空格）。
VAR_DEF_RE = re.compile(r"^[ \t]*([TWPV])[ \t]*=", re.MULTILINE)

#: Markdown 链接目标；非 scheme / 纯锚点的都按 skill 仓内相对路径校验。
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
EXTERNAL_LINK_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|#)")


def scanned_docs() -> list[Path]:
    """受检面：PIPELINE.md（变量 SSOT）+ 根 RSI.md + 建模手册 + 全部阶段文档 + SKILL.md。"""
    return [
        p
        for p in (
            PIPELINE_MD,
            SKILL_MD,
            RSI_MD,
            PLAYBOOK_MD,
            *sorted(REFERENCES.glob(STAGE_SPECS)),
        )
        if p.is_file()
    ]


def relative_parts(p: Path, root: Path | None = None) -> tuple[str, ...]:
    """p 相对 skill 根（或给定 root）的路径分量：目录跳过判定的唯一口径（I-107）。

    绝对路径的分量里混着 clone 自己所在的位置：clone 落在 `.temp/` 下时，按
    绝对分量判「在跳过目录里」对每个文件都成立，全仓扫描零文件而放绿。"""
    return p.relative_to(skill_root() if root is None else root).parts


def command_lines(text: str) -> list[tuple[int, str]]:
    """→ [(行号, 命令文本)]：围栏块内行（反斜杠续行并成一条）+ 行内命令跨。

    续行拼接承自旧版判据：`--ref voices/x.wav` 这类尾巴常被换行切开，按单行
    判定会漏混锚；拼接后按整条命令检查，行号锚定首行。
    """
    lines = text.split("\n")
    out: list[tuple[int, str]] = []
    inside = False
    i = 0
    while i < len(lines):
        first = i + 1
        line = lines[i]
        if FENCE_RE.match(line):
            inside = not inside
            i += 1
            continue
        if inside:
            joined = line
            while (
                joined.rstrip().endswith("\\")
                and i + 1 < len(lines)
                and not FENCE_RE.match(lines[i + 1])
            ):
                i += 1
                joined = joined.rstrip().rstrip("\\") + " " + lines[i]
            out.append((first, joined))
        else:
            for m in INLINE_CODE_RE.finditer(line):
                if COMMAND_SPAN_RE.search(m.group(1)):
                    out.append((first, m.group(1)))
        i += 1
    return out


def prose_links(text: str) -> list[tuple[int, str]]:
    """→ [(行号, 链接目标)]：围栏块**外**的 Markdown 链接（块内是示例非链接）。"""
    out: list[tuple[int, str]] = []
    inside = False
    for i, line in enumerate(text.split("\n"), 1):
        if FENCE_RE.match(line):
            inside = not inside
            continue
        if not inside:
            out += [(i, m.group(1)) for m in MD_LINK_RE.finditer(line)]
    return out


def test_fences_are_balanced():
    """悬空围栏会把正文困进代码块、吞掉后续命令行——本仓系有过同类事故
    （Perceives 切片相位错位）；它同时会腐蚀本文件的两类提取器。"""
    for p in scanned_docs():
        n = sum(
            1
            for line in p.read_text(encoding="utf-8").split("\n")
            if FENCE_RE.match(line)
        )
        assert n % 2 == 0, f"{p.name}: 围栏数 {n} 为奇数（悬空围栏）"


def test_path_variables_defined_exactly_once_in_pipeline_md():
    """判据 1（SSOT 正向）：$T/$W/$P/$V 在 references/PIPELINE.md 各定义恰好一次。

    「机制在哪、内容在哪」两个事实只在 PIPELINE.md 落一次，其余文档全部引用；
    重复定义意味着搬迁/改名时要同步 N 处——上次迁移正是靠 N 处未同步暴露的。
    """
    pipeline_md = PIPELINE_MD.read_text(encoding="utf-8")
    defined = [m.group(1) for m in VAR_DEF_RE.finditer(pipeline_md)]
    for var in "TWPV":
        n = defined.count(var)
        assert n == 1, (
            f"references/PIPELINE.md 里 `${var}=` 定义出现 {n} 次（应恰好 1 次）——"
            "路径变量约定是文档 SSOT，缺失请补定义，重复请去重"
        )


def test_only_pipeline_md_defines_path_variables():
    """判据 1（SSOT 反向）：skills 与 SKILL.md 只引用不定义。"""
    for p in scanned_docs():
        if p == PIPELINE_MD:
            continue
        hits = [m.group(1) for m in VAR_DEF_RE.finditer(p.read_text(encoding="utf-8"))]
        assert not hits, (
            f"{p.name}: 自行定义路径变量 {hits} —— 定义 SSOT 在"
            " references/PIPELINE.md，消费者只引用"
        )


def test_t_anchored_commands_carry_no_workspace_literals():
    """判据 2b（混锚禁令·反向）：$T 锚定的命令不得带工作区相对字面量。

    $T 是 skill 根（机制），voices/、episodes/ 是工作区根相对（内容）——组合
    出的路径在任何安装位置都不成立；样本/分集路径一律 $V/$P/$W。裸前缀判定
    放行 `$W/voices/…` 这类作为 $W 路径组成部分的写法。
    """
    offenders: list[str] = []
    for p in scanned_docs():
        for lineno, cmd in command_lines(p.read_text(encoding="utf-8")):
            if not T_ANCHORED_RE.search(cmd):
                continue
            for m in WORKSPACE_LITERAL_RE.finditer(cmd):
                offenders.append(f"{p.name}:{lineno}  `{m.group(0)}…` ← {cmd.strip()}")
    assert not offenders, (
        "$T 锚定的命令混入工作区相对字面量（样本/分集路径改用 $V/$P/$W）：\n  "
        + "\n  ".join(offenders)
    )


def test_relative_links_resolve():
    """判据 3：散文相对链接必须落到 skill 仓内真实文件（可跳转性）。"""
    offenders: list[str] = []
    for p in scanned_docs():
        for lineno, target in prose_links(p.read_text(encoding="utf-8")):
            if EXTERNAL_LINK_RE.match(target):
                continue
            rel = target.split("#", 1)[0]
            if rel and not (p.parent / rel).exists():
                offenders.append(f"{p.name}:{lineno}  {target}")
    assert not offenders, (
        "相对链接目标不存在（skill 内链接须可跳转）：\n  " + "\n  ".join(offenders)
    )


def test_rsi_protocol_anchors_pinned():
    """判据 3b：RSI.md 指向统一协议的锚点集合钉死（防跨仓静默漂移）。

    统一协议（ThreeFish-AI/rsi 的 references/protocol.md）章节标题若在其仓内
    评审中改名/重排，本仓 RSI.md 的 blob 链接锚点即失效——外链 liveness 仓内
    不可执法（test_relative_links_resolve 豁免外链），本测试把当前引用的锚点
    字面量钉成显式集合：锚点增删改写须同步改 expected，让「上游改标题、
    下游无声烂链」从静默漂移变成显式红灯。
    """
    expected = {
        "#3-旁路捕获",
        "#4-派发与编排",
        "#5-核验门禁",
        "#7-确认与提交",
        "#9-失败出路",
        "#10-降级矩阵",
        "#附录a-vibe-video-旧门禁映射",
    }
    anchors = {
        "#" + target.rsplit("#", 1)[1]
        for _, target in prose_links(RSI_MD.read_text(encoding="utf-8"))
        if "ThreeFish-AI/rsi/blob/main/references/protocol.md" in target
        and "#" in target
    }
    missing = expected - anchors
    extra = anchors - expected
    assert not missing and not extra, (
        "RSI.md 统一协议锚点集合与钉子不一致：\n"
        f"  缺失 {sorted(missing)}——上游标题已改（去 rsi 仓核对新 slug 并同步本测试），或本仓误删指针\n"
        f"  多出 {sorted(extra)}——新增/改写锚点须同步登记本测试 expected"
    )


def test_machine_checks_pinned():
    """判据 3c：pytest 命令仓内两处逐字一致（RSI.md §四可执行形态 ↔
    pyproject.toml 顶部注释折行快照；第三份住 rsi 仓适配档案 machine_checks，
    跨仓不执法）。增删 --with 依赖须同步两处——依赖漂移原本要到 pytest
    收集期才大声报错，本测试把它提前到文本层并拦住单侧漂移。
    """
    rsi_text = RSI_MD.read_text(encoding="utf-8")
    m = re.search(r"^uv run --no-project .*pytest tests -q$", rsi_text, re.MULTILINE)
    assert m, "RSI.md §四 缺 pytest 命令行（可执行形态 SSOT）"
    pyproject = (skill_root() / "pyproject.toml").read_text(encoding="utf-8")
    comments = " ".join(
        ln.lstrip("#").rstrip("\\").strip()
        for ln in pyproject.split("\n")
        if ln.startswith("#")
    )
    assert " ".join(m.group(0).split()) in " ".join(comments.split()), (
        "RSI.md §四 pytest 命令与 pyproject.toml 顶部注释不一致——"
        "两处须同步增删 --with 依赖（折行差异可容忍，token 序列不可）"
    )


#: RSI.md 第九节的「执法：」段（以全角右括号收尾）与段内三类指名：反引号测试名、
#: 反引号测试文件名、tests/ 文件链接。反引号须紧贴 test_，路径式指名不中。
_ENFORCEMENT_RE = re.compile(r"执法：([^）\n]*)）")
_ENFORCED_TEST_RE = re.compile(r"`(test_\w+)`")
_ENFORCED_FILE_RE = re.compile(r"`(test_\w+\.py)`")
_LINKED_TEST_FILE_RE = re.compile(r"\]\((tests/[^)#\s]+\.py)\)")


@functools.cache
def _test_defs(f: Path) -> frozenset[str]:
    """模块级与类内的函数名；函数体内的嵌套 def 不是测试，不算。"""
    if not f.is_file():
        return frozenset()
    names: set[str] = set()
    stack = list(ast.parse(f.read_text(encoding="utf-8")).body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.add(node.name)
        elif isinstance(node, ast.ClassDef):
            stack += node.body
    return frozenset(names)


def test_rsi_enforcement_pointers_resolve():
    """判据 3d：RSI.md 第九节「执法：」段点名的测试须真实存在（I-099）。

    test_relative_links_resolve 只验 `](tests/x.py)` 文件链接，反引号里的测试名
    改名或删除后索引会静默失效。段内带 tests/ 文件链接时，名字须落在所链文件
    之一（防同名测试住在别的文件里误判为绿）；不带链接时在 tests/ 下任一
    test_*.py 里找。跳过面：反引号里不以 test_ 开头的名字（如 `__module__`）、
    路径式他仓文件（住 vibe-tts 的 `tests/test_digest.py`）；反引号里的整个
    测试文件名（如 `test_docs_paths.py`）只验文件存在。
    """
    lines = RSI_MD.read_text(encoding="utf-8").split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## 九、")), None)
    assert start is not None, "RSI.md 缺第九节标题（`## 九、`），本门不得空转"
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    root = skill_root()
    test_files = [
        p
        for p in sorted((root / "tests").rglob("test_*.py"))
        if "fixtures" not in relative_parts(p)
    ]
    checked, offenders = 0, []
    for i in range(start + 1, end):
        for seg in _ENFORCEMENT_RE.findall(lines[i]):
            linked = [RSI_MD.parent / rel for rel in _LINKED_TEST_FILE_RE.findall(seg)]
            scope = linked or test_files
            where = "、".join(str(_rel(p)) for p in linked) or "tests/ 下任一 test_*.py"
            for name in _ENFORCED_TEST_RE.findall(seg):
                checked += 1
                if not any(name in _test_defs(p) for p in scope):
                    offenders.append(f"RSI.md:{i + 1}  `{name}` → 期望定义在 {where}")
            for fname in _ENFORCED_FILE_RE.findall(seg):
                if not any(p.name == fname for p in test_files):
                    offenders.append(f"RSI.md:{i + 1}  `{fname}` → tests/ 下无此文件")
    assert checked, "第九节未解析到任何执法测试名（正则失配？本门不得空转）"
    assert not offenders, "RSI.md 执法指针点名的测试不存在：\n  " + "\n  ".join(
        offenders
    )


# ---- 用户可见文案 ↔ 工具面一致性（I-005 / I-006）----
#
# 门的报错指引与脚手架的「下一步」提示是用户照做的命令——它们与机制面漂移时，
# 使用者先在错误路径上找工具。两类实测漂移：指引点名的脚本根本不存在
# （I-006：scripts/archify_types.py），以及提示教人加一个会弄坏安装的参数
# （I-005：--ignore-workspace，ISSUE-175 后已作废但 scaffold 结尾仍在打印）。

SCRIPTS = skill_root() / "scripts"
TEMPLATES = skill_root() / "assets"
_TEMPLATE_TEXT = {".md", ".tmpl", ".toml", ".txt", ".py", ".yaml", ".ts", ".tsx"}
#: `scripts/xxx.py` 指名（注释与字符串都算——都是给人看的指引）。前缀不限：
#: `$T/scripts/x.py` 是文案里的主流写法，排除 `/` 前缀会漏掉绝大多数。
_SCRIPT_REF_RE = re.compile(r"(?<!\w)scripts/([a-z_][a-z0-9_]*\.py)")
#: 把 `--ignore-workspace` 当命令参数给出的形态；`[\s#]` 跨过换行与注释续行符
#: （skeleton.toml 注释曾把这条命令断在两行，逐行扫描因此漏检）。
_IGNORE_WS_CMD_RE = re.compile(r"pnpm install[\s#]+--ignore-workspace")
#: 同一 flag 的 .npmrc 配置形态：pnpm ≥11 不从 .npmrc 读它（实测 11.25.0 / 12.2.1
#: `pnpm config get ignore-workspace` 恒 undefined），写了只会误导隔离机制的归属。
_IGNORE_WS_NPMRC_RE = re.compile(r"^\s*ignore-workspace\s*=", re.M)


#: Remotion 工具经 npx 调用（08 规格：一律 ./node_modules/.bin/ 直调，防 workspace 污染）。
_NPX_TOOL_RE = re.compile(r"\bnpx\s+(?:tsc|remotion)\b")
#: 已不存在的旧布局路径（I-009 起 pipeline/ 目录整体移除，任何指回都是死路径；
#: docs/quickstart 已迁 assets/）；前一字符不许是词字符或 -，但**不排除 /**
#: （`$T/…` 命令与本仓 blob 外链都以 / 起头），只放过上游
#: apps/negentropy-influence/pipeline/… 的历史外链。另拦省略 pipeline/ 前缀的
#: `templates/<子目录>` 与 `skills/NN` 简写（脚本注释的惯用写法）。
_LEGACY_PATH_RE = re.compile(
    r"(?<![\w-])(?<!negentropy-influence/)"
    r"(?:pipeline/[A-Za-z0-9_.-]+|docs/quickstart)"
    r"|(?<![\w-])(?<!pipeline/)(?:templates/(?:video-skeleton|workspace)|skills/\d\d)"
)


def _rel(f: Path) -> Path:
    root = skill_root()
    return f.relative_to(root) if f.is_relative_to(root) else f


def user_facing_files() -> list[Path]:
    """用户照做的文案面：机制脚本（门报错 / 脚手架提示）、规格与门面文档、模板
    （含注释——scaffold 原样复制，新集作者会读）。"""
    templates = sorted(
        p
        for p in TEMPLATES.rglob("*")
        if p.is_file()
        and p.suffix in _TEMPLATE_TEXT
        and "node_modules" not in relative_parts(p)
    )
    return (
        sorted(SCRIPTS.glob("*.py"))
        + sorted(REFERENCES.glob(STAGE_SPECS))
        + [PIPELINE_MD, SKILL_MD, RSI_MD, PLAYBOOK_MD]
        + templates
    )


def test_script_references_resolve():
    """文案里点名的 scripts/*.py 必须真实存在（I-006 幽灵脚本回归）。

    分集侧薄包装（build_narration/tts/qa_frames）与 skill 同名，同样落在
    scripts/ 下，故判据统一为「该名在 skill 的 scripts 目录存在」。"""
    have = {p.name for p in SCRIPTS.glob("*.py")}
    missing = []
    for f in user_facing_files():
        for lineno, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for name in _SCRIPT_REF_RE.findall(line):
                if name not in have:
                    missing.append(f"{_rel(f)}:{lineno} → scripts/{name}")
    assert not missing, "点名了不存在的脚本（用户会照着找）：\n  " + "\n  ".join(
        missing
    )


#: 阶段规格指名：`references/NN-name.md`（前缀不限，同 _SCRIPT_REF_RE）。只认带文件名的
#: 完整形态——`references/08 事实条` 这类简写不含文件名，由人读上下文消歧，不在门内。
_SPEC_REF_RE = re.compile(r"(?<![\w-])references/(\d\d-[a-z][a-z0-9-]*\.md)")


def test_spec_references_resolve():
    """文案里点名的 references/NN-*.md 必须真实存在（I-013）。

    插入 ⑤ 成文优化时 05–09 整段顺移为 06–10；旧文件名散落在 frozen 组件注释、
    模板与手册里，现有链接门只查 Markdown 相对链接、查不到注释与散文里的路径，
    漏改一处就是一条照着找不到的死指引。历史台账（issue.md）与 CHANGELOG 刻意
    不在面内：它们记录的是当时的文件名。"""
    have = {p.name for p in REFERENCES.glob("[0-9][0-9]-*.md")}
    missing = []
    for f in current_docs_and_code():
        for lineno, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for name in _SPEC_REF_RE.findall(line):
                if name not in have:
                    missing.append(f"{_rel(f)}:{lineno} → references/{name}")
    assert not missing, "点名了不存在的阶段规格（重编号后漏改？）：\n  " + "\n  ".join(
        missing
    )


@pytest.mark.parametrize(
    ("line", "hit"),
    [
        (
            "见 references/08-remotion-implementation.md。",
            "08-remotion-implementation.md",
        ),
        ("[06](../../references/06-storyboard.md)", "06-storyboard.md"),
        ("$T/references/07-tts-voice.md", "07-tts-voice.md"),
        ("见 references/08 事实条", None),
        ("apps/x/pipeline-references/05-x.md", None),
    ],
)
def test_spec_reference_detector_forms(line, hit):
    """检测器自检：带文件名的完整指名必须命中；不含文件名的简写不命中。"""
    found = _SPEC_REF_RE.findall(line)
    assert (found[0] if found else None) == hit


def test_no_instruction_to_add_ignore_workspace():
    """用户可见文案不得教人加 `--ignore-workspace`（I-005）。

    分集 video/ 已入库 pnpm-workspace.yaml 自锚；pnpm ≥12 加该参数会把工程自身
    workspace 一并忽略 → ERR_PNPM_IGNORED_BUILDS。允许「勿加 / 不要加」式的
    警示说明，只拦把它当命令参数给出的形态（含跨行断开的注释），以及模板
    .npmrc 里的同名死配置。"""
    offenders = []
    for f in user_facing_files():
        text = f.read_text(encoding="utf-8")
        for m in _IGNORE_WS_CMD_RE.finditer(text):
            lineno = text.count("\n", 0, m.start()) + 1
            offenders.append(f"{_rel(f)}:{lineno}")
    for f in sorted(TEMPLATES.rglob(".npmrc")):
        text = f.read_text(encoding="utf-8")
        for m in _IGNORE_WS_NPMRC_RE.finditer(text):
            offenders.append(f"{_rel(f)}:{text.count(chr(10), 0, m.start()) + 1}")
    assert not offenders, "文案仍在教人加 --ignore-workspace：\n  " + "\n  ".join(
        offenders
    )


def current_docs_and_code() -> list[Path]:
    """现行文案面 = 用户照做面 + references/ 全部手册 + 根 README + 知识索引 + mermaid
    图源（首行 `%% source:` 指回文档章节）+ docs/research（设计依据文档，编号对齐后
    `skills/NN` 简写会被误读为同号新规格）。frozen 档不再豁免：0.0.2 起模板即唯一
    事实源（I-009），陈旧注释一律清到现行路径。issue 台账与 CHANGELOG 是历史
    记录，不在面内。"""
    docs = skill_root() / "docs"
    files = {
        *user_facing_files(),
        *REFERENCES.glob("*.md"),
        skill_root() / "README.md",
        docs / ".agents" / "knowledge-map.md",
        *(docs / "diagrams").glob("*/*.mmd"),
        *(docs / "research").glob("*.md"),
    }
    return sorted(files)


def test_no_npx_for_remotion_tools():
    """I-008：SKILL.md 快速通道曾教 `npx tsc --noEmit`，与 08 命令闭环矛盾。"""
    offenders = [
        f"{_rel(f)}:{no}"
        for f in current_docs_and_code()
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
        if _NPX_TOOL_RE.search(line)
    ]
    assert not offenders, "文案教人用 npx 调 tsc/remotion：\n  " + "\n  ".join(
        offenders
    )


@pytest.mark.parametrize(
    ("line", "legacy"),
    [
        ("见 pipeline/skills/06", True),
        ("`$T/pipeline/VOICE-CLONING.md` §3.3", True),
        ("[x](https://github.com/o/vibe-video/blob/main/pipeline/templates/x)", True),
        ("cp $T/docs/quickstart/P0.tsx", True),
        ("[x](../pipeline/stages.toml)", True),
        ("%% source: pipeline/VOICE-CLONING.md — §一", True),
        ("必须与 templates/video-skeleton 一致", True),
        ("skill 只带 templates/workspace/voices/", True),
        ("见 skills/06 清单", True),
        ("apps/negentropy-influence/pipeline/skills/06-x.md", False),
        ("apps/negentropy-influence/pipeline/templates/workspace/x", False),
        ("$T/pipeline/scripts/tts.py", True),
        ("映射见 pipeline/README.md", True),
        ("assets/video-skeleton/skeleton.toml", False),
        ("ln -s <目录> ~/.claude/skills/vibe-video", False),
    ],
)
def test_legacy_path_detector_forms(line, legacy):
    """检测器自检：`/` 起头的 `$T` 命令与本仓 blob 外链、省略 pipeline/ 前缀的
    简写曾被漏检（I-008 复核；I-009 起 pipeline/ 整体入拦）。"""
    assert bool(_LEGACY_PATH_RE.search(line)) is legacy


def test_no_legacy_layout_paths():
    """pipeline/ 布局已整体移除（I-009），现行文案不得再指向它（含简写）。"""
    offenders = [
        f"{_rel(f)}:{no} → {m.group(0)}"
        for f in current_docs_and_code()
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
        for m in _LEGACY_PATH_RE.finditer(line)
    ]
    assert not offenders, "文案仍指向已删除的旧布局路径 pipeline/：\n  " + (
        "\n  ".join(offenders)
    )


#: 指向 PIPELINE.md 具名章节的指针（如 `§五「双语渲染」`、`「环境变量」`）；
#: 窗口不跨句读，免得把同句后文的引号误当节名。
_PIPELINE_SECTION_REF_RE = re.compile(
    r"PIPELINE\.md[^「」，。；\n]{0,12}「([^」\n]+)」"
)


def test_pipeline_section_refs_resolve():
    """具名章节指针须落到 PIPELINE.md 真实标题（I-009 评审：10 规格曾指向不存在的
    「字体可复现性」节——该事实条在 08；链接可达门只验文件，不验节名）。"""
    headings = [
        ln
        for ln in PIPELINE_MD.read_text(encoding="utf-8").splitlines()
        if ln.startswith("#")
    ]
    checked, dangling = 0, []
    for f in current_docs_and_code():
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for m in _PIPELINE_SECTION_REF_RE.finditer(line):
                checked += 1
                if not any(m.group(1) in h for h in headings):
                    dangling.append(f"{_rel(f)}:{no} → 「{m.group(1)}」")
    assert checked, "未扫到任何 PIPELINE.md 具名章节指针（检测器失效？本门不得空转）"
    assert not dangling, "指向 PIPELINE.md 不存在的章节：\n  " + "\n  ".join(dangling)


#: ===== RSI ledger 双层结构执法（AGENTS.md：头部索引表 + 主体详情）=====

LEDGER_MD = skill_root() / "docs" / ".agents" / "issue.md"
#: 索引行五列：ID / 标题 / 状态（三态词汇）/ 完成时间（YYYY-MM-DD 或 —）/ 锚点。
_LEDGER_ROW_RE = re.compile(
    r"^\| (I-\d{3}) \| (.+?) \| (✅ 已完成|🔄 进行中|⏸ 暂不处理)"
    r" \| (\d{4}-\d{2}-\d{2}|—) \| \[详情\]\(#(I-\d{3})\) \|$"
)
#: 详情块头：锚点行 + 标题行（两行一体，`<a id>` 与 `## <ID>：` 逐字对应）。
_LEDGER_BLOCK_RE = re.compile(
    r'^<a id="(I-\d{3})"></a>\n## (I-\d{3})：(.+)$', re.MULTILINE
)


def _ledger_rows() -> list[tuple[int, str, str, str, str, str]]:
    rows = []
    for no, line in enumerate(LEDGER_MD.read_text(encoding="utf-8").splitlines(), 1):
        m = _LEDGER_ROW_RE.match(line)
        if m:
            rows.append((no, *m.groups()))
    return rows


def _ledger_blocks() -> dict[str, tuple[str, str]]:
    text = LEDGER_MD.read_text(encoding="utf-8")
    return {a: (h, t) for a, h, t in _LEDGER_BLOCK_RE.findall(text)}


def test_issue_ledger_structure():
    """AGENTS.md 台账规约：索引行集与详情块集双向一致且升序，标题 SSOT，锚点
    逐字一致，状态三态词汇，完成时间只许 ✅ 行携带——双层结构漂移（只加块
    忘加行、标题两处各写一份、锚点大小写走样、未完成却填日期）由静默变红灯。"""
    rows = _ledger_rows()
    blocks = _ledger_blocks()
    assert rows, "未扫到任何索引行（台账结构门失效或索引表被改写？）"
    assert blocks, '未扫到任何详情块锚点（`<a id="I-xxx"></a>` 缺失？）'

    ids = [r[1] for r in rows]
    assert ids == sorted(ids), "索引行未按 ID 升序"
    assert list(blocks) == sorted(blocks), "详情块未按 ID 升序"
    assert set(ids) == set(blocks), (
        "索引行与详情块集合不一致：\n"
        f"  只在索引表：{sorted(set(ids) - set(blocks))}\n"
        f"  只有详情块：{sorted(set(blocks) - set(ids))}"
    )

    offenders = []
    for no, rid, title, status, date, href in rows:
        if rid != href:
            offenders.append(f"{_rel(LEDGER_MD)}:{no} 锚点 href={href} ≠ 行 ID={rid}")
        anchor_id, block_title = blocks[rid]
        if anchor_id != rid:
            offenders.append(f"{rid} 锚点 id={anchor_id} ≠ 标题 ID={rid}")
        if title != block_title:
            offenders.append(f"{rid} 索引标题与详情标题不一致（SSOT 断裂）")
        if date != "—" and status != "✅ 已完成":
            offenders.append(f"{rid} 状态={status} 不得携带完成时间 {date}")
    assert not offenders, "\n  ".join(offenders)


#: 全仓文本扫描（旧编号门）的跳过目录与文本后缀。跳过判定只看相对扫描根的分量
#: （relative_parts），根内这些目录照旧跳过，语义不变（I-107）。
SCAN_SKIP_DIRS = {".git", ".context", ".venv", "node_modules", ".temp"}
SCAN_TEXT_SUFFIXES = {
    ".md",
    ".py",
    ".toml",
    ".txt",
    ".json",
    ".mmd",
    ".yaml",
    ".yml",
    ".tmpl",
    ".ts",
    ".tsx",
    ".sh",
}
#: 非空转自证用的已知文本文件：都不在任何跳过目录下，必须落在扫描面内。
_ALWAYS_SCANNED = ("SKILL.md", "RSI.md", "tests/test_docs_paths.py")


def scan_text_files(root: Path | None = None) -> list[Path]:
    """root（缺省 skill 根）下后缀在 SCAN_TEXT_SUFFIXES 内、且不在 SCAN_SKIP_DIRS
    目录里的文本文件，按路径排序。接收 root 是为了让回归测试能在临时目录树上跑
    同一套扫描逻辑。"""
    root = skill_root() if root is None else root
    return [
        f
        for f in sorted(root.rglob("*"))
        if not f.is_dir()
        and SCAN_SKIP_DIRS.isdisjoint(relative_parts(f, root))
        and f.suffix in SCAN_TEXT_SUFFIXES
    ]


def test_no_legacy_ledger_ids():
    """编号方案已由旧前缀整体更名 I-xxx（对齐 AGENTS.md）：全仓文本禁旧前缀
    `RSI-` + 三位数字 token——新条目/新文案回用旧编号即红灯。历史 commit/PR
    标题与仓外不在执法面；小写分支名 slug（rsi-018-…）是历史实名不禁。

    非空转自证（I-107）：跳过判定曾按绝对路径分量做，clone 落在 `.temp/` 下时
    每个文件都被跳过、本门零扫描而放绿；先断言扫描面非空且含已知文本文件。"""
    banned = re.compile(r"RSI-\d")
    files = scan_text_files()
    assert files, f"本门空转：扫描到 {len(files)} 个文本文件，扫描根 {skill_root()}"
    scanned = {_rel(f) for f in files}
    missing = [str(rel) for rel in map(Path, _ALWAYS_SCANNED) if rel not in scanned]
    assert not missing, (
        f"本门空转：只扫到 {len(files)} 个文本文件，已知文本文件不在扫描面内 → "
        + "、".join(missing)
        + "（跳过判定只看相对 skill 根的分量，见 relative_parts）"
    )
    offenders = []
    for f in files:
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if banned.search(line):
                offenders.append(f"{_rel(f)}:{no} → {line.strip()[:80]}")
    assert not offenders, "残留旧编号 token（I-xxx 更名遗漏）：\n  " + "\n  ".join(
        offenders
    )


@pytest.mark.parametrize("wrapper", [".temp", "node_modules"])
def test_scan_skip_dirs_judged_relative_to_root(tmp_path, wrapper):
    """回归锚（I-107）：跳过判定只看相对扫描根的分量。树放在
    `tmp_path/<跳过集目录名>/clone` 下（绝对路径里带一个跳过集分量）时，根内的
    a.md 仍须扫到；根内的 .temp/、node_modules/ 照旧跳过，非文本后缀照旧不收。"""
    clone = tmp_path / wrapper / "clone"
    for rel in ("a.md", ".temp/b.md", "node_modules/c.md", "d.css"):
        (clone / rel).parent.mkdir(parents=True, exist_ok=True)
        (clone / rel).write_text("x\n", encoding="utf-8")
    assert [p.name for p in scan_text_files(clone)] == ["a.md"]


# ---- README 前置依赖表行锚（I-139）----


def test_readme_prerequisites_gh_row_pinned():
    """回归锚（I-139）：README 前置依赖表须恰一行以「| （可选）gh |」起头，且该行
    指向需登录信源取证的说法与用法节（references/01-source-extraction.md）。

    gh 仅服务需登录的信源取证（私有仓库的文件、Issue、PR）；此前前置依赖表没有
    该行，照表装依赖的机器缺 `gh` 时私有信源取数无声卡住。行缺失、重复或指针
    漂移（未含 01-source-extraction.md 与「需登录的信源」）一律红灯。
    """
    readme = (skill_root() / "README.md").read_text(encoding="utf-8")
    rows = [
        (no, ln)
        for no, ln in enumerate(readme.split("\n"), 1)
        if ln.startswith("| （可选）gh |")
    ]
    assert len(rows) == 1, (
        f"README 前置依赖表须恰一行以「| （可选）gh |」起头（I-139：gh 是需登录"
        f"信源取数的按需工具链成员，与 uv、pnpm 同类），现 {len(rows)} 行"
    )
    no, line = rows[0]
    for token in ("references/01-source-extraction.md", "需登录的信源"):
        assert token in line, (
            f"README:{no} 的 gh 行缺「{token}」：用法与边界指针漂移，"
            "须指向 references/01-source-extraction.md「需登录的信源」节（I-139）"
        )
