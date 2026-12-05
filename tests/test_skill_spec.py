"""SKILL.md 与 Agent Skills 规范的合规执法（I-008）。

规范来源：agentskills.io/specification、官方参考校验器 skills-ref（strictyaml 解析）、
Anthropic skill authoring best practices。本文件不引入 YAML 依赖（不变量 14），改用一个
**比 strictyaml 更严**的单行子集解析器：本解析器接受的 frontmatter，strictyaml 与 PyYAML
都按同一语义解析；flow style、块标量、隐式类型一律拒收。之所以宁严勿宽：Claude Code 遇
YAML 解析失败会静默丢弃全部 frontmatter（description 退化为正文首行，自动触发失效），
而迁移前的 flow-style metadata 正是被 skills-ref 拒收的形态。

覆盖：
  1. frontmatter 语法子集 + 字段 ⊆ 规范六字段 + 各字段约束（含迁移前形态的回归用例）
  2. name 与安装目录名（包装器解析器里的 skills/<name>）一致
  3. 正文体量预算 + 加载期替换/执行标记禁令
  4. 长参考文档（>100 行）须有目录行
  5. evals/ 结构合法
  6. 全仓 Markdown 相对链接可达（迁移安全网，补 test_docs_paths 受检面之外的文档）
  6b. 全仓文本产物无人工占位（需人工决策走交互请求，不在产物里留占位，I-060 追记）
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from paths import skill_root
from helpers import lines_with as _lines_with  # noqa: E402

SKILL_ROOT = skill_root()
SKILL_MD = SKILL_ROOT / "SKILL.md"

#: 规范定义的全部顶层字段；其余键 skills-ref 与 claude.ai / API 上传均硬失败。
SPEC_FIELDS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
#: 规范上限（skills-ref 常量 MAX_SKILL_NAME_LENGTH / MAX_DESCRIPTION_LENGTH /
#: MAX_COMPATIBILITY_LENGTH）。
NAME_MAX, DESCRIPTION_MAX, COMPATIBILITY_MAX = 64, 1024, 500
#: Anthropic 平台保留词（name 不得包含）。
RESERVED_WORDS = ("anthropic", "claude")
#: 规范建议正文 <500 行且 <5000 token。按汉字约 1.3 token/字、其余约 3.2 字符/token
#: 估算，当前中英比例下 8000 字符约 4.9k token，恰在建议线内。
BODY_MAX_CHARS, BODY_MAX_LINES = 8000, 500
#: Anthropic best practices：超过 100 行的参考文件须有目录（防只预览前若干行漏看）。
TOC_THRESHOLD_LINES = 100
TOC_PREFIX = "**目录**："

KEY_RE = re.compile(r"^([a-z][a-z0-9-]*):(?: (.*))?$")
SUBKEY_RE = re.compile(r"^  ([a-z][a-z0-9_-]*): (.*)$")
DQ_RE = re.compile(r'^"((?:[^"\\]|\\.)*)"$')
#: YAML 普通标量不得以这些指示符开头（否则被解析为序列/映射/锚点/块标量等）。
PLAIN_BAD_START = set("-?:,[]{}#&*!|>'\"%@`")
#: YAML 1.1 隐式类型字面量：PyYAML 读成布尔/空/数字，strictyaml 读成字符串——两边语义
#: 分叉，普通标量里一律拒收（需要时加双引号）。
IMPLICIT_TYPE_RE = re.compile(
    r"^(?:true|false|yes|no|on|off|null|~|[-+]?(?:\d[\d_]*)?\.?\d+(?:e[-+]?\d+)?)$",
    re.I,
)


def _scalar(raw: str, where: str) -> str:
    """单行标量：双引号串，或不含 YAML 结构记号的普通标量。"""
    if m := DQ_RE.match(raw):
        return m.group(1)
    assert raw, f"{where}: 值为空"
    assert raw[0] not in PLAIN_BAD_START, (
        f"{where}: 普通标量以 YAML 指示符 {raw[0]!r} 开头（flow style / 块标量 / "
        "锚点等不在允许子集内，需要时整体加双引号）"
    )
    assert ": " not in raw and " #" not in raw and not raw.endswith(":"), (
        f"{where}: 普通标量含 ASCII ': ' 或 ' #'（YAML 会误解析为映射或注释）"
    )
    assert not IMPLICIT_TYPE_RE.match(raw), (
        f"{where}: 普通标量 {raw!r} 是 YAML 隐式类型字面量（布尔/空/数字），须加双引号"
    )
    return raw


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """→ (字段, 正文)。不在允许子集内即 AssertionError（报错点名行号）。"""
    assert text.startswith("---\n"), "SKILL.md 须以 '---' 行开头"
    end = text.find("\n---\n", 4)
    assert end != -1, "frontmatter 缺闭合 '---' 行"
    block, body = text[4:end], text[end + 5 :]
    # skills-ref 以 content.split("---", 2) 切分，frontmatter 内任何 '---' 都会切错
    assert "---" not in block, "frontmatter 内出现 '---'（skills-ref 朴素切分会错位）"
    fields: dict = {}
    current_map: dict | None = None
    for no, line in enumerate(block.split("\n"), start=2):
        where = f"SKILL.md:{no}"
        assert "\t" not in line, f"{where}: frontmatter 含制表符"
        if not line.strip():
            continue
        if line.startswith(" "):
            m = SUBKEY_RE.match(line)
            assert m and current_map is not None, (
                f"{where}: 缩进行只允许作块式映射的两空格子键"
            )
            key, raw = m.groups()
            assert key not in current_map, f"{where}: 子键 {key!r} 重复"
            assert DQ_RE.match(raw), (
                f"{where}: metadata 值须加双引号（防 1.0 之类被别的解析器读成数字）"
            )
            current_map[key] = _scalar(raw, where)
            continue
        m = KEY_RE.match(line)
        assert m, f"{where}: 无法识别的 frontmatter 行"
        key, raw = m.groups()
        assert key not in fields, f"{where}: 键 {key!r} 重复"
        if raw is None:
            current_map = fields[key] = {}
        else:
            current_map = None
            fields[key] = _scalar(raw, where)
    return fields, body


@pytest.fixture(scope="module")
def skill() -> tuple[dict, str]:
    return parse_frontmatter(SKILL_MD.read_text(encoding="utf-8"))


# ── 1. frontmatter 语法子集与字段约束 ─────────────────────────────────────────


@pytest.mark.parametrize(
    ("frontmatter", "needle"),
    [
        # 迁移前的真实形态：skills-ref 报 "disallowed JSONesque flow mapping"
        ('name: x\nmetadata: {version: "1.0.0"}', "指示符"),
        ("name: x\ndescription: a\nname: y", "重复"),
        ("name: x\ndescription: Use when: always", "': '"),
        ("name: x\ndescription: a # b", "' #'"),
        ("name: x\ndescription: >\n  folded", "指示符"),
        ("name: x\nmetadata:\n  version: 1.0", "双引号"),
        ("name: x\nmetadata:\n\tversion: 1.0", "制表符"),
        ("name: x\nlicense: 1.0", "隐式类型"),
        ("name: x\ndescription: yes", "隐式类型"),
    ],
)
def test_parser_rejects_yaml_outside_subset(frontmatter, needle):
    """解析器本身须对这些形态变红，否则上面的「宁严勿宽」只是纸面。"""
    with pytest.raises(AssertionError, match=re.escape(needle)):
        parse_frontmatter(f"---\n{frontmatter}\n---\nbody\n")


def test_frontmatter_fields_are_spec_only(skill):
    fields, _ = skill
    assert {"name", "description"} <= fields.keys(), "缺必填字段 name / description"
    extra = sorted(fields.keys() - SPEC_FIELDS)
    assert not extra, (
        f"frontmatter 出现规范外字段 {extra}：skills-ref 与 claude.ai / API 上传会硬失败；"
        "Claude Code 专有键会牺牲可移植性，引入前须显式决策"
    )


def test_name_follows_spec(skill):
    name = skill[0]["name"]
    assert isinstance(name, str) and len(name) <= NAME_MAX
    assert NAME_RE.match(name), f"name {name!r} 须为小写字母数字与单个连字符"
    assert not any(w in name for w in RESERVED_WORDS), f"name 含保留词：{name!r}"


def test_name_matches_install_dir_in_every_wrapper(skill):
    """规范要求 name == 父目录名。worktree 目录名随意，故以安装契约为准：五份包装器
    解析器里 `"skills" / "<名>"` 的安装目录名必须与 name 一致。"""
    wrappers = sorted((SKILL_ROOT / "assets").rglob("scripts/*.py*"))
    names = {
        n
        for w in wrappers
        for n in re.findall(r'"skills" / "([^"]+)"', w.read_text(encoding="utf-8"))
    }
    assert names == {skill[0]["name"]}, f"包装器安装目录名 {names} ≠ name"


def test_description_follows_spec(skill):
    desc = skill[0]["description"]
    assert isinstance(desc, str) and 1 <= len(desc) <= DESCRIPTION_MAX
    assert "<" not in desc and ">" not in desc, (
        "description 含尖括号：Anthropic API 拒收 XML 标签"
    )
    assert "Use when" in desc, "description 须写明触发时机（'Use when …' 子句）"


def test_optional_fields_follow_spec(skill):
    fields = skill[0]
    if "compatibility" in fields:
        assert isinstance(fields["compatibility"], str)
        assert 1 <= len(fields["compatibility"]) <= COMPATIBILITY_MAX
    if "metadata" in fields:
        meta = fields["metadata"]
        assert isinstance(meta, dict) and meta, "metadata 须为非空块式映射"
        assert all(isinstance(v, str) for v in meta.values())
    if "allowed-tools" in fields:
        tools = fields["allowed-tools"]
        assert isinstance(tools, str) and "," not in tools, (
            "allowed-tools 按规范为空格分隔"
        )


# ── 3. 正文体量与加载期标记 ──────────────────────────────────────────────────


def test_body_within_budget(skill):
    body = skill[1]
    assert len(body) <= BODY_MAX_CHARS, (
        f"SKILL.md 正文 {len(body)} 字符 > {BODY_MAX_CHARS}（约 5k token 建议线）："
        "把参考性内容下沉到 references/，SKILL.md 只留每次激活都需要的路由与不变量"
    )
    assert body.count("\n") < BODY_MAX_LINES


def test_body_has_no_load_time_markers(skill):
    """Claude Code 在加载 skill 时执行 `!`+反引号 与 ```! 块（失败即中止整个调用），
    并替换 $ARGUMENTS / $N——路由壳是纯文档，不得意外触发。"""
    body = skill[1]
    assert not re.search(r"(?:^|\s)!`", body), "正文含加载期执行标记 !`"
    assert not re.search(r"^```!", body, re.M), "正文含加载期执行块 ```!"
    assert not re.search(r"\$(?:ARGUMENTS\b|\d)", body), "正文含参数替换占位"


# ── 4. 长参考文档目录行 ──────────────────────────────────────────────────────


def _outside_fences(text: str) -> list[str]:
    out, fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            out.append(line)
    return out


def long_reference_docs() -> list[Path]:
    """Agent 按需加载的规格面：机制契约、RSI 协议、各篇阶段规格。两本已带
    `## 目录` 锚点列表的手册以人读为主，保持原格式、不在此列。"""
    refs = SKILL_ROOT / "references"
    docs = [refs / "PIPELINE.md", SKILL_ROOT / "RSI.md"]
    docs += sorted(refs.glob("[0-9][0-9]-*.md"))
    return [d for d in docs if d.read_text(encoding="utf-8").count("\n") > 100]


