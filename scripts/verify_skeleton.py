#!/usr/bin/env python3
"""骨架漂移门——把 references/08 的纸面义务变成秒级机器判据。

此前「A 档改任何一处须同步并验 md5 唯一」是散文规范，**从未被执行过一次**：
实测 Main.tsx 有注释/换行漂移（两旧集落后于两新集）、cards.tsx 裂成 3-vs-1，
都是在无人察觉中发生的。

两条不变量（依据 references/08 的「义务限于同一系列内」）：
  I1 系列内一致：同一 series 的各集，frozen 文件哈希必须唯一
  I2 模板不过期：baselineOf 指定的系列必须与 assets/video-skeleton 一致
      —— 单集系列的 I1 是空条件（无比较对象），故 I2 不可省

双引擎：每集按 pipeline.toml 的 `[render] engine`（缺键 = remotion）各对各的模板
（engines.TEMPLATES），I1 按（系列, 引擎）分组。全 Remotion 工作区的输出与单引擎
时代逐字相同：引擎相关的行只在出现非 remotion 集或引擎声明有误时才打印。

两者**共用同一个逃逸口**（工作区 vibe-video.toml 的 `[[skeleton.drift]]`，格式见
skeleton.toml「合法偏离登记」节，判定见 exempt()）：语义不一致
会让单集系列拿不到文档承诺的豁免（I1 放行、I2 仍红，登记者无路可走）。豁免按
指纹钉住，偏离内容一变即报 DRIFT-CHANGED——否则「登记一次、永久免检」。

第二个逃逸口是 `[[skeleton.generation]]`（见 skeleton.toml「骨架分代」节）：一次模板
升级 = 一代，花名册集「整组停在旧代」是合法态（I1/I2 免报、打 INFO），但组内
新旧混杂（半同步）计入未登记（GENERATION-MIXED）——只换部分文件 tsc 必红。
drift 与 generation 重叠时 drift 优先：特有偏离比代际滞后更需要盯。

本档**只报告不阻塞**（退出码恒 0，除非 --strict）：转阻塞前须先把既有漂移登记
或收敛，否则第一次运行就红，而一个「一上线就红」的门只会被立刻关掉。

`--project` 只查一集：没有同侪可比，参照直接取该集引擎的模板（等于只留 I2），登记与
分代豁免照旧生效；别的集的漂移、孤儿目录与各代汇总都不打。

用法：
  uv run --no-project $T/scripts/verify_skeleton.py            # 报告
  uv run --no-project $T/scripts/verify_skeleton.py --strict    # 有未登记漂移即退出码 1
  uv run --no-project $T/scripts/verify_skeleton.py --strict --project $P   # 只查这一集
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import engines  # noqa: E402
import paths  # noqa: E402 - SKILL 模块级、WORKSPACE 惰性解析

TEMPLATE = engines.TEMPLATES[engines.DEFAULT]
SKELETON_TOML = TEMPLATE / "skeleton.toml"
#: 登记表键：条目指向具体集（内容），只许住工作区 vibe-video.toml 的 [skeleton]。
REGISTRY_KEYS = ("drift", "generation")
#: skill 侧 skeleton.toml 禁现的顶层键：旧表名 + 照抄工作区示例的 skeleton 前缀形态。
LEAK_KEYS = (*REGISTRY_KEYS, "skeleton")
#: 受门档位（seeded 不设门）。
GATED_CLASSES = ("frozen", "overridable", "regioned", "structured")
#: 登记指纹的合法形态：12 位 hex（口径随档位，见 fingerprint()）或整文件退役哨兵。
FP_RE = re.compile(r"[0-9a-f]{12}")
ABSENT = "缺失"

#: Main.tsx 的每集内容：场景 import 行 + SCENE_COMPONENTS 注册表条目。
#: 用归一化而非插入标记注释——后者要改动 4 个已发布集的 A 档邻近文件。
SCENE_IMPORT_RE = re.compile(r"^\s*import\s*\{[^}]*\}\s*from\s*'\./scenes/[^']+';\s*$")
REGISTRY_ENTRY_RE = re.compile(r"^\s*P\d+:\s*\w+,\s*$")


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()[:12]


def normalize_main(text: str) -> str:
    """剥掉 Main.tsx 的每集内容，留下承重 boilerplate。"""
    keep = [
        ln
        for ln in text.split("\n")
        if not SCENE_IMPORT_RE.match(ln) and not REGISTRY_ENTRY_RE.match(ln)
    ]
    return "\n".join(keep)


def structured_package(text: str) -> str:
    """package.json 的受门子集：忽略 name/description，门住依赖与脚本。"""
    d = json.loads(text)
    return json.dumps(
        {k: d.get(k) for k in ("dependencies", "devDependencies", "scripts", "pnpm")},
        ensure_ascii=False,
        sort_keys=True,
    )


def template_source(rel: str, template: Path = TEMPLATE) -> Path:
    """模板侧路径：`.tmpl` 是唯一例外——scaffold 渲染前后的同构性由 scaffold.py
    保证（frozen 档字节直拷、structured 档只比结构键），故比对时读渲染前原文。
    structured 的占位符 {{SLUG}}/{{TITLE}} 恰在被忽略的 name/description 里，
    json 解析不受影响；frozen 档无 .tmpl 文件，此回退对它不生效。"""
    plain = template / rel
    if plain.is_file() or not (template / f"{rel}.tmpl").is_file():
        return plain
    return template / f"{rel}.tmpl"


def fingerprint(path: Path, rel: str, cls: str) -> str | None:
    if not path.is_file():
        return None
    if cls == "regioned":
        return hashlib.md5(
            normalize_main(path.read_text(encoding="utf-8")).encode()
        ).hexdigest()[:12]
    if cls == "structured":
        return hashlib.md5(
            structured_package(path.read_text(encoding="utf-8")).encode()
        ).hexdigest()[:12]
    return md5(path)


#: 登记表类型：(episode, path) → (reason, fingerprint)
Registry = dict[tuple[str, str], tuple[str, str]]


class Generation(NamedTuple):
    """工作区的 [[skeleton.generation]]（原子组旧代豁免，见 skeleton.toml「骨架分代」节）。

    legacy 键为受门相对路径、值为上一代指纹（12 位 hex 或「缺失」哨兵，口径与
    档位一致：frozen/structured 取原指纹、regioned 取归一化后指纹）。"""

    id: str
    reason: str
    episodes: frozenset[str]
    legacy: dict[str, str]


def gen_owner(generations: list[Generation], slug: str, rel: str) -> Generation | None:
    """→ 该集该文件所属的分代；None = 非分代管辖。

    多代并存时取首个声明代（现存各代文件面互不相交，按文件即可唯一归属；同一
    文件跨代叠加时最旧的代先退役）。episodes 是显式花名册——不在册的集（新集、cp -r 复制集）天然
    不命中，豁免不随复制传播。
    """
    for g in generations:
        if slug in g.episodes and rel in g.legacy:
            return g
    return None


def generation_hit(generations: list[Generation], slug: str, rel: str, fp: str) -> bool:
    """旧代豁免：花名册集的文件指纹 == 该代登记值（含「缺失」哨兵）⇒ 合法旧代。

    调用方须先过 drift 登记（exempt / DRIFT-CHANGED）——drift 钉的是该集特有
    偏离，优先级高于代豁免：某文件被 drift 钉住其它指纹时按 drift 语义处理，
    代豁免不兜底。
    """
    g = gen_owner(generations, slug, rel)
    return g is not None and g.legacy[rel] == fp


def exempt(registry: Registry, slug: str, rel: str, fp: str) -> bool:
    """该集该文件的**当前**指纹是否被登记表放行。

    登记了但指纹已变 → 不放行，由调用方报 DRIFT-CHANGED：这正是「豁免随偏离
    内容改变而自动失效」的落点。fingerprint 必填由 registry_problems() 载入期执法。
    """
    hit = registry.get((slug, rel))
    return hit is not None and hit[1] == fp


def _tables(reg: dict, key: str, out: list[str]) -> list[dict]:
    """→ `[[skeleton.<key>]]` 条目；写成单表或非表数组即记一处问题并返回空。"""
    items = reg.get(key, [])
    if isinstance(items, list) and all(isinstance(x, dict) for x in items):
        return items
    out.append(f"skeleton.{key} 须写成 [[skeleton.{key}]] 数组表")
    return []


def _fp_problem(fp: object) -> str | None:
    if fp is None:
        return "缺 fingerprint（不钉指纹 = 该文件此后任何改动永久免检）"
    if fp != ABSENT and not (isinstance(fp, str) and FP_RE.fullmatch(fp)):
        return f"指纹 {fp!r} 非法（应为 12 位 hex 或「{ABSENT}」哨兵）"
    return None


def registry_problems(reg: dict, classes: dict[str, list[str]]) -> list[str]:
    """工作区登记的格式校验 → 问题清单（空 = 合法）。

    登记住工作区后本仓测试管不到它，策略须在载入期执法：不钉指纹的 drift 与登记成
    当代模板值的 legacy 都是永真豁免；不在受门档位的路径无从按档位口径比对（多为
    模板已移除该文件，条目作废）。"""
    gated = {rel: cls for cls in GATED_CLASSES for rel in classes.get(cls, [])}
    out: list[str] = []
    seen: set[tuple[str, str]] = set()
    for i, d in enumerate(_tables(reg, "drift", out), 1):
        key = (d.get("episode"), d.get("path"))
        where = f"[[skeleton.drift]] 第 {i} 条（{key[0]} / {key[1]}）"
        if not (isinstance(key[0], str) and key[0].strip()):
            out.append(f"{where}：缺 episode")
        if key[1] not in gated:
            out.append(f"{where}：path 不在受门档位")
        if msg := _fp_problem(d.get("fingerprint")):
            out.append(f"{where}：{msg}")
        if not str(d.get("reason", "")).strip():
            out.append(f"{where}：缺 reason（偏离原因 + 撤销条件）")
        if key in seen:
            out.append(f"{where}：与前条重复（同集同文件只许一条）")
        seen.add(key)
    for i, g in enumerate(_tables(reg, "generation", out), 1):
        where = f"[[skeleton.generation]] 第 {i} 条（{g.get('id')}）"
        if not (str(g.get("id", "")).strip() and str(g.get("reason", "")).strip()):
            out.append(f"{where}：缺 id / reason")
        eps = g.get("episodes")
        if not (isinstance(eps, list) and eps and all(isinstance(e, str) for e in eps)):
            out.append(f"{where}：episodes 花名册须为非空字符串数组")
        legacy = g.get("legacy")
        if not (isinstance(legacy, dict) and legacy):
            out.append(f"{where}：缺 [skeleton.generation.legacy] 指纹表")
            continue
        for rel, fp in legacy.items():
            if rel not in gated:
                out.append(f"{where}：legacy {rel} 不在受门档位")
            elif msg := _fp_problem(fp):
                out.append(f"{where}：legacy {rel} {msg}")
            elif fp == fingerprint(template_source(rel), rel, gated[rel]):
                out.append(f"{where}：legacy {rel} 等于当前模板指纹（永真豁免）")
    return out


def engine_skeletons() -> dict[str, dict]:
    """→ {引擎: skeleton.toml}；模板未落地的引擎不在表内（声明它的集按缺模板点名）。"""
    return {
        eng: tomllib.loads((t / "skeleton.toml").read_text(encoding="utf-8"))
        for eng, t in engines.TEMPLATES.items()
        if (t / "skeleton.toml").is_file()
    }


def union_classes(skels: dict[str, dict]) -> dict[str, list[str]]:
    """→ 各引擎受门档位的并集：工作区登记表的路径校验面（两份模板共有的路径
    档位须一致，由 tests/test_skeleton.py 钉住）。"""
    out: dict[str, list[str]] = {}
    for skel in skels.values():
        for cls, rels in skel["classes"].items():
            bucket = out.setdefault(cls, [])
            bucket.extend(r for r in rels if r not in bucket)
    return out


def load_registry(skels: dict[str, dict]) -> dict:
    """→ 工作区 vibe-video.toml 的 [skeleton] 表；文件/表缺失 = 无登记（新工作区默认态）。

    登记指向具体集（内容），随内容走而不随模板分发：skill 侧 skeleton.toml 出现
    登记键即大声退出——静默忽略会让登记者以为已豁免，合并两处则是 split-brain。
    工作区登记格式不合法同样大声退出（判据见 registry_problems）。"""
    for eng, skel in skels.items():
        _refuse_skill_side_registry(skel, engines.TEMPLATES[eng] / "skeleton.toml")
    ws_toml = paths.WORKSPACE / "vibe-video.toml"
    if not ws_toml.is_file():
        return {}
    reg = tomllib.loads(ws_toml.read_text(encoding="utf-8")).get("skeleton", {})
    if problems := registry_problems(reg, union_classes(skels)):
        sys.exit(
            f"FAIL: {ws_toml} 的 [skeleton] 登记不合法（{len(problems)} 处）：\n  · "
            + "\n  · ".join(problems)
            + "\n  格式见 skeleton.toml「合法偏离登记」「骨架分代」两节；"
            "指纹当前值先移出该条目跑一次本门，取报告里的 12 位值"
        )
    return reg


def _refuse_skill_side_registry(skel: dict, toml_path: Path) -> None:
    """skill 侧 skeleton.toml 出现登记键即大声退出（理由见 load_registry）。"""
    if leaked := [k for k in LEAK_KEYS if k in skel]:
        how = []
        if old := [k for k in leaked if k in REGISTRY_KEYS]:
            how.append(
                f"{old} 为旧表名：移入后加 skeleton. 前缀（[[drift]] → "
                "[[skeleton.drift]]、[generation.legacy] → [skeleton.generation.legacy]）"
                "，字段不变"
            )
        if "skeleton" in leaked:
            how.append("[skeleton.*] 已是工作区写法：整段原样移入，勿再加前缀")
        sys.exit(
            f"FAIL: {toml_path} 含登记表 {leaked}——合法偏离登记在工作区 "
            "$W/vibe-video.toml 的 [[skeleton.drift]] / [[skeleton.generation]]（"
            + "；".join(how)
            + "；格式见 skeleton.toml「合法偏离登记」节），skill 模板不携带集名"
        )


def main() -> int:
    ap = argparse.ArgumentParser(description="骨架漂移门（默认只报告）")
    ap.add_argument("--strict", action="store_true", help="有未登记漂移即退出码 1")
    ap.add_argument(
        "--project",
        type=Path,
        metavar="工程根",
        help="只查这一集（series.json 登记过的分集工程根）；别的集的漂移不报",
    )
    args = ap.parse_args()

    skels = engine_skeletons()
    baseline_series = skels[engines.DEFAULT].get("baselineOf")
    reg = load_registry(skels)
    #: 登记表 → (reason, fingerprint)。**指纹钉住的是「已知的那处偏离」**：
    #: 不带指纹的豁免以 (episode, path) 为键无条件放行，于是该文件此后对任何改动
    #: 都永久免检——而 Main.tsx 恰是每集都要动的文件，等于把最该看的地方蒙上。
    #: 故指纹必填（载入期执法）：豁免在偏离内容改变时自动失效（同 `# type: ignore[code]`
    #: 只豁免指定错误码，而非整行）；登记里写的「撤销条件」也随之成为机器判据。
    registered: Registry = {
        (d["episode"], d["path"]): (d["reason"], d["fingerprint"])
        for d in reg.get("drift", [])
    }
    #: 分代登记（[[skeleton.generation]]）：花名册集「整组停在旧代」的合法态。与 drift
    #: 的分工——drift 钉**该集特有**偏离（一集一文件一指纹），generation 钉**模板
    #: 升级遗留**的整组旧代（一次升级一代、一组文件一组指纹）；两者重叠时 drift
    #: 优先（特有偏离比代际滞后更需要盯）。
    generations: list[Generation] = [
        Generation(
            id=str(g["id"]),
            reason=str(g.get("reason", "")),
            episodes=frozenset(g.get("episodes", [])),
            legacy=dict(g.get("legacy", {})),
        )
        for g in reg.get("generation", [])
    ]
    series_list = json.loads(
        (paths.WORKSPACE / "series.json").read_text(encoding="utf-8")
    )["seriesList"]

    known_ids = {s["id"] for s in series_list}
    if baseline_series and baseline_series not in known_ids:
        # 新工作区首集自建基线是合法形态（README §骨架纪律），但模板时新性
        # （I2）此刻无人担保——点名而非静默，首集登记后该 WARN 自然消失。
        print(
            f"  ⚠️  baselineOf 系列 {baseline_series!r} 不在本工作区 series.json："
            "模板时新性暂无担保（新工作区首个系列落成后自愈）"
        )

    only = paths.registered_episode(args.project, series_list) if args.project else None
    if only:
        series_list = [
            {**s, "episodes": [only]} for s in series_list if only in s["episodes"]
        ]

    gated_of = {
        eng: [(rel, cls) for cls in GATED_CLASSES for rel in sk["classes"].get(cls, [])]
        for eng, sk in skels.items()
    }
    gated = gated_of[engines.DEFAULT]

    #: 每集引擎：取值域外、或声明了模板未落地的引擎，单独点名并计入未登记，
    #: 不拿去比任何模板（拿 Remotion 模板比只会刷一屏「缺失」掩盖真因）。
    #: pipeline.toml 解析不了的集另列（TOML），不算漂移，但 --strict 照样失败。
    engine_of: dict[str, str] = {}
    engine_problems: list[str] = []
    broken_toml: list[str] = []
    for s in series_list:
        for e in s["episodes"]:
            root = paths.WORKSPACE / e.get("path", f"episodes/{e['slug']}")
            try:
                eng = config.render_engine(root)
            except config.ConfigSyntaxError as err:
                broken_toml.append(f"{e['slug']}：{err}")
                continue
            except ValueError as err:
                engine_problems.append(f"{e['slug']}：{err}")
                continue
            if eng not in skels:
                engine_problems.append(
                    f"{e['slug']}：render.engine = {eng!r}，"
                    f"模板 {engines.TEMPLATES[eng]} 未落地"
                )
                continue
            engine_of[e["slug"]] = eng

    unregistered = 0
    #: (代 id, slug) → {rel: 'new' | 'old'}：分代状态收集——GENERATION-MIXED
    #: 判定与每代汇总的数据面。drift 放行的非模板文件同样计 'old'（它仍是本代
    #: 原子组的成员，漏计则半同步对 drift 集隐身），但不打旧代 INFO（特有偏离
    #: 优先，报告归 drift 语义）；既非当代模板、亦非登记旧代或 drift 放行的文件
    #: 走普通 DRIFT 路径，不入表。
    gen_states: dict[tuple[str, str], dict[str, str]] = {}
    head = f">> 骨架漂移门 · 模板 {TEMPLATE} · 受门 {len(gated)} 文件"
    for eng in [e for e in skels if e != engines.DEFAULT and e in engine_of.values()]:
        head += f"\n   {eng} 集模板 {engines.TEMPLATES[eng]} · 受门 {len(gated_of[eng])} 文件"
    print(head + "\n")
    for msg in engine_problems:
        unregistered += 1
        print(f"    ENGINE {msg}")
    for msg in broken_toml:
        print(f"    TOML {msg}（该集跳过骨架比对）")

    for series in series_list:
        all_eps = [e["slug"] for e in series["episodes"]]
        #: 集工程根按 series.json `path` 字段解析（I-081）：一级系列子文件夹
        #: （episodes/<组>/<集目录>）经它登记；缺省回退平面惯例 episodes/<slug>
        #: （存量清单兼容）。旧口径直拼 episodes/<slug> 对嵌套集全数落空、
        #: 齐刷 STALE 假报（改动前实测单集 28 处）。
        dir_of = {
            e["slug"]: paths.WORKSPACE / e.get("path", f"episodes/{e['slug']}")
            for e in series["episodes"]
        }
        tag = " [模板基线]" if series["id"] == baseline_series else ""
        size = f"只查 {only['slug']}" if only else f"{len(all_eps)} 集"
        print(f"  系列 {series['id']}（{size}）{tag}")
        groups = [
            (eng, [s for s in all_eps if engine_of.get(s) == eng])
            for eng in skels
            if any(engine_of.get(s) == eng for s in all_eps)
        ]
        if len(groups) > 1:
            mix = " / ".join(f"{eng} {len(g)} 集" for eng, g in groups)
            print(
                f"    ⚠️  系列内混用引擎（{mix}）：路由协议 R1 规定系列内引擎固定，"
                "owner 显式指定时可保留；各组分别比对各自模板"
            )
        for engine, eps in groups:
            if engine != engines.DEFAULT:
                print(f"    引擎 {engine}（{len(eps)} 集）")
            is_baseline = series["id"] == skels[engine].get("baselineOf")
            tmpl_root = engines.TEMPLATES[engine]
            for rel, cls in gated_of[engine]:
                tmpl_path = template_source(rel, tmpl_root)
                tmpl_fp = fingerprint(tmpl_path, rel, cls)
                fps = {
                    slug: fingerprint(dir_of[slug] / rel, rel, cls) or "缺失"
                    for slug in eps
                }

                # 分代状态收集 + 旧代可见性：独立于 I1 参照系——纯旧代系列里旧代指纹
                # 恰是系列多数（I1 对它无话可说），旧代集仍须在报告里点名（INFO），
                # 否则「13 集都停在旧代」会静默得像一切如常。旧代集在 I2 参照系选择
                # 中同样静默（见下），这份 INFO 是唯一的逐集可见性。
                for slug in eps:
                    g = gen_owner(generations, slug, rel)
                    if g is None:
                        continue
                    if fps[slug] == tmpl_fp:
                        gen_states.setdefault((g.id, slug), {})[rel] = "new"
                    elif (slug, rel) in registered:
                        if exempt(registered, slug, rel, fps[slug]):
                            gen_states.setdefault((g.id, slug), {})[rel] = "old"
                    elif fps[slug] == g.legacy[rel]:
                        gen_states.setdefault((g.id, slug), {})[rel] = "old"
                        print(
                            f"    INFO  {rel} · {slug} 停在旧代 {g.id}（重渲时整组同步）"
                        )

                seen: dict[str, list[str]] = {}
                for slug, fp in fps.items():
                    seen.setdefault(fp, []).append(slug)

                # 参照系：优先取模板指纹，其次取系列内多数——否则「与某人不一致」
                # 会把符合模板的多数集反过来报成偏离方（判据必须有方向）。
                # 只查一集时没有「多数」可取，参照恒为模板。
                if tmpl_fp and (only or tmpl_fp in seen):
                    ref = tmpl_fp
                else:
                    ref = max(seen, key=lambda k: (len(seen[k]), k))

                # I1：系列内一致（相对参照系）
                for fp, slugs in sorted(seen.items()):
                    if fp == ref:
                        continue
                    for slug in slugs:
                        if exempt(registered, slug, rel, fp):
                            continue
                        if (slug, rel) in registered:  # 登记在册但指纹已变
                            unregistered += 1
                            print(
                                f"    DRIFT-CHANGED {rel} · {slug} 现为 {fp}，"
                                f"登记的是 {registered[(slug, rel)][1]}"
                                f" —— 偏离内容已变，豁免失效：请复核后更新 $W/vibe-video.toml"
                                " 的 [[skeleton.drift]]"
                            )
                            continue
                        if generation_hit(generations, slug, rel, fp):
                            # 整组停在旧代：合法态（逐文件 INFO 已在上方状态收集中
                            # 打过）；半同步的原子性执法在主循环后的 GENERATION-MIXED。
                            continue
                        if cls == "overridable":
                            print(f"    INFO  {rel} · {slug} 行使了覆写许可（{fp}）")
                            continue
                        unregistered += 1
                        print(f"    DRIFT {rel} · {slug}（{fp}）≠ 参照（{ref}）")

                # I2：模板不过期 / 不被绕过。每个引擎一份模板，I2 对各引擎组全量执法：
                # 每集的 frozen 指纹必须等于本引擎模板，除非登记为漂移。只对基线系列执法的
                # 初版被自己的正控击穿——单集系列的 I1 是空条件（无同侪可比较），
                # 非基线的单集系列就完全落进了盲区。
                # I2 同样尊重逃逸口：全部偏离集都已登记时不报 STALE。否则**单集系列**
                # 拿不到文档承诺的豁免——I1 放行、I2 仍红，登记者无路可走（I1 的
                # 空条件性质正是 I2 存在的理由，两者对逃逸口的语义必须一致）。
                # 同理 I2 必须**尊重档位**：`overridable` 的覆写许可在 I1 只换来 INFO，
                # 若 I2 仍判 STALE，则「全系列都行使许可」——而**单集系列行使一次即是**
                # ——会让 --strict 变红，逼人为一次合法覆写去登记 [[skeleton.drift]]，等于把
                # 档位声明的许可撤回一半（timing.json 恰是文档鼓励「改节奏只动 JSON」
                # 的那个文件，claude-code-explained 今天恰是单集系列）。
                unreg = [
                    s
                    for s in eps
                    if not exempt(registered, s, rel, fps[s])
                    and not generation_hit(generations, s, rel, fps[s])
                ]
                stale = cls != "overridable" and tmpl_fp and tmpl_fp not in seen
                if stale and unreg and not only:  # 只查一集时 I1 已拿模板比过
                    unregistered += 1
                    scope = "基线系列" if is_baseline else "系列"
                    print(
                        f"    STALE {rel} · {scope} {series['id']} 无一集匹配模板"
                        f"（模板 {tmpl_fp}，实际 {sorted(seen)}；未登记 {unreg}）"
                    )

    # 孤儿工程：scaffold 出来但忘了登记 series.json 的目录。这类目录对
    # check_series（只遍历 series.json）与本门（同）**双向不可见**——脚手架
    # 让新建变便宜之后，这个缺口才真正需要堵。阻塞执法在 check_series.py
    # 规则 4（未登记且 narration.md 已落盘即 FAIL，且分级触发以免死锁，判据
    # 与死锁分析见其 rule_manifest_integrity）；本门保持 WARN——漂移门的
    # 职责是骨架一致性，登记是清单问题，只在报告里点名即可。
    registered_slugs = {e["slug"] for s in series_list for e in s["episodes"]}

    def _looks_like_episode(p: Path) -> bool:
        """集工程目录判型：video/ 或 script/ 任一在场（scaffold 两件必落其一）。"""
        return (p / "video").is_dir() or (p / "script").is_dir()

    #: 一级系列子文件夹（I-081）：组目录下探一层，未登记集照常点名；组目录
    #: 自身不点名（布局容器而非工程，旧口径会把它当孤儿假报）。判型先于
    #: 名字判重（I-090）：组目录与已登记 slug 同名时不按名字豁免下钻。
    orphans: list[str] = []
    episodes_root = paths.WORKSPACE / "episodes"
    if episodes_root.is_dir() and not only:
        for p in sorted(episodes_root.iterdir()):
            if not p.is_dir():
                continue
            if _looks_like_episode(p):
                if p.name not in registered_slugs:
                    orphans.append(p.name)
            else:
                orphans.extend(
                    q.name
                    for q in sorted(p.iterdir())
                    if q.is_dir()
                    and q.name not in registered_slugs
                    and _looks_like_episode(q)
                )
        orphans.sort()
    if orphans:
        print(
            f"\n  ⚠️  未登记到 series.json 的工程目录（阻塞门在 check_series.py 规则4；"
            f"narration.md 落盘后该处 FAIL）：{orphans}"
        )

    # GENERATION-MIXED（原子性执法）：花名册集的分代文件**新旧混杂**——半同步集
    # tsc 必红（只拷新 Main 不拷 i18n.tsx，import 当场断），且这种形态对 I1/I2 都
    # 可能静默（单集系列里新代指纹恰是唯一参照）。整组同步或整组回退二选一，
    # 半同步计入未登记。
    for (gid, slug), states in sorted(gen_states.items()):
        if "new" in states.values() and "old" in states.values():
            unregistered += 1
            news = sorted(r for r, v in states.items() if v == "new")
            olds = sorted(r for r, v in states.items() if v == "old")
            print(
                f"    GENERATION-MIXED {gid} · {slug}：分代文件新旧混杂"
                f"（新代 {news} / 旧代 {olds}）"
                "——只换部分文件 tsc 必红，须整组同步或整组回退"
            )

    # 每代一行汇总：旧代集在 I1 参照系选择与 I2 判定中均为静默（合法态不报警），
    # 但「还有几集停在上一代」是重渲排期要读的信号，须可见（roster 总数含不在
    # 本工作区的集；状态只统计 series.json 可见集）。
    if generations and not only:
        print()
        for g in generations:
            states_of = {
                slug: st for (gid, slug), st in gen_states.items() if gid == g.id
            }
            synced = sum(1 for st in states_of.values() if set(st.values()) == {"new"})
            lagging = sum(
                1
                for st in states_of.values()
                if "old" in st.values() and "new" not in st.values()
            )
            print(
                f"  代 {g.id}：roster {len(g.episodes)} 集 · 已同步 {synced} · "
                f"停旧代 {lagging}（重渲时整组同步）"
            )

    #: 登记随工作区走，全部列出；指向 series.json 未知集的条目是陈旧豁免（集已
    #: 改名/下线），点名而不计入未登记（exempt() 以 slug 为键，未知 slug 天然不命中）。
    known_slugs = {e["slug"] for s in series_list for e in s["episodes"]}
    listed = {k: v for k, v in registered.items() if not only or k[0] in known_slugs}
    if listed:
        print("\n  已登记的合法偏离（逃逸口必须存在，但必须被记录）：")
        for (slug, rel), (why, pin) in sorted(listed.items()):
            stale = "" if slug in known_slugs else "  ⚠️ 不在 series.json：陈旧登记"
            print(f"    · {slug} / {rel}  [指纹 {pin}]{stale}\n        {why}")

    print(
        f"\n>> 未登记漂移 {unregistered} 处"
        + (f"；pipeline.toml 解析失败 {len(broken_toml)} 集" if broken_toml else "")
        + (
            "（--strict 下会失败）"
            if (unregistered or broken_toml) and not args.strict
            else ""
        )
    )
    return 1 if (args.strict and (unregistered or broken_toml)) else 0


if __name__ == "__main__":
    sys.exit(main())
