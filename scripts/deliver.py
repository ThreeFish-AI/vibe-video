#!/usr/bin/env python3
"""交付归档（deliver）——把 out/final.mp4 连同 out/captions*.srt/.vtt 复制进「系列子目录 + 标题 vN」的统一归档根。

## 为什么需要它

终渲产物 out/final.mp4 是 gitignored 的新鲜渲槽位：每次重渲直接覆盖，跨集
没有统一归档处，改稿历史无从比对。本脚本把成片按

    <root>/<系列 id>/<集标题> v<N>.mp4

归档；out/ 下 captions.py 已产出的外挂字幕（out/captions[.en].srt/.vtt）按
同名带出——归档目录成片与字幕三件套同版本号并存（同名不同扩展名），B 站/
YouTube 上传不必回 out/ 补捞；字幕缺失只提示修复路径，不阻塞成片交付。
系列 id 与集标题的唯一事实源是 $W/series.json（发布顺序 SSOT，此处
不新增任何配置副本）；版本号 N 实时扫描目标目录取既有最大号 +1——与
cmd_status 同哲学：零状态文件，目录内容即事实源。文件名是 series.json
title 的确定性派生：改题后新题另起 v1、旧版本文件原样保留，不做反向映射。

## 根路径：机器属性，永不写进受版本控制的 toml

与 config.py 对 tts.server、tts.py 对 tts-store 的立场一致（执法：
tests/test_config.py::test_machine_property_never_in_toml）——~/Documents/video
这类本机目录 clone 到他机即死数据。解析序只有两层，且只在本模块定义一处：

    --root（一次性 / prompt 指定）> env VIBE_VIDEO_DELIVER_ROOT（持久统一配置）

两渠道取值一律 strip，空串 = 未配置；expanduser 展开；相对路径锚工作区根
（绝不锚 CWD——本命令常自任意目录调起）。皆无 → 大声退出并列出两渠道。

## 防护（每条都有测试钉住）

  - 同字节跳过：与目标目录内最新版本 sha1 相同 → 打印跳过 exit 0。重跑命令
    /隔日补投不产生 GB 级重复副本；内容变化才升号。
  - 绝不覆写：落盘前 dest.exists() 复查。macOS 默认 APFS 大小写不敏感而
    Python 目录扫描大小写敏感——标题仅大小写变化会误判首投，在 OS 层静默
    覆写已交付版本。命中即大声退出点名既有文件。
  - 原子落位：copy2 → <dest>.part → os.replace；异常清理 .part，不残留
    「看似合法版本」的半写文件（成片与字幕同一机制）。
  - 字幕随版带出：out/captions[.en].srt/.vtt 存在才拷、目的地已存在不覆写；
    同字节跳过分支下归档字幕视为在档不动（已在档的补缺档形态除外）——
    字幕更新随成片下一版本进档，版本快照语义与成片一致；dry-run 全程
    零写入，跳过分支的补档也只打计划行。升版和补档都只带成片念的那一版字幕：
    成片之后又改过稿、配过音的，或者字幕比配音清单、timing.json 旧的，不带，打印原因。

用法：
  uv run --no-project $T/scripts/deliver.py --project $P [--lang zh|en]
          [--root <路径>] [--dry-run]
  （经单入口等价：pipeline.py --project $P deliver [--lang …] [--root …] [--dry-run]）
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import langs  # noqa: E402 - 后缀/命名规则的单一事实源（pipeline.py 家族）
import paths  # noqa: E402 - 导入边界见 paths.py 文件头（pipeline.py 家族）

#: 持久统一配置渠道（机器属性注册处 = references/PIPELINE.md「环境变量」节，同 VIBE_VIDEO_TTS_STORE）。
ENV_ROOT = "VIBE_VIDEO_DELIVER_ROOT"

#: 文件名/目录名禁用字符：/ 与 : 是 macOS 真实分隔符，\\ ? * " < > | 是迁往
#: exFAT/NTFS 时的常见雷，控制字符无处合法。全角标点与空格保留——用户示例
#: 「Context Layer Blueprint v1.mp4」与真树标题「AI 如何自己变强？」都依赖这点。
_ILLEGAL = re.compile(r'[/\\:?*"<>|\x00-\x1f]')

#: macOS APFS 单文件名上限 255 UTF-8 字节（exFAT 255 UTF-16 码元更宽，从严取）。
MAX_NAME_BYTES = 255


def sanitize(name: str) -> str:
    """→ 文件系统安全名：strip + 非法字符替换为 '-'（幂等、确定性）。"""
    return _ILLEGAL.sub("-", name.strip())


def scan_versions(names: list[str], title: str, sfx: str = "") -> list[tuple[int, str]]:
    """→ [(版本号, 文件名)] 升序。全名 fullmatch + re.escape：

    - 标题自带「 v2」尾巴（如《X v2 时代的 Y》）不被计入自己的版本号；
    - 前缀重叠标题（"Y" vs "X Y"）互不抬号；
    - 非匹配文件（.DS_Store、手工副本、"t v1 (fixed).mp4"）天然免疫；
    - sfx 为语言后缀（"" = 主语言 zh，".en" = 英文版）：fullmatch 使 zh/en 版本号
      互不抬号（"T v1.en.mp4" 不是 "T" 的版本，反之亦然——各语言独立计号）。
    """
    pat = re.compile(re.escape(title) + r" v(\d+)" + re.escape(sfx) + r"\.mp4")
    return sorted((int(m.group(1)), n) for n in names if (m := pat.fullmatch(n)))


def list_versions(dest_dir: Path, title: str, sfx: str = "") -> list[tuple[int, str]]:
    """→ 版本目录里现有的 [(版本号, 文件名)] 升序，目录不存在即空表（main 与 pipeline.py status 共用）。

    只收普通文件：同名目录不抬号也不进 sha1（占名冲突由 main 的 dest.exists() 复查兜底）。
    列举与 main 的 sha1 读同环境条件（无读权限/并发删除）：同样大声退出，不裸栈。
    """
    names: list[str] = []
    if dest_dir.is_dir():
        try:
            names = sorted(p.name for p in dest_dir.iterdir() if p.is_file())
        except OSError as e:
            sys.exit(f"版本目录列举失败: {e}")
    return scan_versions(names, title, sfx)


#: captions.py 的外挂字幕格式集（与 captions.py --fmt 词表一致，随成片版本带出）。
CAPTION_FMTS = ("srt", "vtt")


def caption_sidecars(
    project: Path, lang: str, dest_mp4: Path
) -> tuple[list[tuple[Path, Path]], list[str]]:
    """→ (字幕带出清单 [(源, 目的地)], 缺失 fmt 列表)。

    源路径唯一派生自 langs.captions（out/captions[.en].srt/.vtt 的命名 SSOT，
    不造第二套）；归档名随成片版本（<标题> vN[.en].srt/.vtt）——stem 只去
    .mp4 尾段，标题自带点号不受影响，与既有归档「三件套同名不同扩展名」
    前例对齐。缺失不阻塞成片交付，fmt 原样上报由调用方提示。
    """
    delivered: list[tuple[Path, Path]] = []
    missing: list[str] = []
    for fmt in CAPTION_FMTS:
        src = langs.captions(project, lang, fmt)
        if src.is_file():
            delivered.append((src, dest_mp4.with_name(dest_mp4.stem + f".{fmt}")))
        else:
            missing.append(fmt)
    return delivered, missing


def film_outdated(project: Path, lang: str, film: Path) -> str:
    """→ 成片之后稿子或配音又动过（按修改时间）就说明白：现在的字幕不一定是它念的。"""
    at = film.stat().st_mtime
    inputs = (langs.narration_md(project, lang), langs.manifest(project, lang))
    moved = "、".join(p.name for p in inputs if p.is_file() and p.stat().st_mtime > at)
    if not moved:
        return ""
    return f"成片之后 {moved} 又动过，现在的字幕不一定是这一版念的。重出终版、跑 captions 再归档"


def drop_old_captions(
    project: Path, lang: str, plan: list[tuple[Path, Path]]
) -> tuple[list[tuple[Path, Path]], str]:
    """→ (能带的字幕, 有没带的就写原因)。字幕的时间由配音清单和 timing.json 一起算
    （captions.py），比两者中较新的那个旧，就和现在的声音对不上。"""
    inputs = (langs.manifest(project, lang), project / "video" / "src" / "timing.json")
    moved = {p.stat().st_mtime: p for p in inputs if p.is_file()}
    if not moved:
        return plan, ""
    at = max(moved)
    old = [src.name for src, _ in plan if src.stat().st_mtime < at]
    if not old:
        return plan, ""
    why = "、".join(old) + (
        " 比 timing.json 旧，是改节奏之前导出的"
        if moved[at] == inputs[1]
        else " 比配音清单旧，是上一次配音导出的"
    )
    why += "。重跑 captions 再 deliver"
    return [x for x in plan if x[0].name not in old], why


def missing_captions_hint(missing: list[str], sfx: str, lang: str) -> None:
    """缺失字幕逐一提示修复路径（WARN 不阻塞：成片本身可交付）。"""
    for fmt in missing:
        print(
            f"   ⚠️  out/captions{sfx}.{fmt} 不存在——先跑 pipeline.py captions"
            f" --lang {lang} 再补跑本命令即可带出；本次归档仅成片"
        )


def archive_captions(plan: list[tuple[Path, Path]]) -> None:
    """补档形态（同字节跳过分支）：已在档视为同版本快照不动，缺档原子带出。

    写入失败大声退出（.part 已清理）；SystemExit 不被调用方的 except OSError
    捕获，sha1 比对的外层守卫语义不受影响。
    """
    for src, dcap in plan:
        if dcap.exists():
            print(f"   字幕已在档，跳过（{dcap.name}）")
            continue
        try:
            atomic_copy(src, dcap)
        except OSError as e:
            sys.exit(f"字幕写入失败: {e}\n  源 {src} → 目的 {dcap}")
        print(f"   字幕已带出 {dcap.name}（copy2 保留源 mtime）")


def atomic_copy(src: Path, dest: Path) -> None:
    """copy2 → <dest>.part → os.replace 原子落位（成片与字幕同一机制）；
    失败清理 .part 后原样抛出，报错文案归调用方。"""
    part = dest.with_name(dest.name + ".part")
    try:
        shutil.copy2(src, part)
        os.replace(part, dest)
    except OSError:
        try:
            part.unlink(missing_ok=True)
        except OSError:
            pass  # 清理自身失败不把异常带出（写入未发生时本就无可清）
        raise


def sha1_of(p: Path) -> str:
    """流式 sha1（成片 GB 级，不做 read_bytes 全量驻留）。"""
    h = hashlib.sha1()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_root(root_arg: str | None) -> tuple[Path, str]:
    """→ (归档根, 来源标记)。解析序 SSOT 在此一处：--root > env VIBE_VIDEO_DELIVER_ROOT。"""
    if root_arg and root_arg.strip():
        raw, via = root_arg.strip(), "--root"
    elif env := os.environ.get(ENV_ROOT, "").strip():
        raw, via = env, f"env:{ENV_ROOT}"
    else:
        sys.exit(
            "未配置交付归档根路径。两渠道任选其一（机器属性，不进 toml）：\n"
            "  1. 一次性/prompt 指定：pipeline.py --project <工程> deliver"
            " --root ~/Documents/video\n"
            f"  2. 持久统一配置：export {ENV_ROOT}=~/Documents/video"
            "（写进 shell profile 或 Claude Code settings env）"
        )
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = paths.WORKSPACE / p  # 相对路径锚工作区根，绝不锚 CWD
    return p, via


def checked_name(what: str, raw: object) -> str:
    """清洗 + 空值/超长把关 → 文件系统安全名。"""
    name = sanitize(str(raw or ""))
    if not name:
        sys.exit(f"series.json 的{what}清洗后为空（原值 {raw!r}）")
    if len(name.encode("utf-8")) > MAX_NAME_BYTES:
        sys.exit(f"{what}超长（>{MAX_NAME_BYTES} UTF-8 字节）: {name[:32]}…")
    return name


def load_series(ws: Path) -> list[dict]:
    """读 seriesList[]；缺文件/坏 JSON/空清单均大声退出（不裸 traceback）。"""
    sj = ws / "series.json"
    if not sj.is_file():
        sys.exit(
            f"series.json 不存在: {sj}（系列归属与集标题的事实源；"
            "登记步骤见 references/PIPELINE.md §六）"
        )
    try:
        data = json.loads(sj.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"series.json 不是合法 JSON: {sj}（{e}）")
    if not isinstance(data, dict):
        sys.exit(f"series.json 顶层应为对象: {sj}（实际 {type(data).__name__}）")
    series_list = data.get("seriesList") or []
    if not isinstance(series_list, list) or not all(
        isinstance(s, dict) for s in series_list
    ):
        sys.exit(f"series.json 的 seriesList 应为对象数组: {sj}")
    if not series_list:
        sys.exit(f"series.json 无 seriesList: {sj}")
    for s in series_list:
        # episodes 非列表（字符串/dict/null）会让下游迭代出非 dict 元素——同门把关
        eps = s.get("episodes", [])
        if not isinstance(eps, list) or not all(isinstance(e, dict) for e in eps):
            sys.exit(
                f"series.json：系列 {s.get('id')!r} 的 episodes 应为对象数组: {sj}"
            )
    return series_list


def locate_episode(project: Path) -> tuple[dict, dict]:
    """→ (系列条目, 集条目)。

    主锚 = ep.path（工作区根相对）——与 fanout / check_series.rule_title_order
    的既有消费一致；slug 只作交叉校验（slug↔path 绑定无门执法，不能当主锚）。
    """
    ws = paths.WORKSPACE
    series_list = load_series(ws)

    def ep_root(ep: dict) -> Path | None:
        """条目的工程根；path 缺失/非字符串（null 等）按「无锚」处理，不炸。"""
        p = ep.get("path")
        return (ws / p).resolve() if isinstance(p, str) else None

    hits = [
        (s, ep)
        for s in series_list
        for ep in s.get("episodes", [])
        if ep_root(ep) == project.resolve()
    ]
    if not hits:
        ids = [s.get("id") for s in series_list]
        sys.exit(
            f"{project} 未登记进 {ws / 'series.json'}（按 path 锚未命中；"
            f"现有系列：{ids}）\n"
            "  —— 交付归属（系列子目录/集标题）以登记为准，"
            "请先按 references/PIPELINE.md §六步骤 4 登记本集。"
        )
    if len(hits) > 1:
        sys.exit(
            f"{project} 在 series.json 命中多条（系列 {[s.get('id') for s, _ in hits]}）"
            "——同一 path 两条登记会让发布顺序 SSOT 自相矛盾，请先修 series.json。"
        )
    s, ep = hits[0]
    if "title" not in ep:
        sys.exit(f"series.json：系列 {s.get('id')!r} 的集 {ep.get('path')!r} 缺 title")
    return s, ep


def warn_if_inside_workspace(root: Path) -> None:
    """交付根落在 $W 内且不在 episodes/ 下时提醒——工作区 .gitignore 只盖
    episodes/**/*.mp4，非 episodes 落点的成片会污染 git status。"""
    ws = paths.WORKSPACE.resolve()
    root_res = root.resolve()
    if root_res != ws and ws not in root_res.parents:
        return
    rel = root_res.relative_to(ws)
    if rel.parts and rel.parts[0] == "episodes":
        return
    print(
        f"  ⚠️  交付根在工作区内（{root_res}）且不在 episodes/ 下——"
        "成片不被 .gitignore 覆盖，会出现在 git status 里"
    )


def _day(at: float) -> str:
    """→ epoch 秒在本地时区是哪天。"""
    return time.strftime("%Y-%m-%d", time.localtime(at))


def edits(old: list[str], new: list[str]) -> int:
    """→ 从 old 改成 new 最少动几项（编辑距离）：改、加、删各算一。比句、比字都用它。"""
    row = list(range(len(new) + 1))
    for i, a in enumerate(old, 1):
        above, row = row, [i]
        for j, b in enumerate(new):
            row.append(min(above[j + 1] + 1, row[j] + 1, above[j] + (a != b)))
    return row[-1]


#: captions.render_srt 写出的一条字幕：序号、时间、一句话。
SRT_CUE_RE = re.compile(r"^\d+\n[\d:,]+ --> [\d:,]+\n(.+)$", re.MULTILINE)


def narration_since(root: Path, lang: str, srt: Path) -> tuple[str, bool]:
    """→ (归档那一版之后旁白改了几句, 确实没改)：拿它带出的字幕 srt 和现在的旁白按顺序比。

    字幕一句一条，归档时随成片带出；事后补的，它只在成片之后没再改稿、配音时才补。
    读音标注和句尾标点不算，口径和导出字幕时一样。比不出来就写原因，不给数字，不拿别的版本凑，
    也不算没改。"""
    # 惰性：句行文法、去标注、剥句尾的口径唯一在这三处。不用 parse_md：缺 `## Pn` 标题的句子它不收
    from build_narration import LINE_RE
    from captions import strip_tail
    from pron_marks import strip_marks

    cannot = "比不出之后旁白改了几句"
    try:
        text = srt.read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"这一版没带字幕，{cannot}", False
    except PermissionError:
        return f"没有权限读 {srt.name}，{cannot}", False
    except (OSError, ValueError) as e:
        return f"{srt.name} 读不出（{e}），{cannot}", False
    then = [strip_tail(t, lang) for t in SRT_CUE_RE.findall(text)]
    if not then or len(then) != text.count(" --> "):
        return f"{srt.name} 读不全，{cannot}", False
    md = langs.narration_md(root, lang)
    try:
        lines = md.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return f"现在没有 {md.name}，{cannot}", False
    except (OSError, ValueError) as e:
        return f"{md.name} 读不出（{e}），{cannot}", False
    said = (strip_marks(m["text"].strip()) for m in map(LINE_RE.match, lines) if m)
    changed = edits(then, [strip_tail(t, lang) for t in said])
    if changed:
        return f"之后旁白改了 {changed} 句", False
    return "之后旁白没改", True


class Archive(NamedTuple):
    """一集在归档目录里的现状。"""

    text: str  # status「归档」那一行
    version: int | None = None  # 最新到第几版；没找到、查不到是 None
    unchanged: bool = False  # 那一版之后旁白确实没改；比不出的不算


def archive_state(root: Path, lang: str) -> Archive:
    """归档现状：最新归档到第几版、那一版是哪天的、之后旁白改了几句。三个数都现算，不记账。

    查系列、查标题、扫版本一失败就 sys.exit；status 和点头那道门只读，接住后照实写一句。"""

    def denied(d: Path, need: int) -> bool:
        """d 是不是没有权限。不看 is_dir()：Python 3.14 起它把没权限也算成不存在。"""
        try:
            d.stat()
        except OSError as e:
            return isinstance(e, PermissionError)
        return not os.access(d, need)

    try:
        base, _ = resolve_root(None)
        series, ep = locate_episode(root)
        if denied(base, os.X_OK):  # 归档根能进就行，不用能列
            return Archive(f"查不到：没有权限读 {base}")
        if not base.is_dir():
            return Archive(f"查不到：归档目录 {base} 不存在，可能没挂载，也可能还没建")
        dest_dir = base / checked_name("系列 id", series.get("id"))
        title = checked_name("集标题", ep["title"])
        if denied(dest_dir, os.R_OK | os.X_OK):
            return Archive(f"查不到：没有权限读 {dest_dir}")
        sfx = langs.suffix(lang)
        versions = list_versions(dest_dir, title, sfx)
        if not versions:
            return Archive(
                f"没找到这一集的成片：{dest_dir} 里没有「{title} vN{sfx}.mp4」"
                "（还没归档，或归档到了别处；改过集标题或系列 id 的，旧版本在旧名下）"
            )
        number, name = versions[-1]
        at = (dest_dir / name).stat().st_mtime
    except SystemExit as e:
        return Archive("查不到：" + str(e).split("\n")[0].split("。")[0])
    except (OSError, ValueError, RuntimeError) as e:
        return Archive(f"查不到：读 series.json 或归档目录时出错（{e}）")
    srt = (dest_dir / name).with_suffix(".srt")  # deliver 带出的同名字幕
    since, unchanged = narration_since(root, lang, srt)
    return Archive(f"v{number}（{_day(at)}），{since}", number, unchanged)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="交付归档：out/final[.en].mp4 → <根>/<系列id>/<集标题> vN[.en].mp4"
        "（版本号按语言独立自增；out/captions[.en].srt/.vtt 存在即同名带出）"
    )
    ap.add_argument("--project", required=True, help="分集工程根（含 out/final.mp4）")
    ap.add_argument(
        "--lang",
        default=langs.PRIMARY,
        choices=list(langs.LANGS),
        help="语言版本（默认 zh；源 out/final{sfx}.mp4，命名 <标题> vN{sfx}.mp4，"
        "版本号按语言独立计号）",
    )
    ap.add_argument(
        "--root",
        help=f"交付归档根路径（一次性/prompt 指定；持久统一配置用 env {ENV_ROOT}）",
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="只打印目的地与下一版本号，不写入"
    )
    args = ap.parse_args()

    project = Path(args.project).resolve()
    root, via = resolve_root(args.root)
    series, ep = locate_episode(project)
    if ep.get("slug") != project.name:
        print(
            f"  ⚠️  series.json 条目 slug={ep.get('slug')!r} 与工程目录名"
            f" {project.name!r} 不一致（按 path 锚继续交付；建议对齐登记）"
        )

    sfx = langs.suffix(args.lang)
    src_mp4 = project / "out" / f"final{sfx}.mp4"
    if not src_mp4.is_file():
        sys.exit(
            f"缺少终渲产物: {src_mp4}"
            f"（先跑 pipeline.py render --final --lang {args.lang}）"
        )

    sid = checked_name("系列 id", series.get("id"))
    title = checked_name("集标题", ep["title"])
    dest_dir = root / sid
    warn_if_inside_workspace(root)

    versions = list_versions(dest_dir, title, sfx)
    try:
        if versions and sha1_of(dest_dir / versions[-1][1]) == sha1_of(src_mp4):
            latest = dest_dir / versions[-1][1]
            print(f">> 与最新版本字节一致，跳过（{latest.name}）——内容变化才会升号")
            # 跳过不豁免字幕补档：首投时字幕尚未产出、后补 captions 的集在此补齐
            # （dry-run 只打补档计划行，零写入——「不写入」契约不因跳过分支豁免）。
            s_plan, s_missing = caption_sidecars(project, args.lang, latest)
            todo = [x for x in s_plan if not x[1].exists()]  # 归档里还缺的
            why = film_outdated(project, args.lang, src_mp4)
            if why and (todo or s_missing):
                print(f"   字幕不补：{why}")
                return 0
            fresh, why = drop_old_captions(project, args.lang, todo)
            if why:
                print(f"   字幕不补：{why}")
            if args.dry_run:
                for _, dcap in fresh:
                    print(f"   字幕 → {dcap.name}")
            else:
                archive_captions([x for x in s_plan if x[1].exists()] + fresh)
            missing_captions_hint(s_missing, sfx, args.lang)
            return 0
    except OSError as e:  # 并发删除/无读权限：比对不了就大声退出，不裸栈
        sys.exit(f"版本比对读取失败: {e}")
    nxt = versions[-1][0] + 1 if versions else 1
    dest = dest_dir / f"{title} v{nxt}{sfx}.mp4"

    # 长度守卫以**实际创建的最长名**为准：copy2 先打开 .part 中转段（比终名多
    # 5 字节），只把关裸标题或终名会放行 244–248 字节标题到写入期才炸
    # ENAMETOOLONG（checked_name 的裸 255 门拦不住这一段）。
    if len((dest.name + ".part").encode("utf-8")) > MAX_NAME_BYTES:
        sys.exit(
            f"集标题加版本后缀超长（>{MAX_NAME_BYTES} UTF-8 字节，含 .part 中转段）:"
            f" {title[:32]}…"
        )
    if root.exists() and not root.is_dir():
        sys.exit(f"交付根是文件而非目录: {root}")
    if dest_dir.exists() and not dest_dir.is_dir():
        sys.exit(f"系列子目录被文件占名: {dest_dir}")
    if dest.exists():
        sys.exit(
            f"目的地已存在，拒绝覆写: {dest}\n"
            "  —— 大小写不敏感文件系统上的扫描漏网（标题仅大小写变化）；"
            "请先手动处理既有文件。"
        )
    # 字幕目的地同款覆写守卫：升号后的新版本号不应有既存字幕，dry-run 即拦
    # （「计划必须真实可落地」与成片守卫同一原则）。
    cap_plan, cap_missing = caption_sidecars(project, args.lang, dest)
    if why := film_outdated(project, args.lang, src_mp4):
        cap_plan, cap_missing = [], []  # 这时重跑 captions 出来的也不是成片念的那一版
    else:
        cap_plan, why = drop_old_captions(project, args.lang, cap_plan)
    for _, dcap in cap_plan:
        if dcap.exists():
            sys.exit(
                f"字幕目的地已存在，拒绝覆写: {dcap}\n"
                "  —— 升号后的新版本号不应有既存字幕；请先手动处理既有文件。"
            )

    print(f">> deliver{' [dry-run]' if args.dry_run else ''}  {src_mp4}")
    print(f"   系列 {series.get('id')!r} · 标题 {ep['title']!r} · 根来源 {via}")
    print(f"   → {dest}（v{nxt}；目录内既有 {len(versions)} 版）")
    for _, dcap in cap_plan:
        print(f"   字幕 → {dcap.name}")
    if why:
        print(f"   字幕不带：{why}")
    missing_captions_hint(cap_missing, sfx, args.lang)
    if args.dry_run:
        return 0

    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        atomic_copy(src_mp4, dest)
    except OSError as e:
        sys.exit(f"交付写入失败（.part 已清理）: {e}\n  源 {src_mp4} → 目的 {dest}")
    for csrc, cdest in cap_plan:  # 成片在档后才带字幕：失败时已交付面明确
        try:
            atomic_copy(csrc, cdest)
        except OSError as e:
            sys.exit(
                f"字幕写入失败（成片已交付 {dest.name}）: {e}\n"
                f"  源 {csrc} → 目的 {cdest}"
            )
        print(f"   字幕已带出 {cdest.name}（copy2 保留源 mtime）")
    print(f">> 已交付 {dest}（v{nxt}；copy2 保留源 mtime）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