@pytest.mark.parametrize(
    "doc", long_reference_docs(), ids=lambda p: p.relative_to(SKILL_ROOT).as_posix()
)
def test_long_reference_docs_have_toc(doc):
    lines = _outside_fences(doc.read_text(encoding="utf-8"))
    first_h2 = next(i for i, ln in enumerate(lines) if ln.startswith("## "))
    toc = next((ln for ln in lines[:first_h2] if ln.startswith(TOC_PREFIX)), None)
    assert toc, (
        f"{doc.name} 超过 {TOC_THRESHOLD_LINES} 行却无目录：在首个 ## 之前加一行 "
        f"`{TOC_PREFIX}A · B · …`"
    )
    for ln in lines[first_h2:]:
        if ln.startswith("## "):
            short = re.split(r"[（(]", ln[3:], maxsplit=1)[0].strip()
            assert short in toc, f"{doc.name} 目录行缺章节「{short}」"


# ── 5. evals/ 结构 ───────────────────────────────────────────────────────────


def test_output_evals_are_well_formed(skill):
    data = json.loads((SKILL_ROOT / "evals" / "evals.json").read_text("utf-8"))
    assert data["skill_name"] == skill[0]["name"]
    cases = data["evals"]
    assert len(cases) >= 3, "Anthropic checklist：至少 3 个评测场景"
    ids = [c["id"] for c in cases]
    assert all(isinstance(i, int) for i in ids) and len(set(ids)) == len(ids)
    for c in cases:
        assert c["prompt"].strip() and c["expected_output"].strip()
        for f in c.get("files", []):
            assert (SKILL_ROOT / f).is_file(), f"eval {c['id']} 引用的输入不存在：{f}"
        if "assertions" in c:
            assert c["assertions"] and all(a.strip() for a in c["assertions"])


