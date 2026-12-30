#!/usr/bin/env python3
"""系列一致性校验——series.json（发布顺序 SSOT）的机械化执法。

此前顺序只活在散文与 React 常量里（EP3 的 SeriesThree 数组说「第一集=AI 如何
自己变强」而意图已变），且反串线 lint 无法只用 grep 实现：EP1 的 p1-25a 会命中
自己的片名「上线之后」——正确排除自身标题必须知道标题属于哪个工程，也就是
必须有清单。本脚本按价值降序执行六条规则：

  1. 口播反串线：任一集 narration.md 的口播行、或**组件口播字面量容器**
     （scenes/ 与 components/ 的 `const NARRATION|SUBS = …;` 块内字符串
     字面量——系列片头口播是独立音轨资产、不入 narration.md，上游 ISSUE-208
     「本系列」漏网实证）出现**他集标题**或顺序词（上一集/上期/第N集/前两集/
     本系列…）即 FAIL；自身标题排除（组件按宿主集路径段识别）；「下期」白名单
     （顺序无关收尾语）
  2. 多标题顺序：同一文件出现**同系列** ≥2 集标题时，首现顺序必须等于清单
     episode 顺序 —— 一条规则覆盖 SeriesThree 数组、storyboard、README、
     planning、知识索引
  3. 序号↔标题绑定：`第N集` 附近的标题必须与该标题自身的 episode 匹配
  4. 清单完整性：每个系列内 episode 连续无重、slug 全局唯一、路径存在、
     accents 色值在该集 theme.ts 中存在、系列内不撞色、且对该集 theme bg
     对比度 ≥4.5:1（WCAG 概念色可达性，与 qa_frames --check-theme 同算法
     同基准同阈值——登记即拦，不再等 QA 末端才发现，I-086）；**反向登记**——
     episodes/ 下未登记目录分级执法（narration.md 已落盘即 FAIL，见
     rule_manifest_integrity 的死锁注释）
  5. 相对链接死链：受检文件集内的 `](./x.md)` / `](../x)` 目标必须存在
    （抓 video-package 类残留并防复发）；.md 另扫**裸相对目标**（无 scheme、
    不以 `#`/`/` 开头——negentropy #1220 分集两级化后 287 条裸链接实证该形态
    漏检；.ts/.tsx 不放宽，`cells[i](row)` 调用形状与裸链接同形），匹配前剥
    围栏块与 code span（示例链接不是真链接）；git 工作区下目标留盘但未跟踪/
    被忽略只 WARN（作者本地全绿、净 clone 即死链的假绿信号，稳定后转 FAIL）
  6. 可渲染性：storyboard 已定稿的集，video/src/scenes/*.tsx 非空，且
     Main.tsx 的 SCENE_COMPONENTS 注册表与场景文件双向对齐——注册→文件
     是 FAIL 方向（注册了却渲染不出来，build 必炸），文件→注册只 WARN
     （未注册的可能是被其他场景 import 的合法辅助组件）
  7. 去站点化：观众可见层（narration.md 口播行+画面备注 / storyboard.md /
     scenes/*.tsx 字符串）不得出现课程站点标识（课程/站点/learn.shareai/
     Learn Claude Code/shareAI/章号 s01–s20）。归档期豁免：`{slug}-archive-*`
     的 research/ 台账与 source-map/ 不在受检文件集（内部取证保留具名归属）。
     背景：系列更名《Claude Code Harness Engineering》（2026-08-23）时定位
     从「介绍开源课程」转为「拆解 harness 工程」——站点只作组织骨架，观众
     不得感知其存在。改写示例：「课程作者拆解过源码，他说…」→「有人拆解过它的
     源码，他说…」（三级证据归属保留、不点名）。
     署源豁免（I-080，2026-10-29 用户审批）：归属义务上移到首尾两个**既定署源位**
     （片头署源角标 + 片尾署源句，说明源信息来自 Learn Claude Code），其余观众
     层保持零信源痕迹。豁免是白名单制而非按位开关：允许站点标识的口播句 id
     （narration_ids）与场景组件文件 stem（scene_stems）双键显式登记进工作区
     vibe-video.toml 的 `[check_series.source_credit."<slug>"]`，豁免面且仅覆盖
     四处——登记句的口播行、该句所属 beat 的画面备注块、storyboard 中含登记
     句 id 的表格行、具名场景文件全文；未登记位置仍全量执法。配置引用不存在的
     slug / 句 id / 场景 stem 直接 FAIL（防 typo 静默空转，见
     _validate_source_credit）。
  8. 下期卡同步：配了「系列身份卡 + 下期预告卡」收尾装置的系列（见
     NEXT_CARD_SERIES_IDS），P6 场景文本必须含本集标题与下集标题的主段
     ——硬编码标题在系列更名/改题时会静默变陈旧，此处在提交前拦住。

多系列语义（2026-08 起 series.json 顶层为 seriesList[]）：
  - 规则 1 **跨系列全局生效**——不同系列各自独立成片，口播互不引用，故「他集」
    范围取全部系列的全部集，只按 slug 排除自身。
  - 规则 2/3/4 **按系列内判定**——两个系列的发布顺序互相无关，同一文件（知识
    索引 / CHANGELOG / series.md）同时提及多个系列属正常形态；episode 的
    `1..N` 连续性也只在系列内成立。撞色同理：色相错开是系列内视觉契约
    （references/08「与已用色撞车」登记表按系列维护），**跨系列撞色是接受态**
    ——实测真树 #4A9EFF（self-evolution）与 #4ADE80（claude-code 系）同处
    蓝/绿邻域；expand 的二维平行列表天然按系列分组，跨系列互不可见。

用法（自工作区内任意目录）：
  uv run --no-project <skill>/scripts/check_series.py                  # 查全部
  uv run --no-project <skill>/scripts/check_series.py --project $P     # 只查这一集
退出码：0 = 一致；1 = 有 FAIL。挂牌 pre-commit 后自动覆盖工作区相关提交。

`--project` 只收窄「查谁」，不收窄「拿什么比」：他集标题、系列配色、下集标题照样
从整份清单取。别的集、工作区根文档与未登记目录的毛病不报，交付整个系列前照旧查全部。

受检范围按根拆分（见 COVERED_GLOBS / PROJECT_GLOBS）：工作区侧
用相对 glob，故本脚本内不出现任何「工作区在宿主仓库中的位置」字面量。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

# 句行文法只保留一份（I-118）：借 build_narration.LINE_RE 的 pattern，再加本文件两种
# 消费方式（finditer 跨行 / match 单行）都需要的 re.M。导入方向与 check_script 同向
# （check_* → build_narration，后者只在函数域用到 paths，无环）。
from build_narration import LINE_RE

# 同目录模块：作为脚本运行时脚本目录即 sys.path[0]，无需注入
import config
from paths import PROJECT, WORKSPACE, registered_episode

# WCAG 对比度执法三件（令牌正则 / 比值算法 / 阈值）复用 qa_frames 既有实现
# ——单一事实源，防本脚本另拷一套算法后两门漂移（qa_frames 顶层零重依赖，
# --check-theme 本就零依赖设计，import 实测 <0.1s）
from qa_frames import CONTRAST_MIN, theme_colors, theme_path, wcag_ratio

SERIES_JSON = WORKSPACE / "series.json"
WORKSPACE_TOML = WORKSPACE / "vibe-video.toml"


def _cfg_list(section_key: str) -> tuple[str, ...]:
    """读工作区 vibe-video.toml 的字符串列表键；文件/键缺失 = 空元组（新工作区默认态）。

    课程站匿名化与下期卡规则是**内容策略**而非机制：系列 id 集随内容走，
    留在工作区配置里，skill 不携带任何具体系列的身份。"""
    if not WORKSPACE_TOML.is_file():
        return ()
    import tomllib

    data = tomllib.loads(WORKSPACE_TOML.read_text(encoding="utf-8"))
    sec = data.get("check_series", {})
    return tuple(sec.get(section_key, ()))


def _cfg_source_credit() -> object:
    """读工作区 vibe-video.toml 的 `[check_series.source_credit."<slug>"]` 嵌套表。

    返回 toml 解析出的**原始值**（形态校验不在此做——加载期拿不到 msgs 输出面，
    坏形态由 _validate_source_credit 响亮 FAIL，绝不静默忽略）。文件/键缺失 =
    None（未声明署源位 = 全量执法，与 2026-08 匿名化决策的原始行为逐字一致）。

    与 _cfg_list 同一「内容策略住工作区配置」先例：署源位是审批出来的内容决策，
    skill 不携带任何具体系列/分集的署源身份。"""
    if not WORKSPACE_TOML.is_file():
        return None
    import tomllib

    data = tomllib.loads(WORKSPACE_TOML.read_text(encoding="utf-8"))
    sec = data.get("check_series", {})
    if not isinstance(sec, dict):
        return None
    return sec.get("source_credit")


#: 顺序词。白名单：「下期」顺序无关收尾语；「前两集」从终集视角恒真（相对表述，改序仍成立）
ORDINAL_WORDS = re.compile(
    r"上一集|上集|上期|下一集|下集|第[一二三四五六七八九十]集|前一集|本系列"
)
#: en 译稿（narration.en.md）的顺序词。白名单：`next time` / `see you next time`
#: 收尾语——与 zh「下期」同一先例（顺序无关的告别语，改序仍成立），故只收
#: next episode 而不收裸 next；大小写不敏感（英文句首大写是常态）。词边界防子串
#: 误命中；`this series of …`（「这一连串」）是惯用法而非系列指代，放行。RL 语境
#: 的 next episode 同样命中——宁严勿漏，改写措辞（如 a new episode）。
EN_ORDINAL_WORDS = re.compile(
    r"\b(?:previous|next|last) episode\b|\bepisode \d+\b|\bthis series\b(?!\s+of\b)",
    re.I,
)
#: 规则 1 组件口播字面量容器（I-050）：片头/预告等组件的口播是独立音轨资产，
#: 设计上不入 narration.md——只扫 narration.md 时组件字面量即执法盲区（上游
#: ISSUE-208：「本系列」在 series-intro.tsx NARRATION 漏网，人工核对才发现、
#: 重配音收口）。容器名 NARRATION/SUBS 硬编码为机制契约（组件口播面的命名
#: 约定，见 references/SERIES-INTRO.md §五），不进 toml——与 course_series_ids
#: 的内容策略分置。视觉层（场景内联 `ep: '第一集'` 进度卡等）结构性不进门：
#: 序号活在视觉层是既定不变量，全量扫观众层文本会误伤合法进度卡、逼出逃逸口
#: （常假报的门等于被关掉的门）。
SPOKEN_CONTAINER_GLOBS = (
    "episodes/*/video/src/scenes/*.tsx",
    "episodes/*/video/src/components/*.tsx",
    # 一级系列子文件夹档（I-081）：episodes/<组>/<集目录>，series.json path 登记；
    # 双档枚举而非 `**` 的比选见 AUDIENCE_GLOBS 注
    "episodes/*/*/video/src/scenes/*.tsx",
    "episodes/*/*/video/src/components/*.tsx",
)
#: 容器 = `const NARRATION|SUBS[_XX][: 类型] = …`，体到「分号」或「下一条声明起点」
#: 或文件尾为止；体内按词法单元逐项吞（字符串 / 注释 / 其余字符），故串内与注释内
#: 的分号不截断、无分号写法不越界吞后文视觉层。`_XX` 是两位大写语种码（en 口播
#: 用 NARRATION_EN / SUBS_EN）。**已知残余的唯一声明处**（近似口径，TSX 正则本质
#: 近似的仓内既定声明，同 check_scenes 家族；issue.md / SERIES-INTRO 只留指针）：
#: ① 反引号模板串不扫；② 无分号写法仅当后继行以声明关键字（_DECL）开头才终止；
#: ③ 顺序词按单个字面量判，不跨字面量拼接（他集标题则按拼接串判）；④ 类型注解
#: 内含 `=` / `;` 的复杂类型不扫。
_STR = r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\""
_DECL = r"(?:export|const|let|var|function|import|type|interface|class)"
SPOKEN_CONTAINER_RE = re.compile(
    r"\bconst\s+(?P<name>(?:NARRATION|SUBS)(?:_[A-Z]{2})?)\s*(?::[^=;]*)?=\s*"
    rf"(?P<body>(?:{_STR}|//[^\n]*|/\*.*?\*/|(?!\n[ \t]*{_DECL}\b)[^;'\"/]|/(?![/*]))*)"
    rf"(?:;|(?=\n[ \t]*{_DECL}\b)|\Z)",
    re.DOTALL,
)
#: 容器体内的词法单元：注释（跳过）/ 单引号串 / 双引号串。
SPOKEN_TOKEN_RE = re.compile(
    r"(?P<cmt>//[^\n]*|/\*.*?\*/)|'(?P<s>(?:[^'\\\n]|\\.)*)'|\"(?P<d>(?:[^\"\\\n]|\\.)*)\"",
    re.DOTALL,
)
SPOKEN_LINE_RE = re.compile(LINE_RE.pattern, re.M)
REL_LINK_RE = re.compile(r"\]\((\.{1,2}/[^)#?]+)\)")
#: 规则 5 的 .md 专属裸相对目标（I-089）：`./`/`../` 前缀形态仍由 REL_LINK_RE
#: 承担（负向环视排除防双报），此处只补无前缀的裸目标——negentropy #1220 分集
#: 两级化迁移后的 287 条裸链接全数从前缀正则眼下漏过，净 clone 即死链。字符类
#: 刻意排除空白与 `<>`（CommonMark 含空格目标须尖括号包裹，那是另一形态）。
#: .ts/.tsx 不放宽：`cells[i](row)` 调用形状与裸链接同形，一概放宽即假报。
BARE_LINK_RE = re.compile(r"\]\((?!\.{1,2}/)([^)#?<>\s]+)\)")
#: 裸目标的外部形态（`https:`/`mailto:` 类 scheme、纯锚点 `#x`、站绝对 `/x`）
#: ——磁盘存在性无从判定，不属规则 5 辖域，匹配后滤除。
EXTERNAL_LINK_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:|^[#/]")
#: 规则 5 的 .md 匹配面前处理用：围栏开栏/闭栏行（行首 ≤3 空格 + ≥3 个
#: 反引号或波浪线）与行内 code span（≥1 反引号包夹非反引号内容、不跨行
#: ——CommonMark 跨空行反引号不构成 code span，其间真链接保守受检）。
MD_FENCE_RE = re.compile(r"^ {0,3}(?P<fence>`{3,}|~{3,})")
MD_CODE_SPAN_RE = re.compile(r"`+[^`\n]*`+")
EP_NUM = re.compile(r"第([一二三四五六七八九十])集")

#: 规则 7 · 课程站点标识（观众可见层禁词）。`课程/站点` 单独成词太宽——
#: 「教程/网站」一类常用词不受牵连。章号不用 `\b` 锚：CJK 汉字在 re 里属
#: `\w`，中文最常见的无空格贴邻写法（「对应s01」）前后都是汉字、不构成
#: 边界，恰好逃过执法——改用 ASCII 侧环视：两侧只要不是 ASCII 字母数字
#: 下划线就算命中（「对应s01」「s01-readme」✓；`s01e02`/`as01` 仍排除，
#: `s01_agent_loop` 目录名与原 `\b` 行为一致地排除），且只认 20 章真实编号。
#: 「站点」按系列豁免：self-evolution 系（论文型）用它指论文的**配套网站**
#: （「官方工程站点统计」「配套站点 data/papers.json」）——与课程站点无关，
#: 执法进去是纯假报。课程系指站点一律用「课程」或显式 URL，语义不重叠。
SITE_MARKER_RE = re.compile(
    r"learn\.shareai|Learn Claude Code|shareAI"
    r"|课程"
    r"|(?<![A-Za-z0-9_])s(?:0[1-9]|1[0-9]|20)(?![A-Za-z0-9_])"
)
COURSE_SERIES_IDS = frozenset(_cfg_list("course_series_ids"))
SITE_WORD_RE = re.compile(r"站点")
#: 规则 8 的适用系列：配了「系列身份卡 + 下期预告卡」统一收尾装置的系列
#: （Harness Engineering 五集）。self-evolution 系是旧版论文型收尾（无身份卡，
#: 只有「下期再见」），对其执法是假报——装置在哪个系列落地，规则就管到哪。
NEXT_CARD_SERIES_IDS = frozenset(_cfg_list("next_card_series_ids"))
#: 规则 7 的受检文件（观众可见层）：口播/分镜/场景组件。research/、
#: source-map/、series.json 属内部取证与元数据——具名归属的署名义务在
#: 仓库层履行，观众层匿名化（系列改造决策 2026-08-23）。
#: 双档枚举（I-081）：第二档覆盖**一级系列子文件夹**（episodes/<组>/<集目录>，
#: series.json 以 path 字段登记）。刻意不用 `episodes/**/…`——pathlib 的 `**`
#: 匹配任意深度：多级嵌套是非目标形态却会隐性获得执法面（口径与设计声明分叉），
#: 且零层误匹配（`episodes/script/…` 的段取会拿到 script 而非集目录）让归因
#: 错乱；枚举双档以模式数翻倍换误匹配面归零。
AUDIENCE_GLOBS = (
    "episodes/*/script/narration.md",
    "episodes/*/*/script/narration.md",
    # en 译稿同属观众可见层（ASCII 站点标识在英文稿更易顺手写出）；文件不存在
    # 时 glob 自然跳过——未声明双语的集是常态，不是漏检
    "episodes/*/script/narration.en.md",
    "episodes/*/*/script/narration.en.md",
    "episodes/*/script/storyboard.md",
    "episodes/*/*/script/storyboard.md",
    "episodes/*/video/src/scenes/*.tsx",
    "episodes/*/*/video/src/scenes/*.tsx",
)
#: 署源豁免位的原始配置（I-080）：`{slug: {narration_ids: [...], scene_stems:
#: [...]}}`。原始值直存（可能是任意 toml 形态），形态与引用健康校验统一在
#: _validate_source_credit 执行——分层理由见 _cfg_source_credit docstring。
SOURCE_CREDIT_RAW = _cfg_source_credit()
#: storyboard 表格行内的句 id token（`p0-01..p0-06` 区间 / 单 id 同形态）：
#: 行内任一 token 命中该集 narration_ids 即整行豁免——storyboard 行是句 id 的
#: 派生面，句已获豁免则其分镜行跟随，与 beat 备注块的跟随语义同构。
CREDIT_ROW_ID_RE = re.compile(r"p\d+-[a-z0-9]+")

CN_NUM = {
    "一": 1,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
}

#: 受检文件集（规则 2/3/5 的扫描范围；.context 等工作区目录不含）。
#: **按根拆分**是刻意的：工作区侧写相对 glob，路径字面量便从本脚本彻底消失
#: —— 于是「误把 `apps/negentropy-influence/**` 写宽成 `apps/**`」这个陷阱
#: 结构性不可能发生（实测宽化会炸出 12 条其他子项目的既存死链假 FAIL）。
COVERED_GLOBS = (
    "**/*.md",
    "**/*.tsx",
    "**/*.ts",
)
#: 宿主仓库（PROJECT）级受检文件：工作区 vibe-video.toml 的
#: `check_series.project_globs` 声明（如 negentropy 工作区的 knowledge-map 与
#: CHANGELOG——它们链接进工作区内容，整目录迁移会一次性打断）。默认空：
#: 独立工作区没有宿主仓库文档层。刻意的空默认而非 `.agent/skills/**` 之类
#: 全收：连带执法宿主仓库其他资产的既存债只会促使有人删掉整条配置。
PROJECT_GLOBS = _cfg_list("project_globs")


def load_series() -> list[dict]:
    """读取 seriesList[]；每个系列必须非空。"""
    if not SERIES_JSON.is_file():
        sys.exit(f"series.json 不存在: {SERIES_JSON}")
    data = json.loads(SERIES_JSON.read_text(encoding="utf-8"))
    series_list = data.get("seriesList", [])
    if not series_list:
        sys.exit("series.json 无 seriesList")
    for s in series_list:
        if not s.get("episodes"):
            sys.exit(f"series.json：系列 {s.get('id')!r} 无 episodes")
    return series_list


def all_episodes(series_list: list[dict]) -> list[dict]:
    """跨系列展平——规则 1/3 需要全局视野。"""
    return [ep for s in series_list for ep in s["episodes"]]


def _picked(ep: dict, only: dict | None) -> bool:
    """这一集查不查：only 是 `--project` 点名的集条目，None = 全查。按 slug 比，
    重复登记的两条都算同一集（规则 4 的重名才报得出来）。"""
    return only is None or ep["slug"] == only["slug"]


def _inside(f: Path, only: dict | None) -> bool:
    """这个文件查不查：点了集就只看该集工程里的。"""
    return only is None or WORKSPACE / only["path"] in f.parents


def covered_files() -> list[Path]:
    out: list[Path] = []
    for base, globs in ((WORKSPACE, COVERED_GLOBS), (PROJECT, PROJECT_GLOBS)):
        for g in globs:
            out.extend(
                p for p in base.glob(g) if p.is_file() and "node_modules" not in p.parts
            )
    return sorted(set(out))


def rule_spoken_interleave(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> None:
    """规则 1：口播反串线（**跨系列全局**——见模块 docstring「多系列语义」）。

    zh 主稿查他集标题 + 顺序词；en 译稿只查英文顺序词——他集标题互查对 en
    暂不可执法（series.json 标题仅 zh，已知边界：英文标题上线时再扩）。"""
    eps = all_episodes(series_list)
    for ep in eps:
        if not _picked(ep, only):
            continue
        others = [e["title"] for e in eps if e["slug"] != ep["slug"]]
        narration = WORKSPACE / ep["path"] / "script" / "narration.md"
        if not narration.is_file():
            msgs.append(f"FAIL 规则1：{ep['slug']} 缺 {narration.relative_to(PROJECT)}")
            continue
        for m in SPOKEN_LINE_RE.finditer(narration.read_text(encoding="utf-8")):
            sid, text = m.group("id"), m.group("text")
            hit_other = [t for t in others if t in text]
            if hit_other:
                msgs.append(
                    f"FAIL 规则1：{ep['slug']} {sid} 口播出现他集标题「{hit_other[0]}」"
                )
            if w := ORDINAL_WORDS.search(text):
                msgs.append(
                    f"FAIL 规则1：{ep['slug']} {sid} 口播出现顺序词「{w.group(0)}」"
                    "——序号只允许存在于视觉层与 series.json"
                )
        # en 译稿：文件缺失静默（未声明双语的集是常态）
        en_md = WORKSPACE / ep["path"] / "script" / "narration.en.md"
        if not en_md.is_file():
            continue
        for m in SPOKEN_LINE_RE.finditer(en_md.read_text(encoding="utf-8")):
            if w := EN_ORDINAL_WORDS.search(m.group("text")):
                msgs.append(
                    f"FAIL 规则1：{ep['slug']} {m.group('id')} en 口播出现顺序词"
                    f"「{w.group(0)}」——序号只允许存在于视觉层与 series.json"
                )


def _spoken_literals(body: str) -> list[str]:
    """容器体内的口播字面量：跳过注释与空串。

    取分组必须用 `is not None`：单引号空串 `''` 落在 group(1)=='' 为假，
    `group(1) or group(2)` 会误取到 None，下游 `t in s` 抛 TypeError。"""
    out: list[str] = []
    for tok in SPOKEN_TOKEN_RE.finditer(body):
        if tok.group("cmt") is not None:
            continue
        s = tok.group("s") if tok.group("s") is not None else tok.group("d")
        if s:
            out.append(s)
    return out


def rule_spoken_component_literals(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> None:
    """规则 1 扩面：组件口播字面量容器（NARRATION/SUBS）——跨系列全局同权。

    片头口播不入 narration.md（独立音轨资产契约，见 references/SERIES-INTRO.md
    §一），narration 扫描对它结构性失明——上游 ISSUE-208 的「本系列」漏网即此
    盲区实证。判据与 narration 扫描同源：zh/en 顺序词过同一 ORDINAL_WORDS /
    EN_ORDINAL_WORDS，他集标题互查按宿主集排除自身（组件文件按路径段识别所属
    集，同规则 2/3 的锚定法）。视觉层字符串（不在 NARRATION/SUBS 容器内）
    结构性不进门：进度卡序数词是「序号活在视觉层」的合法形态，全量扫会误伤
    （self-evolving 系 P6Ending 的 `ep: '第一集'` 进度卡即实测反例）。"""
    eps = all_episodes(series_list)
    all_titles = [e["title"] for e in eps]
    for g in SPOKEN_CONTAINER_GLOBS:
        for f in sorted(WORKSPACE.glob(g)):
            if not _inside(f, only):
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            segs = set(f.parts)
            own = {e["title"] for e in eps if e["path"].split("/")[-1] in segs}
            rel = f.relative_to(PROJECT)
            for m in SPOKEN_CONTAINER_RE.finditer(text):
                name, lits = m.group("name"), _spoken_literals(m.group("body"))
                # 他集标题按拼接串判：`'…：' + '…'` 折行 / SUBS 切窗会把标题切在
                # 两个字面量之间；顺序词 2–4 字无内部标点，仍逐字面量判。
                joined = "".join(lits)
                hit_other = [t for t in all_titles if t in joined and t not in own]
                if hit_other:
                    msgs.append(
                        f"FAIL 规则1：{rel} {name} 口播字面量"
                        f"出现他集标题「{hit_other[0]}」"
                    )
                for s in lits:
                    for pat in (ORDINAL_WORDS, EN_ORDINAL_WORDS):
                        if w := pat.search(s):
                            msgs.append(
                                f"FAIL 规则1：{rel} {name} 口播字面量出现顺序词"
                                f"「{w.group(0)}」——序号只允许存在于视觉层与 series.json"
                            )


def rule_title_order(
    series_list: list[dict], files: list[Path], msgs: list[str]
) -> None:
    """规则 2：同一文件内**同系列**多集标题的首现顺序 == 清单顺序。

    文件位于某集工程内时排除其自集标题——本集文件以自己的片名开篇（H1/组件数组）
    是自然形态，不该被计入顺序。跨系列不比顺序：两个系列发布顺序互相无关，
    知识索引 / CHANGELOG / series.md 同时提及多系列属正常形态。
    """
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        segs = set(f.parts)
        for series in series_list:
            own = next(
                (e for e in series["episodes"] if e["path"].split("/")[-1] in segs),
                None,
            )
            present = [
                (text.find(e["title"]), e["episode"], e["title"])
                for e in series["episodes"]
                if e["title"] in text and e is not own
            ]
            if len(present) >= 2:
                seq = [ep for _, ep, _ in sorted(present)]  # 按文本首现位置排序
                if seq != sorted(seq):
                    msgs.append(
                        f"FAIL 规则2：{f.relative_to(PROJECT)} 中系列 {series['id']} 的多集标题"
                        f"首现顺序为 {[t for _, _, t in sorted(present)]}"
                        f"（episode 序 {seq}），与 series.json 顺序不符"
                    )


def rule_ordinal_binding(
    series_list: list[dict], files: list[Path], msgs: list[str]
) -> None:
    """规则 3：`第N集` 的 ±60 字符窗口内出现的标题必须与该标题自身的序号匹配。

    跨系列无需分组：判据是「标题 → 它自己的 episode」，与标题属于哪个系列无关。
    多系列下各自都有第 1 集，故合法序号集合取并集（`valid_nums`）。
    """
    eps = all_episodes(series_list)
    valid_nums = {e["episode"] for e in eps}
    title_to_ep = {e["title"]: e["episode"] for e in eps}
    for f in files:
        if (
            f.suffix != ".md"
        ):  # 仅散文：TSX 里标签常在标题之后，近邻法必误报（规则2已覆盖数组）
            continue
        segs = set(f.parts)
        own_ep = next(
            (e["episode"] for e in eps if e["path"].split("/")[-1] in segs),
            None,
        )
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for m in EP_NUM.finditer(text):
            if own_ep and CN_NUM.get(m.group(1)) == own_ep:
                continue  # 本集自称序号合法（如 EP3 README 开篇「系列第三集」）
            n = CN_NUM.get(m.group(1), 0)
            if n not in valid_nums:
                continue
            window = text[max(0, m.start() - 60) : m.end() + 60]
            for title, ep in title_to_ep.items():
                if title in window and ep != n:
                    msgs.append(
                        f"FAIL 规则3：{f.relative_to(PROJECT)} 「第{m.group(1)}集」邻域出现第 {ep} 集的标题《{title}》"
                    )


def _hex_rgb(h: str) -> tuple[int, int, int]:
    """'#RRGGBB' → (r, g, b)——qa_frames.check_theme 内嵌 hex_rgb 同式（嵌套
    函数不可导入；此为平凡转换，算法本体 wcag_ratio 仍单源复用）。"""
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def rule_manifest_integrity(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> None:
    """规则 4：清单完整性——episode 连续性按系列内判定，slug 全局唯一。

    撞色只按系列内、且只认**精确同值**（不做色相邻近 WARN）：「色相与已用色
    错开」是 references/08 定义的系列内视觉契约，references/08 的登记表也按系列维护；
    跨系列撞色是接受态（见模块 docstring 多系列语义）。色相邻近则是弹性建议
    ——判据松一分就漏、紧一分就假报（蓝 #4A9EFF 与青 #2DD4BF 本就相邻共存），
    假报一多门就会被关掉（ISSUE-167 防范 3 的教训）。

    accents 对比度预检与撞值门同执法点（I-086）：可达性此前只在 QA 末端
    --check-theme 执法，色值那时已在 series.json/theme.ts/storyboard/planning/
    series.md 五处登记、修复牵连面最大；本规则把执法点前移到登记建档时（挂
    pre-commit 即拦）。算法、阈值与基准（该集 theme.ts 的 bg 令牌）三连同源
    自 qa_frames——不另拷第二套 WCAG 实现，防两门算法漂移。accents 的登记
    语义即概念色，故**不引入** paper*/terminal* 豁免面（I-073 豁免的是全令牌
    扫描对容器/表面绑定色的辖域外误伤；表面绑定色进 accents 属登记语义错误，
    拦下是对的）。theme.ts 存在但未解析出 bg 令牌只 WARN 不 FAIL：真树底座
    恒定（references/08 契约 1）必含 bg，无 bg 是异常/中间态，与「缺
    theme.ts」同走分级执法——硬拦会重造登记期死锁（见下方反向登记注释）。
    """
    seen_slugs: dict[str, str] = {}
    for series in series_list:
        eps = series["episodes"]
        nums = [e["episode"] for e in eps]
        if any(
            n != i and _picked(e, only) for i, (e, n) in enumerate(zip(eps, nums), 1)
        ):
            msgs.append(
                f"FAIL 规则4：系列 {series['id']} 的 episode 序列 {nums} 不连续或有重复"
            )
        #: hex → slug 二维映射：撞色要报「谁与谁」，还要按系列内分组（跨系列豁免）。
        by_hex: dict[str, list[str]] = {}
        for e in eps:
            # slug 是工程目录名，必须全局唯一（否则两系列指向同一工程）
            if e["slug"] in seen_slugs and _picked(e, only):
                msgs.append(
                    f"FAIL 规则4：slug {e['slug']} 在系列 {seen_slugs[e['slug']]} "
                    f"与 {series['id']} 重复"
                )
            seen_slugs[e["slug"]] = series["id"]
            for hexv in e.get("accents", []):
                by_hex.setdefault(hexv, []).append(e["slug"])
            if not _picked(e, only):
                continue  # 没点到的集只登记 slug 与配色，供点到的那集比对
            root = WORKSPACE / e["path"]
            for need in ("README.md", "script/narration.md"):
                if not (root / need).is_file():
                    msgs.append(f"FAIL 规则4：{e['slug']} 缺 {need}")
            try:  # 先认引擎：读不出时只记该集，不让 theme_path 整体退出（第三轮评审 N1）
                config.render_engine(root)
            except ValueError as err:  # 含解析失败（ConfigSyntaxError）与引擎名越界
                msgs.append(
                    f"FAIL 规则4：{e['slug']} 的渲染引擎读不出（{err}），"
                    "跳过本集的主题与 accents 对比度检查"
                )
                continue  # 主题检查是本循环的最后一段
            theme = theme_path(root)  # Remotion 集 theme.ts，HF 集 theme.css
            if theme.is_file():
                src = theme.read_text(encoding="utf-8")
                tokens = theme_colors(theme)
                bg = tokens.get("bg")
                for hexv in e.get("accents", []):
                    if hexv not in src:
                        msgs.append(
                            f"FAIL 规则4：{e['slug']} 的 accents 色值 {hexv} "
                            f"未出现在其 {theme.name}"
                        )
                    #: 概念色可达性预检（I-086）：与撞值门同执法点，见函数 docstring
                    if bg is not None:
                        ratio = wcag_ratio(_hex_rgb(hexv), _hex_rgb(bg))
                        if ratio < CONTRAST_MIN:
                            msgs.append(
                                f"FAIL 规则4：{e['slug']} 的 accents 色值 {hexv} "
                                f"对本集 theme bg {bg} 对比度 {ratio:.2f}:1 "
                                f"< {CONTRAST_MIN}（references/08 契约：概念色须 "
                                "≥4.5:1——提亮该色或换系列空槽色）"
                            )
                if bg is None and e.get("accents"):
                    msgs.append(
                        f"WARN 规则4：{e['slug']} {theme.name} 未解析出 bg 令牌，"
                        "跳过 accents 对比度预检（qa_frames --check-theme "
                        "仍末端执法）"
                    )
            else:
                msgs.append(
                    f"WARN 规则4：{e['slug']} 缺 {theme.name}（工程未初始化？）"
                )
        for hexv, slugs in by_hex.items():
            if len(slugs) > 1 and (only is None or only["slug"] in slugs):
                msgs.append(
                    f"FAIL 规则4：系列内撞色 {hexv} 同时出现在 {' 与 '.join(slugs)}"
                )
        #: 供下一集选色参考（references/08 的「已用色」登记表在此机器化）；
        #: 空系列不刷（无信息量的输出行只会稀释信噪比）。
        if by_hex and any(_picked(e, only) for e in eps):
            msgs.append(
                f"INFO 规则4：{series['id']} 已用色：{' '.join(sorted(by_hex))}"
            )

    # ── 反向登记：episodes/ 下存在、series.json 却没登记的工程目录 ──────────
    # ⚠️ 判据是**分级**的，且分级是承重设计而非折衷：若一概 FAIL，脚手架→登记
    # 的窗口期会被两条门**前后夹死**——scaffold 刻意不写 series.json（登记发布
    # 顺序是内容决策，见 scaffold.py 的「刻意不做的三件事」），此时新目录若是
    # FAIL，那就先登记再写；可一旦登记，规则 4 的 accents 校验立即要求该集
    # theme.ts 已含登记的色值——而 theme 恰恰是脚手架刻意留 TODO 的 seeded 档。
    # 于是「先登记」这条路要求先定色板色值，「先写」这条路要求先登记：死锁。
    # 分级触发把 FAIL 挪到 narration.md 落盘（= 口播定稿，规则 1 的判据已生效，
    # 反串线扫描唯独看不见这集才是真风险），而登记期以 WARN 提示不阻塞。
    episodes_dir = WORKSPACE / "episodes"
    if only is not None or not episodes_dir.is_dir():
        return  # 点到的集必已登记，孤儿都是别的目录

    def _orphan_dirs(root: Path) -> list[Path]:
        """root 下的未登记集目录（I-081 一级系列子文件夹）：含 video/ 或
        script/ 判集目录（scaffold 两件必落其一）；否则视为组目录下探一层
        再判。组目录自身不点名（布局容器而非工程，旧口径会把它当孤儿假报），
        其下的未登记集照常点名——孤儿 FAIL 语义不随布局放宽，防盲区回归。
        判型先于名字判重（I-090）：组目录与已登记 slug 同名（组 ctx 下同名集
        ctx 是合法布局）时，名字判重会把组目录当已登记集跳过、其下未登记新集
        逃过点名——组目录是布局容器，不按名字豁免，一律下钻。"""
        out: list[Path] = []
        for p in sorted(root.iterdir()):
            if not p.is_dir():
                continue
            if (p / "video").is_dir() or (p / "script").is_dir():
                if p.name not in seen_slugs:
                    out.append(p)
            else:
                out.extend(
                    q
                    for q in sorted(p.iterdir())
                    if q.is_dir()
                    and q.name not in seen_slugs
                    and ((q / "video").is_dir() or (q / "script").is_dir())
                )
        return out

    for p in _orphan_dirs(episodes_dir):
        if (p / "script" / "narration.md").is_file():
            msgs.append(
                f"FAIL 规则4：{p.name} 未登记到 series.json"
                "（已有 narration.md —— 规则 1 的反串线扫描看不到它）"
            )
        else:
            msgs.append(
                f"WARN 规则4：{p.name} 未登记到 series.json"
                "（脚手架期；写下 narration.md 后本条转 FAIL）"
            )


def _strip_md_code(text: str) -> str:
    """剥围栏代码块（整段不进匹配面）与行内 code span（置空）——规则 5 专用。

    文档示例里的 `[x](./missing.md)` 渲染层不产链接，对它执法是假报。近似
    口径（保守方向 = 剥不净时该链接继续受检）：缩进代码块（4 空格）不剥；
    闭栏判定从宽（行首 ≥3 个与开栏同字符的围栏符即闭）；code span 不跨行
    ——跨段落孤立反引号间的内容仍受检（跨行 `[^`]*` 会把真链接整段吞出
    扫描面，评审订正）。"""
    kept: list[str] = []
    fence = ""
    for line in text.splitlines(keepends=True):
        m = MD_FENCE_RE.match(line)
        if fence:
            if (
                m
                and m.group("fence")[0] == fence[0]
                and len(m.group("fence")) >= len(fence)
            ):
                fence = ""
            continue
        if m:
            fence = m.group("fence")
            continue
        kept.append(line)
    return MD_CODE_SPAN_RE.sub("", "".join(kept))


def _git_tracked_files() -> set[str] | None:
    """PROJECT 所在 git 仓库的已跟踪文件集（PROJECT 相对 posix 路径）。

    None = 无跟踪态可判，调用侧跳过未入库 WARN（**绝不影响 FAIL 判定**）：
    无 .git（独立工作区）/ git 不可用 / .git 文件指针指向不存在的 gitdir
    （测试 fixture 的 worktree 指针形态）/ 零跟踪文件（git init 后未首提交
    ——此刻全盘未入库是脚手架常态，逐条 WARN 只是噪声）。单次 ls-files 而
    非逐链接查询：大工作区数百链接下 N 次 subprocess 会把门拖成秒级。"""
    if not (PROJECT / ".git").exists():
        return None
    try:
        r = subprocess.run(
            ["git", "-C", str(PROJECT), "ls-files", "-z", "--cached"],
            capture_output=True,
            check=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    tracked = {p for p in r.stdout.decode("utf-8", "surrogateescape").split("\0") if p}
    return tracked or None


def _is_tracked(target: Path, tracked: set[str]) -> bool:
    """目标是否在跟踪集内；仓库外（上溯越出 PROJECT，如 `../../outside.md`）
    恒为未入库——那正是净 clone 必死的形态。子模块内文件在外层 ls-files 只
    登记 gitlink 目录、会读作未入库：本仓 episodes 不用子模块（verify_
    skeleton 同前提），已知边界不另设豁免。

    git 只跟踪文件、不记目录：指向目录的链接看里面有没有入库文件，有就算入库
    （净 clone 会带出这个目录）；空目录、全是未入库文件的目录仍是未入库。"""
    try:
        rel = target.relative_to(PROJECT).as_posix()
    except ValueError:
        return False
    if rel in tracked or not target.is_dir():
        return rel in tracked
    prefix = "" if rel == "." else f"{rel}/"
    return any(p.startswith(prefix) for p in tracked)


def rule_dead_links(files: list[Path], msgs: list[str]) -> None:
    """规则 5：受检文件内的相对链接目标必须存在。

    .md 剥围栏块与 code span 后同时匹配前缀形态（REL_LINK_RE）与裸相对目标
    （BARE_LINK_RE，外部形态后滤）；.ts/.tsx 只认前缀形态。存在性之外，
    git 工作区下目标留盘却未跟踪/被忽略 → WARN：作者本地全绿、净 clone 即
    死链的假绿形态（I-089；稳定后转 FAIL）。"""
    tracked = _git_tracked_files()
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if f.suffix == ".md":
            scan = _strip_md_code(text)
            targets = [m.group(1) for m in REL_LINK_RE.finditer(scan)]
            targets += [
                t
                for t in (m.group(1) for m in BARE_LINK_RE.finditer(scan))
                if not EXTERNAL_LINK_RE.match(t)
            ]
        else:
            targets = [m.group(1) for m in REL_LINK_RE.finditer(text)]
        for t in targets:
            target = (f.parent / t).resolve()
            if not target.exists():
                msgs.append(f"FAIL 规则5：{f.relative_to(PROJECT)} 死链 {t}")
            elif tracked is not None and not _is_tracked(target, tracked):
                msgs.append(
                    f"WARN 规则5：{f.relative_to(PROJECT)} 目标未入库 {t}"
                    "（留盘假绿：净 clone 即死链）"
                )


#: Main.tsx（regioned 档）每集两处可变区域，形状在四集上稳定（verify_skeleton.py
#: 的 SCENE_IMPORT_RE / REGISTRY_ENTRY_RE 同源）：
#:   import {P2Dispatch} from './scenes/P2Dispatch';
#:   P2: P2Dispatch,
SCENE_IMPORT_LINE_RE = re.compile(
    r"import\s*\{(?P<names>[^}]+)\}\s*from\s*['\"](?P<path>\./scenes/[^'\"]+)['\"]"
)
SCENE_REGISTRY_LINE_RE = re.compile(
    r"^\s*(?P<key>P\d+)\s*:\s*(?P<val>\w+)\s*,?\s*$", re.M
)
#: 注册表的对象字面量本体。锚点的坑：`SCENE_COMPONENTS` 与赋值 `=` 之间隔着
#: 泛型注解 `: Record<string, React.FC<{scene: SceneRange}>>`——它**自带两对
#: 花括号**，取「SCENE_COMPONENTS 后第一个 `{`」会落进类型层。注解内没有
#: `=`，故先懒扫到赋值号、再取第一个 `{...}`（条目是 `P0: P0Hook,` 形状的
#: 标识符对，字面量内部无嵌套花括号，`[^{}]*` 即为本体）。
SCENE_REGISTRY_BODY_RE = re.compile(r"SCENE_COMPONENTS[^=]*=\s*(?P<body>\{[^{}]*\})")


def rule_renderability(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> None:
    """规则 6：storyboard 已定稿的集，注册表 ↔ 场景文件双向对齐。

    触发条件是 `script/storyboard.md` **存在**——storyboard 是场景拆解的 SSOT
    （references/06→08 的交接物），它落地之前 scenes/ 留空是合法的脚手架期状态
    （scaffold 刻意不生成 scenes/），此刻执法只会把门变成「一建工程就红」。

    判据方向不对称是刻意的：**注册 → 文件是 FAIL**（注册了却不存在的场景，
    tsc / build 必炸——这是可以在提交前拦住的生产事故）；**文件 → 注册只
    WARN**（未注册进 SCENE_COMPONENTS 的 .tsx 可能是被其他场景 import 的合法
    辅助组件，一概 FAIL 会把那个合法形态误杀成假报）。

    解析必须**失败容忍**：Main.tsx 是 regioned 档（每集两处可变区域的 boilerplate
    文件），本规则不执法它的形状——解析不出注册表本体时跳过该集（零消息），
    绝不基于「没解析到」发 FAIL。判据的适用前提是「读到了注册表」，读不到就
    装作没看见，同 ISSUE-167 防范 3：一个常假报的门等于被关掉的门。
    """
    for ep in all_episodes(series_list):
        root = WORKSPACE / ep["path"]
        if not _picked(ep, only) or not (root / "script" / "storyboard.md").is_file():
            continue
        src_dir = root / "video" / "src"
        scenes_dir = src_dir / "scenes"
        scene_files = sorted(scenes_dir.glob("*.tsx")) if scenes_dir.is_dir() else []
        if not scene_files:
            msgs.append(
                f"FAIL 规则6：{ep['slug']} storyboard 已定稿但 video/src/scenes/ 为空"
                "（场景组件一个未写）"
            )
            continue

        main_path = src_dir / "Main.tsx"
        if not main_path.is_file():
            continue  # Main.tsx 缺失由 verify_skeleton 的 regioned 受门档兜底
        text = main_path.read_text(encoding="utf-8")

        # 组件标识符 → import 语句声明的路径（判定「注册值是否有实体文件」）
        ident_to_path: dict[str, str] = {}
        for m in SCENE_IMPORT_LINE_RE.finditer(text):
            for name in m.group("names").split(","):
                if name.strip():
                    ident_to_path[name.strip()] = m.group("path")

        body = SCENE_REGISTRY_BODY_RE.search(text)
        if body is None:
            continue  # 解析不结论：跳过（见 docstring 的失败容忍原则）
        imported_basenames = {Path(v).stem for v in ident_to_path.values()}
        for m in SCENE_REGISTRY_LINE_RE.finditer(body.group("body")):
            key, ident = m.group("key"), m.group("val")
            # (b) 注册表条目必须有 import 且 import 指向存在的文件
            if ident not in ident_to_path:
                msgs.append(
                    f"FAIL 规则6：{ep['slug']} Main.tsx 注册 {key}: {ident} "
                    "但无对应的 scenes/ import（渲染必炸）"
                )
            elif not (src_dir / f"{ident_to_path[ident]}.tsx").is_file():
                msgs.append(
                    f"FAIL 规则6：{ep['slug']} Main.tsx 注册 {key}: {ident} "
                    f"但 {ident_to_path[ident]}.tsx 不存在"
                )
        # (c) 场景文件未被任何 import 引用 → 只 WARN（可能是场景内部拆出的合法
        # 辅助组件，也可能是写完忘了接线——两种形态人眼一秒可辨，机器不可辨）
        for f in scene_files:
            if f.stem not in imported_basenames:
                msgs.append(
                    f"WARN 规则6：{ep['slug']} {f.stem}.tsx 未注册进 Main.tsx"
                    "（可能是辅助组件，若是请确认）"
                )


#: narration 的 beat 画面备注行（`>` 引用块）。lstrip 容忍缩进（备注行在
#: 真实稿中顶格，但判定不依赖排版细节）。
_NOTE_LINE_RE = re.compile(r"^\s*>")


def _beat_note_lines(lines: list[str], spoken_idx: int) -> set[int]:
    """口播行所属 beat 的画面备注块行号——自该口播行向上回溯。

    回溯只跨两类行：同口播块中更早的口播行（beat = 备注块 + 连续口播行，
    豁免 beat 内任一句都指向同一备注块）、备注块与口播块之间的单个空行。
    备注块本身必须**连续**（`>` 行序列）——文件头部的格式约定 note 被幕标题
    与空行隔在第一个 beat 之外，不会因首句豁免被连带；口播行上方无备注块
    （裸 beat）时自然返回空集。"""
    j = spoken_idx - 1
    while j >= 0 and SPOKEN_LINE_RE.match(lines[j]):
        j -= 1
    if j >= 0 and not lines[j].strip():
        j -= 1
    out: set[int] = set()
    while j >= 0 and _NOTE_LINE_RE.match(lines[j]):
        out.add(j)
        j -= 1
    return out


def _narration_credit_lines(text: str, ids: frozenset[str]) -> set[int]:
    """narration（zh/en 同 id）中获署源豁免的行号集：登记句口播行 + 其 beat 备注。"""
    lines = text.splitlines(keepends=True)
    exempt: set[int] = set()
    for i, line in enumerate(lines):
        m = SPOKEN_LINE_RE.match(line)
        if m and m.group("id") in ids:
            exempt.add(i)
            exempt |= _beat_note_lines(lines, i)
    return exempt


def _storyboard_credit_lines(text: str, ids: frozenset[str]) -> set[int]:
    """storyboard 中获署源豁免的行号集：句 id token 与 narration_ids 有交集的行。"""
    return {
        i
        for i, line in enumerate(text.splitlines(keepends=True))
        if ids.intersection(CREDIT_ROW_ID_RE.findall(line))
    }


def _line_spans(text: str, line_nums: set[int]) -> list[tuple[int, int]]:
    """行号集 → 字符区间集（keepends 累计偏移；豁免判定按 hit 起点落点）。"""
    spans: list[tuple[int, int]] = []
    off = 0
    for i, line in enumerate(text.splitlines(keepends=True)):
        if i in line_nums:
            spans.append((off, off + len(line)))
        off += len(line)
    return spans


def _validate_source_credit(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> dict[str, tuple[frozenset[str], frozenset[str]]]:
    """署源豁免配置的形态与引用健康校验——白名单制的防静默空转门。

    豁免是「删执法」操作，配置 typo 的静默形态恰好是**门变松而无人知晓**
    （句 id 拼错 = 署源句照常 FAIL 制片被堵；slug 拼错 = 豁免整体落空）。
    故引用物必须响亮 FAIL：source_credit 形态、slug 未登记、该集缺
    narration.md（署源位前置条件 = 口播已落盘）、句 id 无对应口播行、
    stem 无对应场景文件（storyboard 已定稿时——未定稿时 scenes/ 留空是
    合法脚手架期，与规则 6 触发条件同构，不校验存在性）。

    校验只发消息不改语义：typo 的 id/stem 天然豁免不到任何行/文件，合法
    条目照常注册——门已因 FAIL 变红，修复后重跑即收敛。"""
    if SOURCE_CREDIT_RAW is None:
        return {}
    if not isinstance(SOURCE_CREDIT_RAW, dict):
        msgs.append(
            "FAIL 规则7：check_series.source_credit 须为表"
            f'（[check_series.source_credit."<slug>"]），当前是 {type(SOURCE_CREDIT_RAW).__name__}'
        )
        return {}
    by_slug = {e["slug"]: e for e in all_episodes(series_list)}
    out: dict[str, tuple[frozenset[str], frozenset[str]]] = {}
    for slug, entry in SOURCE_CREDIT_RAW.items():
        if only is not None and slug != only["slug"]:
            continue
        if not isinstance(entry, dict):
            msgs.append(
                f"FAIL 规则7：source_credit[{slug!r}] 须为表"
                "（narration_ids / scene_stems），当前是"
                f" {type(entry).__name__}"
            )
            continue
        bad = False
        for key in ("narration_ids", "scene_stems"):
            val = entry.get(key, [])
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                msgs.append(
                    f"FAIL 规则7：source_credit[{slug!r}].{key} 须为字符串列表"
                    f"，当前是 {val!r}"
                )
                bad = True
        if bad:
            continue
        ids = frozenset(entry.get("narration_ids", []))
        stems = frozenset(entry.get("scene_stems", []))
        ep = by_slug.get(slug)
        if ep is None:
            msgs.append(
                f"FAIL 规则7：source_credit 的 slug {slug!r} 不在 series.json"
                " 任何系列的 episodes 里（防 typo 静默空转）"
            )
            continue
        root = WORKSPACE / ep["path"]
        narration = root / "script" / "narration.md"
        if not narration.is_file():
            msgs.append(
                f"FAIL 规则7：{slug} 已登记署源位但缺 script/narration.md"
                "（署源位前置条件 = 口播已落盘）"
            )
            continue
        spoken = {
            m.group("id")
            for m in SPOKEN_LINE_RE.finditer(narration.read_text(encoding="utf-8"))
        }
        for sid in sorted(ids - spoken):
            msgs.append(
                f"FAIL 规则7：{slug} 署源句 id {sid!r} 在其 narration.md"
                " 口播行中找不到（防 typo 静默空转）"
            )
        if (root / "script" / "storyboard.md").is_file():
            scenes_dir = root / "video" / "src" / "scenes"
            on_disk = (
                {p.stem for p in scenes_dir.glob("*.tsx")}
                if scenes_dir.is_dir()
                else set()
            )
            for stem in sorted(stems - on_disk):
                msgs.append(
                    f"FAIL 规则7：{slug} 署源场景 stem {stem!r} 在其"
                    " video/src/scenes/ 下无对应 .tsx（storyboard 已定稿；"
                    "防 typo 静默空转）"
                )
        out[slug] = (ids, stems)
    return out


def rule_site_marker(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> None:
    """规则 7：去站点化——观众可见层不得出现课程站点标识（既定署源位除外）。

    受检面刻意只收**观众会看到的**三类文件（narration 口播+画面备注、
    storyboard、scenes 的字符串字面量），而 research/、sources.toml、
    source-map/ 不进门：内部取证链保留具名归属（署名义务在仓库层履行），
    观众层匿名化——两层口径不同是系列定位决策，不是疏漏。

    按系列分级：强标识（learn.shareai / Learn Claude Code / shareAI / 课程 /
    章号 s01–s20）全系列执法（其他系列本不该出现这些词，出现即异常）；
    「站点」一词只对课程系执法——论文系用它指论文配套网站，属正常用法。

    署源豁免（I-080）：`_validate_source_credit` 校验后的白名单把豁免收敛到
    四处——登记句的口播行与其 beat 画面备注块（narration zh/en）、含登记句
    id 的 storyboard 行、具名场景文件全文。有界是承重设计：全文豁免会让
    「多写一句」静默滑过门，按位登记则每多一个署源位都要显式过一次配置评审。"""
    credit = _validate_source_credit(series_list, msgs, only)
    course_paths = set()
    #: 集目录归因表（I-081）：嵌套布局（episodes/<组>/<集目录>）下
    #: `parts[1]` 取到的是组名——署源豁免与 is_course 判定全部错位。归因改为
    #: series.json path 建表、文件按前缀最长匹配；未登记文件回退单层段取
    #: （孤儿文件的豁免天然落空、is_course 维持目录名判定，语义与旧口径一致）。
    by_dir: dict[tuple[str, ...], tuple[str, bool]] = {}
    for series in series_list:
        is_course_series = series["id"] in COURSE_SERIES_IDS
        for e in series["episodes"]:
            if is_course_series:
                course_paths.add(e["path"])
            by_dir[tuple(e["path"].split("/"))] = (e["slug"], is_course_series)
    for g in AUDIENCE_GLOBS:
        for f in sorted(WORKSPACE.glob(g)):
            if not _inside(f, only):
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            rel = f.relative_to(PROJECT)
            parts = f.relative_to(WORKSPACE).parts
            slug = is_course = None
            for n in range(len(parts), 1, -1):  # 前缀最长匹配（嵌套集目录优先）
                if (hit := by_dir.get(parts[:n])) is not None:
                    slug, is_course = hit
                    break
            if slug is None:  # 未登记文件：回退单层段取（孤儿语义不变）
                slug = parts[1]
                is_course = slug in {p.split("/")[-1] for p in course_paths}
            ids, stems = credit.get(slug, (frozenset(), frozenset()))
            if f.name in ("narration.md", "narration.en.md"):
                spans = _line_spans(text, _narration_credit_lines(text, ids))
            elif f.name == "storyboard.md":
                spans = _line_spans(text, _storyboard_credit_lines(text, ids))
            else:  # scenes/*.tsx：stem 级豁免——整文件是署源位（片头角标）
                spans = [(0, len(text))] if f.stem in stems else []
            patterns = [SITE_MARKER_RE] + ([SITE_WORD_RE] if is_course else [])
            for pat in patterns:
                for m in pat.finditer(text):
                    if any(a <= m.start() < b for a, b in spans):
                        continue  # 既定署源位（I-080 白名单登记处）
                    msgs.append(
                        f"FAIL 规则7：{rel} 出现课程站点标识「{m.group(0)}」"
                        "（观众可见层除既定署源位外须匿名化，"
                        "改法见模块 docstring 规则 7）"
                    )


def rule_next_ep_card(
    series_list: list[dict], msgs: list[str], only: dict | None = None
) -> None:
    """规则 8：下期卡与 series.json 同步——身份卡标题/下期卡标题硬编码即漂移。

    P6 身份卡的本集标题、下期卡的「下期 · 层名」与下集标题，都是
    series.json 的派生数据，却是各集 P6 场景组件里的字符串字面量。
    本规则把两者机械化对账：本集身份卡标题、下集预告标题必须能在 P6
    场景文本里找到（标题含「：」时按**主标题后半段**匹配——画面卡的
    层名前缀在卡眉「下期 · X层」，正文只放副题部分）。系列更名/改标题
    时这里第一时间 FAIL，而不是等观众看到陈旧预告。仅对
    NEXT_CARD_SERIES_IDS（配了统一收尾装置的系列）执法。
    """

    def main_part(title: str) -> str:
        return title.split("：", 1)[-1] if "：" in title else title

    for series in series_list:
        if series["id"] not in NEXT_CARD_SERIES_IDS:
            continue
        eps = sorted(series["episodes"], key=lambda e: e["episode"])
        for i, e in enumerate(eps):
            if not _picked(e, only):
                continue
            p6 = WORKSPACE / e["path"] / "video/src/scenes"
            files = sorted(p6.glob("P6*.tsx")) if p6.is_dir() else []
            if not files:
                continue
            text = "".join(f.read_text(encoding="utf-8") for f in files)
            rel = files[0].relative_to(PROJECT)
            if main_part(e["title"]) not in text:
                msgs.append(
                    f"FAIL 规则8：{rel} 身份卡缺本集标题「{e['title']}」"
                    "（series.json 是发布顺序 SSOT，画面卡须逐字同步）"
                )
            if i + 1 < len(eps):
                nxt = eps[i + 1]
                if main_part(nxt["title"]) not in text:
                    msgs.append(
                        f"FAIL 规则8：{rel} 下期卡缺下集标题「{nxt['title']}」"
                        "（series.json 是发布顺序 SSOT，硬编码漂移即陈旧预告）"
                    )


def main() -> None:
    ap = argparse.ArgumentParser(description="系列一致性校验（缺省查整个工作区）")
    ap.add_argument(
        "--project",
        type=Path,
        metavar="工程根",
        help="只查这一集（series.json 登记过的分集工程根）；别的集的毛病不报",
    )
    args = ap.parse_args()

    series_list = load_series()
    only = registered_episode(args.project, series_list) if args.project else None
    files = [f for f in covered_files() if _inside(f, only)]
    msgs: list[str] = []
    rule_spoken_interleave(series_list, msgs, only)
    rule_spoken_component_literals(series_list, msgs, only)
    rule_title_order(series_list, files, msgs)
    rule_ordinal_binding(series_list, files, msgs)
    rule_manifest_integrity(series_list, msgs, only)
    rule_dead_links(files, msgs)
    rule_renderability(series_list, msgs, only)
    rule_site_marker(series_list, msgs, only)
    rule_next_ep_card(series_list, msgs, only)

    fails = [m for m in msgs if m.startswith("FAIL")]
    warns = [m for m in msgs if m.startswith("WARN")]
    for m in msgs:
        print(f"  {m}")
    scope = (
        f"只查 {only['slug']}"
        if only
        else f"{len(series_list)} 系列 / {len(all_episodes(series_list))} 集"
    )
    print(
        f">> 系列一致性 · {scope} · "
        f"受检 {len(files)} 文件 · FAIL {len(fails)} · WARN {len(warns)}"
    )
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
