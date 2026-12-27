#!/usr/bin/env python3
"""用户点头的记录，和两道拦人的门：文案没点头不配音，草渲没点头不终渲。

一种语言一份 script/approvals[.<lang>].json，跟着这一集进 Git：

  script.sentences  用户点头时每句念的字，去掉读音标注
  script.minor      点头之后的小改：现在怎么写、为什么改
  draft.files       用户看的那份草渲是拿哪些文件渲的，逐个存指纹（范围见 sources）

放法和按句存都照 narration.en.lock.json，只有一处不同：每句存原文，不存指纹。拦住时要说出
原来是什么、现在是什么，小改要比数字，这些从指纹里算不回来，从 Git 历史里翻也不可靠（I-053）。

out/draft[.<lang>].src.json 记草渲开渲那一刻的来源，由 pipeline.py render 写。渲染要几分钟，
这期间改的代码不在草渲里，只比修改时间看不出来。

记点头走 `pipeline.py approve`。tts.py 不 import 同目录模块，和 tts_resume.py 一样起子进程来问：
  approvals.py --project $P --lang zh --engine edge    # 放行退出 0；拦住退出 1，说清楚为什么
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deliver  # noqa: E402
import engines  # noqa: E402
import langs  # noqa: E402
from build_narration import LINE_RE  # noqa: E402
from numerals import numbers, same_numbers  # noqa: E402
from pron_marks import strip_marks  # noqa: E402

PIPELINE = Path(__file__).resolve().parent / "pipeline.py"
RULES = Path(__file__).resolve().parents[1] / "references" / "02-planning.md"
#: 成本档位那一行，取写在后面的档位；粗体、列表、引用里的都认。
TIER_RE = re.compile(r"[\s>*`-]*成本档位[\s*`]*[:：][\s*`「]*(.*)")
#: 写的是草集。这一行还提到正集、大集或升档的（照抄模板没选的、「草集（已升正集）」）不算。
SKETCH_RE = re.compile(
    r"草集(?!.*(?:正集|大集|升[档级]))(?![\s*`」]*(?:[|｜/→]|-+>|改|升))"
)
SHOWN = 12  # 报错里一次最多列几句、几个文件，多的只报总数；status 把句子全列出来
#: 小改的量，都和用户点头那版比：最多改几句；每句增删改几个字，且不超过原句的一半
MINOR_SENTENCES = 5
MINOR_UNITS = 8
#: 数「字」：汉字、标点各算一个，一个英文词或一串数字算一个
_UNIT_RE = re.compile(r"[A-Za-z0-9]+(?:['’.\-][A-Za-z0-9]+)*|[^\sA-Za-z0-9]")


class Refused(Exception):
    """记不了，或者要的东西不在；文字直接给人看。"""


# ---------------- 记录 ----------------


def record_path(root: Path, lang: str) -> Path:
    return root / "script" / f"approvals{langs.suffix(lang)}.json"


def load(root: Path, lang: str) -> dict:
    """→ 这种语言的点头记录，没有就是空表。读不出或缺字段抛 Refused，不当成点过头。"""
    p = record_path(root, lang)
    if not p.exists():
        return {}
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(rec, dict):
            raise TypeError("顶层不是对象")
        for key, body in (("script", "sentences"), ("draft", "files")):
            if key in rec:
                part = rec[key]
                texts = [part["date"], part["said"], *part[body].values()]
                if key == "script":
                    texts += [m[k] for m in part["minor"].values() for k in ("now", "why")]  # fmt: skip
                if not all(isinstance(t, str) for t in texts):
                    raise TypeError(f"{key} 里有不是文字的值")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise Refused(
            f"{p} 读不出（{type(e).__name__}: {e}），按没点头算。多半是合并冲突没解完："
            "修好它；修不好就删掉，重新给用户看"
        ) from e
    return rec


def _save(root: Path, lang: str, rec: dict) -> None:
    _write_json(record_path(root, lang), rec)


def _write_json(p: Path, data: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    os.replace(tmp, p)


# ---------------- 草集不拦 ----------------


def is_sketch(root: Path) -> bool:
    """planning.md 头部的成本档位写的是不是草集；没写、没有这份文件、写了两行对不上的都不是。"""
    tiers = _tiers(root)
    return bool(tiers) and all(map(SKETCH_RE.match, tiers))


def _tiers(root: Path) -> list[str]:
    """→ planning.md 头部每一行成本档位写的值。"""
    try:
        head = list(engines.header_lines(root / engines.PLANNING))
    except (OSError, ValueError):
        return []
    return [m[1] for m in map(TIER_RE.match, head) if m]


def exempt(root: Path, lang: str, engine: str) -> bool:
    """草集出主语言、用 edge 的不用点头；换了语言或换成克隆声，头部写什么都要点。"""
    return lang == langs.PRIMARY and engine == "edge" and is_sketch(root)


def _voice_of(root: Path, lang: str, engine: str) -> str:
    """→ 成片里是谁的声音：toml 写着 edge、音频却是克隆声配的，按克隆声算。"""
    try:
        made_by = (langs.audio_dir(root, lang) / ".engine").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return engine
    return "indextts" if made_by.startswith("indextts") else engine


# ---------------- 文案 ----------------


class Change(NamedTuple):
    kind: str  # 改了 / 加了 / 删了 / 挪了
    id: str
    was: str
    now: str


class Small(NamedTuple):
    id: str
    why: str
    was: str
    now: str


def spoken(root: Path, lang: str) -> dict[str, str]:
    """→ {句 id: 念的字}，取自逐字稿，顺序同文件；读音标注去掉，怎么标都不影响。"""
    md = langs.narration_md(root, lang)
    try:
        lines = md.read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError) as e:
        raise Refused(f"{md} 读不出（{e}）") from e
    return {
        m["id"]: strip_marks(m["text"].strip()) for m in map(LINE_RE.match, lines) if m
    }


def to_be_dubbed(root: Path, lang: str) -> dict[str, str]:
    """→ {句 id: 念的字}，取自 narration.json：配音读的是它。"""
    src = langs.narration_json(root, lang)
    try:
        return {i["id"]: i["text"] for i in json.loads(src.read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Refused(f"{src} 读不出（{e}），先跑 pipeline.py build") from e


def _built(root: Path, lang: str) -> dict[str, str]:
    """→ 可以记点头的稿子：非空，而且 build 过，用户看的和要配音的是同一份。"""
    now = spoken(root, lang)
    if not now:
        raise Refused(f"{langs.narration_md(root, lang)} 里没有一句旁白")
    built = to_be_dubbed(root, lang)
    if list(built.items()) != list(now.items()):
        raise Refused(
            f"{langs.narration_json(root, lang).name} 和 {langs.narration_md(root, lang).name}"
            f" 对不上，先重新生成再记：\n     {_cmd(root, lang, 'build')}"
        )
    return now


def changes(script: dict, now: dict[str, str]) -> list[Change]:
    """→ 点头之后变了的句子。改回原样的、记过小改的，都不算变。"""
    was, minor = script["sentences"], script["minor"]
    before, after = [i for i in was if i in now], [i for i in now if i in was]
    stay: set[str] = set()
    for b in SequenceMatcher(None, before, after, autojunk=False).get_matching_blocks():
        stay.update(before[b.a : b.a + b.size])
    out = []
    for sid, text in now.items():
        if sid not in was:
            out.append(Change("加了", sid, "", text))
        elif sid not in stay:
            out.append(Change("挪了", sid, was[sid], text))
        elif text not in (was[sid], minor.get(sid, {}).get("now")):
            out.append(Change("改了", sid, was[sid], text))
    return out + [Change("删了", i, was[i], "") for i in was if i not in now]


def small_edits(script: dict | None, now: dict[str, str]) -> list[Small]:
    """→ 现在还算数的小改；后来又改了的、改回原样的不列。"""
    if not script:
        return []
    was = script["sentences"]
    return [
        Small(sid, m["why"], was[sid], m["now"])
        for sid, m in script["minor"].items()
        if now.get(sid) == m["now"] and sid in was and m["now"] != was[sid]
    ]


def approve_script(root: Path, lang: str, said: str) -> None:
    now = _built(root, lang)
    rec = load(root, lang)
    last = rec.get("script")
    rec["script"] = {"date": _today(), "said": said, "sentences": now, "minor": {}}
    _save(root, lang, rec)
    _say(f"✅ 记下了：用户同意这版文案，「{said}」（{len(now)} 句，记在 {_rel(root, lang)}）")  # fmt: skip
    if last:
        if todo := changes(last | {"minor": {}}, now):
            _say(
                f"   和上次（{_quote(last)}）比，这次一并同意了 {len(todo)} 句改动。"
                "用户没看过、也没看着草渲说过「改完这处就出终版」、又不在 02 那两个例外里的，"
                "现在发给用户看，回话前别往下走：",
                *_show(todo, limit=None),
                _undo_hint(root, lang),
            )
        return
    archive = deliver.archive_state(root, lang)
    if archive.version and not archive.unchanged:
        _say(
            f"   ⚠️ 这一集归档过 {archive.text}。改过的地方用户没看过的话，"
            "现在发给用户看，回话前别往下走。"
        )
        _say(_undo_hint(root, lang))


def _undo_hint(root: Path, lang: str) -> str:
    return (
        f"   要先给用户看的话，这一笔记早了，撤掉：{_rel(root, lang)} 上一次的记录提交过，"
        "就用 git 还原它；没提交过，就删掉它，重新给用户看。"
    )


def approve_minor(root: Path, lang: str, why: str) -> None:
    """机器门逼出来的小改（超时减字、避开读错的字）不用再等用户，出草渲时一起给用户看。

    用户先点过头。界限都和点头那版比，分几次记也一样：不加句、不删句、不挪句；句里的数字
    不变；最多改 MINOR_SENTENCES 句，每句增删改不超过 MINOR_UNITS 个字、也不超过原句一半。"""
    now, rec = _built(root, lang), load(root, lang)
    script = rec.get("script")
    if not script:
        raise Refused(
            "用户还没点过头，没有底稿可比。先给用户看文案，再用 --said 记原话"
        )
    if not (todo := changes(script, now)):
        _say("稿子和点过头的一样，没有要记的。")
        return
    since = changes(script | {"minor": {}}, now)
    over = [f"{c.kind} {c.id}" for c in since if c.kind != "改了"]
    for c in (c for c in since if c.kind == "改了"):
        if not same_numbers(c.was, c.now):
            over.append(f"{c.id} 的数字从 {_nums(c.was)} 变成了 {_nums(c.now)}")
        was, new = _UNIT_RE.findall(c.was), _UNIT_RE.findall(c.now)
        n, most = deliver.edits(was, new), min(MINOR_UNITS, len(was) // 2)
        if n > most:
            over.append(f"{c.id} 增删改了 {n} 个字，这一句最多 {most} 个")
    if len(since) > MINOR_SENTENCES:
        over.append(f"和点头那版比改了 {len(since)} 句，小改最多 {MINOR_SENTENCES} 句")
    if over:
        raise Refused(
            f"这不算小改，得给用户看：{'；'.join(over)}。用户同意了，用 --said 记原话"
        )
    kept = {i: m for i, m in script["minor"].items() if now.get(i) == m["now"]}
    script["minor"] = kept | {c.id: {"now": c.now, "why": why} for c in todo}
    _save(root, lang, rec)
    _say(
        f"✅ 记下 {len(todo)} 句小改（{why}）：{'、'.join(c.id for c in todo)}。"
        "出草渲以后一起给用户看。"
    )


def require_script(root: Path, lang: str, engine: str) -> int:
    """配音前的门 → 0 放行，1 拦住。"""
    if exempt(root, lang, engine):
        return 0
    script, detail, show = None, _not_sketch(root), [langs.narration_md(root, lang)]
    tail, unread = None, False
    try:
        script = load(root, lang).get("script")
    except Refused as e:
        detail.append(f"   {e}")
        unread = True
    if script:
        try:
            todo = changes(script, to_be_dubbed(root, lang))
        except Refused as e:
            _say("", f"❌ 先不配音：{e}")
            return 1
        if not todo:
            return 0
        head = f"{_quote(script)}，之后稿子又变了 {len(todo)} 句"
        detail += _show(todo)
        tail = ["   不用再问的只有：上面改的全是用户亲自给的句子（原话里带着新句子）；或者用户看着草渲说了「改完这处就出终版」。"]  # fmt: skip
    else:
        head = f"用户还没看过这一集{_version(lang)}的文案"
        if lang == langs.PRIMARY and (root / engines.PLANNING).is_file():
            show.append(root / engines.PLANNING)
        archive = deliver.archive_state(root, lang)
        if archive.unchanged and not unread:
            _say(
                "",
                f"❌ 先不配音：这一集{_version(lang)}的文案还没记过点头。",
                f"   它是归档过的旧集，{archive.text}。",
                "   用户让重配、重渲的那句话可以直接拿来记（草渲照样要给用户看）：",
                f"     {_cmd(root, lang, 'approve', 'script', '--said', '<用户原话>')}",
                _see_rules(),
            )
            return 1
        if archive.version:
            detail.append(f"   归档过 {archive.text}：用户让重配、重渲的那句话不算。")
    _block(
        f"先不配音：{head}",
        detail,
        "把上面的改动和这份稿子" if script else "把文案",
        show,
        _cmd(root, lang, "approve", "script", "--said", "<用户原话>"),
        tail,
    )
    return 1


# ---------------- 草渲 ----------------

#: 不影响成片的：依赖、测试、说明、锁文件（引擎版本钉在 package.json），以及 HyperFrames 每次
#: 渲染都重编的 index.html。点开头的文件和目录（.hyperframes/ 等）一律不算。
_SKIP_TOP = {"tests", "scripts", "out", "index.html", "pnpm-lock.yaml"}
_SKIP_SUFFIX = (".md", ".test.ts", ".test.tsx", ".tsbuildinfo")


def sources(root: Path, lang: str) -> dict[str, str]:
    """→ {相对路径: 指纹}：这种语言的成片用到的画面和声音来源。

    逐句的 mp3 不算，算配音清单（每句的字和实测时长）并进每句的合成摘要 {id}.sha：换了音色、
    重录过都认得出；音频不进 Git，换一份 clone 照原样重配，点过的头还有效。片头、背景音这类
    不是逐句的音频按文件算。别的语言的配音、幕标题、系列标题不算。"""
    video, audio = root / "video", langs.audio_dir(root, langs.PRIMARY)
    own = langs.manifest(root, lang)
    by_lang = {video / "src" / "chapters.json": _chapters, video / "src" / "series-layers.json": _layers}  # fmt: skip
    foreign = {audio / x for x in langs.LANGS if x not in (langs.PRIMARY, lang)}
    files: list[Path] = []
    for d, dirs, names in os.walk(video):
        here, top = Path(d), Path(d) == video
        dirs[:] = [
            x
            for x in dirs
            if not (
                x.startswith(".") or x == "node_modules" or (top and x in _SKIP_TOP)
            )
            and here / x not in foreign
        ]
        takes: set[str] = set()
        if here in (audio, own.parent):
            takes = _ids(here) | {n[:-4] for n in names if n.endswith(".sha")}
        files += [
            here / n
            for n in names
            if not (n.startswith(".") or n.endswith(_SKIP_SUFFIX))
            and not (top and n in _SKIP_TOP)
            and n.split(".")[0] not in takes
            and (n != "manifest.json" or here != audio or here == own.parent)
        ]

    def digest(p: Path) -> str:
        try:
            if view := by_lang.get(p):
                return hashlib.sha1(view(p, lang)).hexdigest()[:12]
            with p.open("rb") as f:
                h = hashlib.file_digest(f, "sha1")
            if p == own:
                for sid in sorted(_ids(own.parent)):
                    sha = own.with_name(f"{sid}.sha")
                    h.update(sha.read_bytes() if sha.is_file() else b"-")
        except OSError:
            return "读不出"
        return h.hexdigest()[:12]

    files.sort()
    with ThreadPoolExecutor(8) as ex:
        rel = (p.relative_to(root).as_posix() for p in files)
        return dict(zip(rel, ex.map(digest, files)))


def _chapters(p: Path, lang: str) -> bytes:
    """→ 章节条在这种语言里显示的标题：中文版点过头以后再补英文标题，中文版没有变。"""
    raw = p.read_bytes()
    try:
        rows = [(r["scene"], r["title"], r.get("i18n", {}).get(lang)) for r in json.loads(raw)]  # fmt: skip
    except (ValueError, KeyError, TypeError, AttributeError):
        return raw
    return json.dumps(rows).encode()


def _layers(p: Path, lang: str) -> bytes:
    """→ 系列层在这种语言里显示的内容，和章节条一样：给系列补英文标题，中文版没有变。"""
    raw = p.read_bytes()
    try:
        data = json.loads(raw)
        for row in data["layers"]:
            row["titleI18n"] = (row.get("titleI18n") or {}).get(lang)
        data["nextI18n"] = (data.get("nextI18n") or {}).get(lang)
    except (ValueError, KeyError, TypeError, AttributeError):
        return raw
    return json.dumps(data, sort_keys=True).encode()


def _ids(audio_dir: Path) -> set[str]:
    """→ 这个目录的配音清单里有哪些句子；没有清单、读不出就是空的。"""
    try:
        text = (audio_dir / "manifest.json").read_text(encoding="utf-8")
        return {i["id"] for i in json.loads(text)}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


def moved_files(was: dict[str, str], now: dict[str, str]) -> list[str]:
    """→ 两次来源之间变了的文件。"""
    return (
        [f for f in now if f in was and now[f] != was[f]]
        + [f"{f}（新加的）" for f in now if f not in was]
        + [f"{f}（没了）" for f in was if f not in now]
    )


def draft_stamp(root: Path, lang: str) -> Path:
    """→ 草渲旁边那份来源记录：out/draft[.<lang>].src.json。"""
    return langs.render_out(root, "draft", lang).with_suffix(".src.json")


def render_draft(root: Path, lang: str, render) -> int:
    """跑草渲：记开渲那一刻的来源，渲成了才落盘；没渲成，旧草渲也不再算数。"""
    stamp = draft_stamp(root, lang)
    stamp.unlink(missing_ok=True)
    src = sources(root, lang)
    if rc := render():
        return rc
    _write_json(stamp, src)
    return 0


def _draft_problem(root: Path, lang: str, now: dict[str, str]) -> str:
    """→ 这份草渲为什么不能拿去点头；可以就是空串。"""
    draft, stamp = langs.render_out(root, "draft", lang), draft_stamp(root, lang)
    if not draft.is_file():
        return "还没有草渲"
    try:
        src = json.loads(stamp.read_text(encoding="utf-8"))
        late = moved_files(src, now)
    except (OSError, ValueError, TypeError):
        return "这份草渲不是 pipeline.py render 渲的，或者没渲完，认不出用的是哪一版画面和配音"
    return f"草渲比来源旧，开渲之后又变了：{_names(late)}" if late else ""


def approve_draft(root: Path, lang: str, said: str) -> None:
    now, rec = sources(root, lang), load(root, lang)
    if why := _draft_problem(root, lang, now):
        raise Refused(
            f"{why}。先出一份新的，抽帧 QA 过了再给用户看：\n     {_cmd(root, lang, 'render')}"
        )
    rec["draft"] = {"date": _today(), "said": said, "files": now}
    _save(root, lang, rec)
    _say(f"✅ 记下了：用户看过草渲，同意出终版，「{said}」（记在 {_rel(root, lang)}）")
    if small := _small_lines(root, lang, rec):
        _say("   文案点头之后有小改，没跟草渲一起告诉用户的话，现在补一句：", *small)


def require_draft(root: Path, lang: str, engine: str) -> int:
    """终渲前的门 → 0 放行，1 拦住。"""
    if exempt(root, lang, _voice_of(root, lang, engine)):
        return 0
    now, rec, detail = sources(root, lang), {}, _not_sketch(root)
    try:
        rec = load(root, lang)
    except Refused as e:
        detail.append(f"   {e}")
    head = f"用户还没看过这一集{_version(lang)}的草渲"
    if draft := rec.get("draft"):
        if not (late := moved_files(draft["files"], now)):
            return 0
        head = f"{_quote(draft)}，之后画面或配音又变了：{_names(late)}"
        detail += _undubbed(root, lang) or _rerecorded(root, late)
    if why := _draft_problem(root, lang, now):
        detail += [
            f"   {why}。先出一份新的，抽帧 QA 过了再给用户看：",
            f"     {_cmd(root, lang, 'render')}",
        ]
    if small := _small_lines(root, lang, rec):
        detail += ["   文案点头之后有小改，跟草渲一起告诉用户：", *small]
    _block(
        f"先不出终版：{head}",
        detail,
        "把草渲",
        [langs.render_out(root, "draft", lang)],
        _cmd(root, lang, "approve", "draft", "--said", "<用户原话>"),
    )
    return 1


# ---------------- status ----------------


def status(root: Path, lang: str, engine: str) -> tuple[list[str], list[str]]:
    """→ (文案点头的几行, 草渲点头的几行)，只读，读不出也照实写。"""
    try:
        rec = load(root, lang)
    except Refused as e:
        return [f"⚠️ {e}"], [f"⚠️ {record_path(root, lang).name} 读不出，按没点头算"]
    return _script_status(root, lang, engine, rec), _draft_status(root, lang, engine, rec)  # fmt: skip


def _script_status(root: Path, lang: str, engine: str, rec: dict) -> list[str]:
    if exempt(root, lang, engine):
        return ["草集，不用点头"]
    if not (script := rec.get("script")):
        return ["还没点头，配音会被拦"]
    try:
        todo = changes(script, spoken(root, lang))
    except Refused as e:
        return [f"{_quote(script)}，⚠️ {e}"]
    head = [f"✅ {_quote(script)}"]
    if todo:
        head = [
            f"⚠️ {_quote(script)}，之后又变了 {len(todo)} 句。记点头前先给用户看（哪些不用再问，见 02）：",
            *_show(todo, limit=None),
        ]
    if not (small := _small_lines(root, lang, rec)):
        return head
    return [*head, "     之后的小改，跟草渲一起给用户看：", *small]


def _draft_status(root: Path, lang: str, engine: str, rec: dict) -> list[str]:
    if exempt(root, lang, _voice_of(root, lang, engine)):
        return ["草集，不用点头"]
    if not (draft := rec.get("draft")):
        return ["还没点头，终渲会被拦"]
    if late := moved_files(draft["files"], sources(root, lang)):
        head = f"⚠️ {_quote(draft)}，之后又变了：{_names(late)}"
        return [head, *(_undubbed(root, lang) or _rerecorded(root, late))]
    return [f"✅ {_quote(draft)}"]


# ---------------- 写给人看的话 ----------------


def words(text: str) -> str:
    """argparse 的取值检查 → 一行话；空的、照抄占位符的不收。"""
    s = " ".join(text.split())
    if not s or "用户原话" in s or s.strip("<>") == "改了什么":
        raise argparse.ArgumentTypeError("不能空着，也不能照抄占位符")
    return s


def _today() -> str:
    return time.strftime("%Y-%m-%d")


def _say(*lines: str) -> None:
    print("\n".join(lines), flush=True)


def _rel(root: Path, lang: str) -> str:
    return record_path(root, lang).relative_to(root).as_posix()


def _cmd(root: Path, lang: str, *args: str) -> str:
    head = ["uv", "run", "--no-project", str(PIPELINE), "--project", str(root)]
    return shlex.join([*head, *args, "--lang", lang])


def _quote(part: dict) -> str:
    return f"{part['date']} 点过头，「{part['said']}」"


def _version(lang: str) -> str:
    return "" if lang == langs.PRIMARY else f" {lang} 版"


def _names(what: list[str]) -> str:
    more = f" 等 {len(what)} 处" if len(what) > SHOWN else ""
    return "、".join(what[:SHOWN]) + more


def _not_sketch(root: Path) -> list[str]:
    """拦住时头部却写着草集的，说一句为什么。"""
    if is_sketch(root):
        return ["   头部写着草集，但只有主语言、edge 配音的版本不用点头，这一版不是。"]
    if any("草集" in t and not SKETCH_RE.match(t) for t in _tiers(root)):
        return [
            "   档位那一行写着草集，但没认作草集（多半是还提到了正集、大集或升档），按正集拦；"
            "真是草集就只写「草集」。"
        ]
    return []


def _recorded(root: Path) -> bool:
    """这一集有没有 archify 录屏：录屏本身不进 Git，记录它的 json 进。"""
    return any((root / "video" / "public" / "archify").glob("*.json"))


def _undubbed(root: Path, lang: str) -> list[str]:
    """→ 换了 clone、还没重配音时说一句先做什么。"""
    if langs.manifest(root, lang).is_file():
        return []
    if _recorded(root):
        return ["     配音和录屏不进 Git，这里还没有：先重跑 tts、重录 archify。录屏重录出来和原来的不一样，要重出草渲给用户看。"]  # fmt: skip
    return ["     配音不进 Git，这里还没有：先重跑 tts。别的没动过，点过的头就还算数。"]


def _rerecorded(root: Path, late: list[str]) -> list[str]:
    """→ 变的里有录屏时说一句：不是谁改了画面，也得重新给用户看。"""
    shots = ("video/public/archify/", "video/src/archify.manifest.ts")
    if not (_recorded(root) and any(f.startswith(shots) for f in late)):
        return []
    return ["     变的里有录屏：录屏重录一次就和原来的不一样，要重出草渲给用户看。"]


def _nums(text: str) -> str:
    return "、".join(numbers(text)) or "没有数字"


def _show(todo: list[Change], limit: int | None = SHOWN) -> list[str]:
    out = []
    for c in todo[:limit]:
        out.append(f"   {c.kind} {c.id}")
        if c.was and c.was != c.now:
            out.append(f"     原来：{c.was}")
        if c.now:
            out.append(f"     现在：{c.now}")
    if limit is not None and len(todo) > limit:
        out.append(f"   还有 {len(todo) - limit} 句，status 里全列着")
    return out


def _small_lines(root: Path, lang: str, rec: dict) -> list[str]:
    """→ 小改逐句列出来，跟草渲一起给用户看过的标一句。"""
    try:
        small = small_edits(rec.get("script"), spoken(root, lang))
    except Refused:
        return []
    return [
        line
        for c in small
        for line in (
            f"     {c.id}（{c.why}）",
            f"       原来：{c.was}",
            f"       现在：{c.now}",
        )
    ]


def _see_rules() -> str:
    return f"   哪些话算、机器门逼出来的小改怎么记：{RULES}「停下来给用户看」"


def _block(
    head: str,
    detail: list[str],
    what: str,
    show: list[Path],
    cmd: str,
    tail: list[str] | None = None,
) -> None:
    _say(
        "",
        f"❌ {head}。",
        *detail,
        f"   到这里停下来，{what}发给用户看，等用户回话。完整路径：",
        *(f"     {p}" for p in show),
        "   用户看过、同意了，再跑这条，引号里换成用户的原话：",
        f"     {cmd}",
        "   没问过就别跑，也别替用户编一句。派活时说的「做成视频」「改完出终版」「不用给我看」不算，那时用户还没看到这一版。",
        *(tail or []),
        _see_rules(),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="配音前问一句：这版文案用户点过头没有")
    ap.add_argument("--project", required=True, type=Path, help="分集工程根")
    ap.add_argument("--lang", default=langs.PRIMARY, choices=list(langs.LANGS))
    ap.add_argument("--engine", required=True, help="这次用哪个引擎配音")
    args = ap.parse_args()
    return require_script(args.project.resolve(), args.lang, args.engine)


if __name__ == "__main__":
    sys.exit(main())