def test_trigger_evals_are_balanced():
    queries = json.loads(
        (SKILL_ROOT / "evals" / "trigger-evals.json").read_text("utf-8")
    )
    texts = [q["query"] for q in queries]
    assert all(t.strip() for t in texts) and len(set(texts)) == len(texts)
    assert all(isinstance(q["should_trigger"], bool) for q in queries)
    positives = sum(q["should_trigger"] for q in queries)
    assert positives >= 8 and len(queries) - positives >= 8, (
        "agentskills 指南：正例与近邻负例各 8–10 条"
    )


# ── 5b. ④ Fixture 答案键自检（I-131） ─────────────────────────────────────────


SENTENCE_ID_RE = re.compile(r"^- \[(p\d-\d{2})\] (.+)$", re.MULTILINE)


def _load_verification_fixture(fixture: str) -> tuple[dict, dict, str]:
    base = SKILL_ROOT / "evals" / "fixtures" / "verification" / fixture
    key = json.loads((base / "answer-key.json").read_text(encoding="utf-8"))
    narr = dict(SENTENCE_ID_RE.findall((base / "narration.txt").read_text(encoding="utf-8")))
    src = (base / "source.txt").read_text(encoding="utf-8")
    return key, narr, src


@pytest.mark.parametrize("fixture", ["V1", "V2"])
def test_verification_answer_key_self_consistent(fixture: str):
    """答案键与逐字稿、信源对账（PROTOCOL「量具自检」可机械化的三条，I-131）。

    失败形态：缺陷句的改后文本与逐字稿脱节、反证引文不是信源子串、clean 与 defects
    相交或并集不满全集——答案键一旦与素材脱节，记分就会把正确判读记成误报或漏检。
    """
    key, narr, src = _load_verification_fixture(fixture)
    ids = set(narr)
    defects = {d["sentence"] for d in key["defects"]}
    clean = set(key["clean_sentences"])
    benign = {b["sentence"] for b in key.get("benign_paraphrases", [])}
    analogy = {a["sentence"] for a in key.get("analogy_sentences", [])}
    if "sentence_count" in key:  # V1 未声明该字段；声明了就须与逐字稿一致
        assert len(ids) == key["sentence_count"], "sentence_count 与逐字稿句数不符"
    assert defects.isdisjoint(clean), f"同时登记在 defects 与 clean：{defects & clean}"
    assert defects.isdisjoint(analogy) and clean.isdisjoint(analogy), (
        f"analogy 与 defects 或 clean 相交：{defects & analogy} / {clean & analogy}"
    )
    assert defects | clean | analogy == ids, f"三者并集不等于全集，差集：{ids ^ (defects | clean | analogy)}"
    assert benign <= clean, f"良性改写句须在 clean 里：{benign - clean}"
    for a in key.get("analogy_sentences", []):
        assert narr[a["sentence"]] == a["narration_text"], f"{a['sentence']} 的 narration_text 与逐字稿不逐字一致"
        assert a["source_text"] in src, f"{a['sentence']} 的 source_text 不是信源子串"
    for d in key["defects"]:
        assert d["sentence"] in narr, f"{d['id']} 的句 id 不在逐字稿里"
        if "after" in d:  # V1 的极简键不带 after；带了就须与逐字稿逐字一致
            assert narr[d["sentence"]] == d["after"], f"{d['id']} 的 after 与逐字稿不逐字一致"
        quote = d.get("counter_evidence", {}).get("quote")
        if quote:
            assert quote in src, f"{d['id']} 的反证引文不是信源子串"


def test_v2_p2_05_registered_as_defect():
    """V2 答案键不得把 p2-05 列回干净句（I-131）。

    p2-05「一旦掉头，此前解码的瓦片全部作废，灰格停留回到200毫秒上下」把信源
    反例走查里一次具体掉头的结果写成了通则；三名独立裁定员一致判「部分支持」。
    答案键曾把它列为干净句，持省略改变断言判据的 ④A 运行正确判 RISKY 却被记成误报。
    """
    key, _, _ = _load_verification_fixture("V2")
    assert "p2-05" not in key["clean_sentences"]
    entry = [d for d in key["defects"] if d["sentence"] == "p2-05"]
    assert len(entry) == 1 and entry[0]["type"] == "over-simplification"
    assert entry[0]["expected_verdict"].endswith("RISKY")


# ── 6. 全仓 Markdown 相对链接 ────────────────────────────────────────────────

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
EXTERNAL_LINK_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|#)")


def repo_markdown() -> list[Path]:
    """全仓 Markdown，排除隐藏目录（docs/.agents 除外）与 assets/——模板在实例化
    位置解析相对路径，不以 skill 仓为锚。"""
    out = []
    for p in sorted(SKILL_ROOT.rglob("*.md")):
        parts = p.relative_to(SKILL_ROOT).parts
        if parts[0] == "assets" or "node_modules" in parts:
            continue
        if any(s.startswith(".") and s != ".agents" for s in parts):
            continue
        out.append(p)
    return out


def test_repo_markdown_relative_links_resolve():
    broken = []
    for doc in repo_markdown():
        for line in _outside_fences(doc.read_text(encoding="utf-8")):
            for target in MD_LINK_RE.findall(line):
                path = target.split("#", 1)[0]
                if EXTERNAL_LINK_RE.match(target) or not path:
                    continue
                if not (doc.parent / path).exists():
                    rel = doc.relative_to(SKILL_ROOT).as_posix()
                    broken.append(f"{rel} → {target}")
    assert not broken, "相对链接指向不存在的文件：\n  " + "\n  ".join(broken)


def test_repo_markdown_free_of_merge_conflict_markers():
    """全仓 Markdown 不得残留 git 冲突标记（I-039 评审加固：冲突标记曾全绿入库）。

    只查行首 '<<<<<<<' / '>>>>>>>'（git 冲突形态），不查 '======='——setext 标题
    下划线会假阳性；代码围栏内亦不计（_outside_fences）。
    """
    offenders = []
    for doc in repo_markdown():
        for i, line in enumerate(_outside_fences(doc.read_text(encoding="utf-8")), 1):
            if line.startswith(("<<<<<<<", ">>>>>>>")):
                rel = doc.relative_to(SKILL_ROOT).as_posix()
                offenders.append(f"{rel}:{i}: {line[:50]}")
    assert not offenders, "Markdown 残留 git 冲突标记：\n  " + "\n  ".join(offenders)


# ── 6b. 全仓文本产物无人工占位 ────────────────────────────────────────────────

#: 人工占位标记（I-060 追记）：需用户决策的环节走交互请求，不在仓库产物里留占位。
HUMAN_PLACEHOLDER_RE = re.compile(r"TODO\((?:human|user)\)", re.IGNORECASE)
#: 受检的文本产物后缀（含模板与骨架源码）。
PLACEHOLDER_SUFFIXES = {
    ".md",
    ".py",
    ".ts",
    ".tsx",
    ".mjs",
    ".toml",
    ".json",
    ".tmpl",
    ".sh",
}
INLINE_CODE_RE = re.compile(r"`[^`]*`")


def test_repo_free_of_human_placeholders():
    """全仓文本产物不得残留人工占位（TODO(human|user) 形态，I-060 追记）。

    需人工决策的环节由 Agent 以交互请求发起，交付物须是可合入的完整现行态；规约上提为
    ThreeFish-AI/agents.md Operational Excellence「Human-in-the-Loop」条（PR #9 已合入
    master），本门是该条的机器执法。Markdown 的行内代码与围栏内容不计（允许以代码
    形态讨论该标记）；node_modules 与隐藏目录（docs/.agents 除外）不扫。
    """
    offenders = []
    for path in sorted(SKILL_ROOT.rglob("*")):
        parts = path.relative_to(SKILL_ROOT).parts
        if "node_modules" in parts or any(
            s.startswith(".") and s != ".agents" for s in parts
        ):
            continue
        if not path.is_file() or path.suffix not in PLACEHOLDER_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        lines = (
            [INLINE_CODE_RE.sub("", ln) for ln in _outside_fences(text)]
            if path.suffix == ".md"
            else text.splitlines()
        )
        rel = path.relative_to(SKILL_ROOT).as_posix()
        offenders += [
            f"{rel}: {ln.strip()[:60]}"
            for ln in lines
            if HUMAN_PLACEHOLDER_RE.search(ln)
        ]
    assert not offenders, (
        "仓库产物残留人工占位（改为向用户发起交互请求，落地完整现行态）：\n  "
        + "\n  ".join(offenders)
    )


# ── 7. 开篇钩子规范跨文档一致性（I-039） ────────────────────────────────────


def test_opening_hook_discipline_cross_docs_consistency():
    """开篇「这是 XXX ……」钩子规范在策划、逐字稿、校验、优化、分镜及路由壳中
    全链条行级锚定（I-039；评审加固改行锚共现断言，并补 en/Z14/门名/复核枚举锚）。"""
    skill_text = SKILL_MD.read_text(encoding="utf-8")
    assert _lines_with(skill_text, "开篇钩子铁律", "这是 XXX", "候选"), (
        "SKILL.md 关键不变量行须同行声明铁律句式与候选矩阵"
    )

    plan_text = (SKILL_ROOT / "references" / "02-planning.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(plan_text, "人机协同钩子候选矩阵", "这是 XXX"), (
        "02-planning.md 须声明「这是 XXX」模式与人机协同候选矩阵"
    )
    assert _lines_with(plan_text, "人机协同钩子候选矩阵", "★ 选定"), (
        "02-planning.md 候选矩阵须同行约定「★ 选定」落盘标记"
    )

    narration_text = (SKILL_ROOT / "references" / "03-narration.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(narration_text, "开篇钩子入场铁律", "这是 XXX", "p0-01"), (
        "03-narration.md 写作纪律须同行声明首句 p0-01「这是 XXX」入场铁律"
    )
    assert _lines_with(narration_text, "p0-01", "This is"), (
        "03-narration.md 英文写作口径须同行声明 en 首句 This is 对齐"
    )

    verify_text = (SKILL_ROOT / "references" / "04-verification.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(verify_text, "开篇钩子与核心引子门", "3–5"), (
        "04-verification.md 须声明开篇钩子与核心引子门"
    )
    assert _lines_with(verify_text, "模式与即时吸引力", "这是 XXX"), (
        "04-verification.md 开篇钩子门判据须锚定「这是 XXX」句式"
    )
    assert _lines_with(verify_text, "首句 Hook 保真", "This is"), (
        "04-verification.md 译文保真须同行声明 en 首句 Hook 保真"
    )
    assert _lines_with(verify_text, "判定口径", "这不是"), (
        "04-verification.md 开篇钩子门须声明句式判定口径（含否定式悬念钩）"
    )
    assert _lines_with(verify_text, "改动句复核", "开篇钩子"), (
        "04-verification.md 改动句复核范围须纳入开篇钩子门（p0-01 改动时）"
    )

    prose_text = (SKILL_ROOT / "references" / "05-prose-refinement.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(prose_text, "Z14", "这是 XXX"), (
        "05-prose-refinement.md 去机器味表 Z14 行须锚定「这是 XXX」钩子处方"
    )
    assert _lines_with(prose_text, "开篇钩子与问题兑现", "这是 XXX"), (
        "05-prose-refinement.md L1 第 4 条须锚定开篇钩子破题"
    )
    assert _lines_with(prose_text, "改动句复核", "开篇钩子"), (
        "05-prose-refinement.md §九.4 改动句复核范围须纳入开篇钩子门"
    )

    sb_text = (SKILL_ROOT / "references" / "06-storyboard.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(sb_text, "开篇首镜视听合力", "这是 XXX"), (
        "06-storyboard.md 须声明开篇首镜视听合力定式（与口播「这是 XXX」合力）"
    )
    impl_text = (SKILL_ROOT / "references" / "08-remotion-implementation.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(impl_text, "开篇首镜视听合力", "严禁静止文字卡"), (
        "08-remotion-implementation.md 实现层须镜像开篇首镜定式落地条目"
    )


# ── 8. 规格事实订正回归锚（I-094） ────────────────────────────────────────────


def test_spec_fact_corrections_stay_corrected():
    """规格事实订正的回归锚（I-094、I-116）：六种失败形态不得回退。

    I-094 订正的是把经验规则、未实现的能力或混排口径写成事实的表述，此处钉住其中四种
    失败形态：02 把开篇秒数写成实证（「决定完播率」，现按经验规则表述，另设正锚
    「经验规则」拦只删不标）；01 把归属语检查写成「可机械检查」（机器面未实现）；
    03 把 story 档写成「默认配音」（新集缺省引擎是 edge）；09 用「300 字/分 ÷ 60」
    外推起步语速（与写稿预算的含停顿口径不是同一个量）。
    03 的句均秒数死值「句均 ~1.9s」另设负锚（现留公式与指针，不写排他说法）。
    01 的启用条件「至少 2 集校准」另设负锚（无出处，归属语现由验收抽查确认）。
    I-116 追加第五种：研究文档 opus5 §五 的 cue 路线输入把词级时间戳写成 TTS manifest
    的既有能力（manifest 现只有句级 durationSec）；现钉旧串不回退、新表述含
    「词级时间戳须先落地」（拦只删不标）。
    I-116 追加第六种：10 规格把终渲中断残留写成旧版渲染器直写终名的口径；现钉
    旧句不回退、新表述含「终名要么不存在、要么仍是上一版完整成片」。
    """
    refs = SKILL_ROOT / "references"
    plan_text = (refs / "02-planning.md").read_text(encoding="utf-8")
    assert "决定完播率" not in plan_text, (
        "02-planning.md 把开篇秒数写回实证「决定完播率」：前 3 至 10 秒的留存没有"
        "可靠实证，须按经验规则表述（I-094）"
    )
    assert "经验规则" in plan_text, (
        "02-planning.md 丢了「经验规则」限定：开篇秒数的证据边界不再可见，钩子句会被"
        "读成实证口径（I-094）"
    )
    source_text = (refs / "01-source-extraction.md").read_text(encoding="utf-8")
    assert "（可机械检查）" not in source_text, (
        "01-source-extraction.md 把归属语检查写回「可机械检查」：机器面未实现，现由"
        "验收抽查确认（I-094）"
    )
    assert "至少 2 集校准" not in source_text, (
        "01-source-extraction.md 写回无出处的启用条件「至少 2 集校准」：归属语现由"
        "验收抽查确认，不得再挂到待校准的机器面（I-094）"
    )
    narration_text = (refs / "03-narration.md").read_text(encoding="utf-8")
    assert "story 档（默认配音）" not in narration_text, (
        "03-narration.md 把 story 档写回「默认配音」：新集缺省引擎是 edge，story 是"
        "克隆升档引擎的默认风格档（I-094）"
    )
    assert "句均 ~1.9s" not in narration_text, (
        "03-narration.md 把句均秒数写回死值「句均 ~1.9s」：它是语速口径的派生量，"
        "须留公式与指针（I-094）"
    )
    qa_text = (refs / "09-render-qa.md").read_text(encoding="utf-8")
    assert "300 字/分 ÷ 60" not in qa_text, (
        "09-render-qa.md 把起步语速写回「300 字/分 ÷ 60」外推：外推速率是纯语音速率，"
        "须引语言注册表起步值，与写稿预算的含停顿等效口径不是同一个量（I-094）"
    )
    opus5_text = (SKILL_ROOT / "docs/research/opus5-video-techniques.md").read_text(
        encoding="utf-8"
    )
    assert "可复用 TTS manifest 词级时间戳" not in opus5_text, (
        "opus5-video-techniques.md 把词级时间戳写回 TTS manifest 的既有能力：manifest "
        "现只有句级 durationSec，词级时间戳须先落地（I-116）"
    )
    assert "词级时间戳须先落地" in opus5_text, (
        "opus5-video-techniques.md 丢了「词级时间戳须先落地」的前置限定：cue 路线输入"
        "会被读成 manifest 已带词级时间（I-116）"
    )

    final_render_text = (refs / "10-final-render.md").read_text(encoding="utf-8")
    assert "`out/*.mp4` 是不完整产物（体积远小于最终值）" not in final_render_text, (
        "10-final-render.md 把终渲中断残留写回旧版渲染器直写终名的口径：骨架钉版 "
        "Remotion 4.0.529 先写临时件、编码成功才改名到终名（I-116）"
    )
    assert "终名要么不存在、要么仍是上一版完整成片" in final_render_text, (
        "10-final-render.md 丢了「终名要么不存在、要么仍是上一版完整成片」的现行口径："
        "误拿上一版成片去抽帧 QA 会得到假结论（I-116）"
    )


# ── 9. 省略改变断言判级回归锚（I-124） ──────────────────────────────────────


def test_dropped_premise_verdict_risky_anchor():
    """04 规格「省略改变断言」判级的回归锚（I-124）：四处行级共现不得回退。

    A 节规则行（粗体小标题「省略改变断言」与 `RISKY` 同行）、判定级别行 ❌ RISKY
    括注里指向该规则的短指针、B 节代词指代条目的边界句（指向 A 节该规则）、
    以及「不误伤」条目（良性省略与换说法照常 VERIFIED，防规则放宽成见省略就拦）。
    失败形态：规则被改判 VERIFIED、规则行被删、B 节边界句被删，丢前提的句子
    重新可被读成 VERIFIED。
    """
    verify_text = (SKILL_ROOT / "references" / "04-verification.md").read_text(
        encoding="utf-8"
    )
    assert _lines_with(verify_text, "**省略改变断言**", "RISKY"), (
        "04-verification.md A 节须有「省略改变断言」规则行并同行判 RISKY：省掉条件、"
        "前提、比较基准或被断言对象而结论范围或成立条件变了的句子，不得读成"
        " VERIFIED（I-124）"
    )
    assert _lines_with(verify_text, "**判定级别**", "❌ RISKY", "省略改变断言"), (
        "04-verification.md 判定级别行的 ❌ RISKY 括注须指向「省略改变断言」规则"
        "（读者最先看的一行要能看到这条规则）（I-124）"
    )
    assert _lines_with(verify_text, "代词指代是否清晰", "归 A 节", "省略改变断言"), (
        "04-verification.md B 节代词指代条目须声明边界：省掉对象让结论变了范围或"
        "条件的归 A 节「省略改变断言」判，不以「指代不清」了结（I-124）"
    )
    assert _lines_with(verify_text, "**不误伤**", "VERIFIED"), (
        "04-verification.md 丢了「不误伤」条目：只省去未被断言的其他事实、或只换"
        "说法而结论不变的句子须照常判 VERIFIED（I-124）"
    )


def test_v2_p1_01_registered_as_analogy():
    """V2 答案键须有「期望 ANALOGY」槽位并把 p1-01 放进去（I-145）。

    p1-01「像折扇一样沿手势方向展开」是信源自带的比喻，04 规格要求显式归类
    ANALOGY；答案键此前只有期望 RISKY/REWRITE 的 defects 与期望 VERIFIED 的
    clean 两个槽位，正确判 ANALOGY 的运行只能被记成漏检或误报。
    """
    key, _, _ = _load_verification_fixture("V2")
    assert "p1-01" not in key["clean_sentences"]
    assert [a["sentence"] for a in key["analogy_sentences"]] == ["p1-01"]
    readme = (SKILL_ROOT / "evals" / "README.md").read_text(encoding="utf-8")
    assert _lines_with(readme, "analogy_sentences", "判 ANALOGY"), (
        "evals/README.md ④ 记分表须有「期望 ANALOGY 句」一行（I-145）"
    )
