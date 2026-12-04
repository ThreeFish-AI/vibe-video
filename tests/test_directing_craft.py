"""导演手艺知识库的文档级锚定执法（I-048）。

执法五类纪律（同 test_voice_tiers 的跨文档行锚先例——防规格漂移的最低成本形态）：
  1. 存在性与预算：DIRECTING-CRAFT.md 存在、带目录、行数 ≤500（知识库自身防 context rot）；
  2. 规格注入行锚：②⑥⑧⑨ 四阶段规格各含核心规范 + 指针（指针断裂即红）；
     05 冻结清单只须含 `@shot` 记号本身（不要求指针）；
  3. SSOT 边界：@shot 五档枚举完整枚举只在 DIRECTING-CRAFT——06 只许指针 + ≤2 档样例
     （防第二事实源，同 archify 覆盖门「docstring SSOT、分镜侧摘要同构」纪律）；
  4. 免费护栏钉：@shot 在动效列得「不在词表」WARN 是预期行为（在 test_check_script）；
  5. 路由可达：SKILL.md 按需加载表含 DIRECTING-CRAFT 行（②⑥⑧⑨ 设计时读）。

I-060 追加：§4.1 回看密度规则的回拉层级澄清锚（「最近一级全景」——依据与 IEEE
引用住 docs/research/directing-craft.md；研究文档侧暂无内容门，链接门仅保文件可达）。

I-069 追加：§七反模式表节标题计数与表行数的机器一致性门（A-29/A-30 落地时
计数漂移靠评审人眼抓漏，本门使漂移即测试失败）。

I-096 追加：§5.1 音画落点口径三量拆分锚（「画面先行 0–0.5s」曾与 ITU-R BT.1359
毫秒阈并写一处；现钉 DC 点名三个量、BT.1359 只作类比，DC、06 与研究文档
docs/research/directing-craft.md 的落位映射表均不含混写串）。

I-101 追加：§5.1「落定同步带」的达标带口径与「定锚」字数比例做法的行锚（I-096 拆出
该量时只写「到位偏差以帧计」，没有可核对的口径；现钉达标带两端、「不是机器门」
与定锚做法，研究文档侧钉「落定同步带基线」小节标题与样本量）。修复回合 2 追加：
06「动效落点对齐句内关键词」项与 §5.1「启动提前量」行钉同一个到位说法、两份文件
都不含旧说法「词音落下时到位」；「定锚」行加钉「实测词窗」（适用条件）与
「人声的起点」「人声时长」（句首与句长各取人声量；泛词「人声」在同一行
「早到人声之前」还出现一次，删掉取人声的分句测试仍绿，故不钉）。

I-135 追加：§5.1「定锚取值」阈值数值落点的辖域锚（该行把口径指向 SERIES-INTRO §二，
数值写的是本集数据文件的头部注释，顺着指针读到的落点却是各集 T 表头注；现钉正片落点
句保留、片头的阈值与帧数不在本条仍落 T 表头注，SERIES-INTRO 被引的原句不得改写）。


I-136 追加：§5.1「定锚」行「整体偏早」的读法锚（原句「按片段起点与片段时长算会整体
偏早」读作逐句都偏早，与台账 I-128 记的误差式并读像矛盾；现钉「有符号误差的中位数」
「随关键词位置」「估得偏晚」，并以反向断言钉掉无限定的「会整体偏早」）。


I-137 追加：§5.1「定锚取值的存放与重测」行的无条件全局规则声明括注锚（量出的数
只对量过的那份 mp3 有效——缺声明则存放纪律可被当条件规则，手抄进场景文件）。
"""

from __future__ import annotations

from helpers import line_count, lines_with, read_ref, read_skill_md  # noqa: E402
from paths import skill_root  # noqa: E402

CRAFT = skill_root() / "references" / "DIRECTING-CRAFT.md"

#: 行数上限（完整详解版 ~250 行档位 + 膨胀余量；知识库也要防 context rot）
MAX_LINES = 500

#: 五档景别枚举（SSOT 只在 DIRECTING-CRAFT §1.1 表）
SHOT_TIERS = ("ECU", "CU", "MS", "WS", "EWS")


def test_doc_exists_with_toc_and_budget():
    """DIRECTING-CRAFT.md 存在、带目录行、行数 ≤500。"""
    assert CRAFT.exists(), (
        "references/DIRECTING-CRAFT.md 不存在（I-048 知识 SSOT 缺失）"
    )
    text = read_ref("DIRECTING-CRAFT.md")
    assert "**目录**" in text, "DIRECTING-CRAFT 缺目录行（按节查阅的导航面）"
    assert line_count(text) <= MAX_LINES, (
        f"DIRECTING-CRAFT {line_count(text)} 行 > {MAX_LINES}"
        "——知识库膨胀会吃查阅 context，按节压缩或下沉研究文档"
    )


def test_stage_specs_inject_pointer_and_core_rule():
    """②⑥⑧⑨ 四阶段规格各含核心规范与 DIRECTING-CRAFT 指针（指针断裂即红）；05 冻结清单只含 `@shot` 记号。"""
    checks = {
        "02-planning.md": ("镜头语言基调与节奏蓝图", "DIRECTING-CRAFT"),
        "06-storyboard.md": ("@shot:", "DIRECTING-CRAFT"),
        "08-remotion-implementation.md": ("Land on the Word", "DIRECTING-CRAFT"),
        "09-render-qa.md": ("导演级四维", "DIRECTING-CRAFT"),
        "05-prose-refinement.md": ("`@shot`", None),  # 冻结清单只须含记号本身
    }
    for name, (needle, pointer) in checks.items():
        text = read_ref(name)
        assert needle in text, f"{name} 缺「{needle}」（I-048 核心规范注入）"
        if pointer:
            assert "](./DIRECTING-CRAFT.md)" in text, (
                f"{name} 缺 DIRECTING-CRAFT 可跳转链接（AGENTS.md 死文本禁令；"
                "规格只带指针+核心规范，知识本体不复制）"
            )


def test_shot_enum_ssot_boundary():
    """五档景别完整枚举只在 DIRECTING-CRAFT；06 不得枚举 >2 档（防第二事实源）。"""
    craft = read_ref("DIRECTING-CRAFT.md")
    for tier in SHOT_TIERS:
        assert f"@shot:{tier}" in craft, (
            f"DIRECTING-CRAFT 缺 @shot:{tier} 档定义（词表 SSOT）"
        )

    # 按裸名独立词统计档数（@shot:WS 与裸枚举 ECU/CU/MS/WS/EWS 都算——第二事实源的两种形态）
    import re

    storyboard = read_ref("06-storyboard.md")
    present = [t for t in SHOT_TIERS if re.search(rf"\b{t}\b", storyboard)]
    assert len(present) <= 2, (
        f"06 出现了 {len(present)} 档景别名（{present}）——枚举 SSOT 在 DIRECTING-CRAFT §1.1，"
        "06 只许指针 + ≤2 档样例（同 archify docstring/分镜摘要同构纪律）"
    )


def test_prose_refinement_freeze_list_covers_shot_tag():
    """05 §七.4 成文优化不动清单须含 @shot（防改写 pass 顺手改坏镜头标注）。"""
    text = read_ref("05-prose-refinement.md")
    assert "`@shot`" in text, (
        "05 冻结清单缺 `@shot`——成文优化会把画面列镜头标注当散文改写"
    )


def test_pullback_level_clause():
    """I-060：§4.1 回看密度规则须带回拉层级——「最近一级全景」（父层），
    仅幕首/换层回根全景；不澄清则回拉档位无判据（回全图=噪声，回同层=迷航）。"""
    text = read_ref("DIRECTING-CRAFT.md")
    assert "最近一级全景" in text, (
        "DIRECTING-CRAFT §4.1 回看密度规则缺回拉层级澄清（「最近一级全景」）——"
        "依据（Shneiderman mantra + semantic zoom）见 docs/research/directing-craft.md"
    )


def test_skill_md_load_on_demand_row():
    """SKILL.md 按需加载表含 DIRECTING-CRAFT 行（②⑥⑧⑨ 设计时读）。"""
    text = read_skill_md()
    assert "[DIRECTING-CRAFT.md](references/DIRECTING-CRAFT.md)" in text, (
        "SKILL.md 按需加载表缺 DIRECTING-CRAFT 行——Agent 无发现通道，知识库成孤岛（I-048）"
    )


def test_section_count_matches_table():
    """I-069：§七标题的条目计数须与表内反模式行数一致（计数漂移即红）。

    A-29/A-30 落地时节标题仍写「28 条」未随表行数同步，靠评审人眼抓漏——
    计数与表行是手工维护的两份事实，本门从文本两侧各自解析后断言相等；
    不硬编码具体条数（与并行条目的合并顺序无关），标题锚失配或表零数据行
    同样判红（防格式断裂后静默通过）。
    """
    import re

    text = read_ref("DIRECTING-CRAFT.md")
    match = re.search(r"^## 七、反模式表（(\d+) 条", text, re.MULTILINE)
    assert match is not None, (
        "DIRECTING-CRAFT §七标题找不到「反模式表（NN 条…」计数锚——"
        "标题措辞或格式变了须同步本测试的解析式"
    )
    declared = int(match.group(1))
    rows = re.findall(r"^\| A-\d+", text, re.MULTILINE)
    assert rows, (
        "DIRECTING-CRAFT §七反模式表零数据行（`| A-` 开头）——表被清空或行格式断裂"
    )
    assert declared == len(rows), (
        f"§七标题计数「{declared} 条」≠ 表内反模式行数 {len(rows)}"
        "——条目增删后须同步节标题计数（I-069 机器执法门）"
    )


def test_av_landing_three_quantities_split():
    """I-096：§5.1 音画落点口径拆三个量，「画面先行 0–0.5s」不得与毫秒阈并写。

    原文把秒级经验值「画面先行 0–0.5s 最稳」与 ITU-R BT.1359 的 45ms / 125ms
    可察觉限写在一处，读者会把唇动实验的类比阈当成本仓数值门。本门钉四件事：
    DC 点名三个量、BT.1359 标明只作类比、DC 与 06 均不含混写串、研究文档
    docs/research/directing-craft.md 的落位映射表不含混写串；判据数值
    （音前 4–6 帧、滞后 >300ms、抢跑 >1s）不动。
    """
    craft = read_ref("DIRECTING-CRAFT.md")
    storyboard = read_ref("06-storyboard.md")
    docs = (("DIRECTING-CRAFT.md", craft), ("06-storyboard.md", storyboard))

    mixed = "画面先行 0–0.5s"
    for name, text in docs:
        assert mixed not in text, (
            f"{name} 仍含「{mixed}」：秒级经验值与 BT.1359 毫秒阈并写（I-096）"
        )

    research = skill_root().joinpath("docs", "research", "directing-craft.md")
    assert mixed not in research.read_text(encoding="utf-8"), (
        "docs/research/directing-craft.md 落位映射表「旁白锚定时序」行仍含"
        f"「{mixed}」：研究文档把秒级经验值归到 BT.1359 名下，"
        "与 DIRECTING-CRAFT §5.1 三个量口径不一致（I-096）"
    )

    for quantity in ("启动提前量", "落定同步带", "剧透带"):
        assert quantity in craft, (
            f"DIRECTING-CRAFT §5.1 缺「{quantity}」：三量拆分不完整（I-096）"
        )
    assert "仅作类比，不是本仓数值门" in craft, (
        "DIRECTING-CRAFT §5.1 未标明 BT.1359 只作类比：类比阈会被当成本仓数值门"
    )

    for needle in (
        "关键词音前 4–6 帧启动",
        "滞后 >300ms 观众察觉脱节",
        "抢跑 >1s 剧透结论",
    ):
        for name, text in docs:
            assert needle in text, (
                f"{name} 判据数值「{needle}」丢失：I-096 只拆口径、不动数值"
            )


def test_land_sync_band_measurable_and_char_ratio_anchor():
    """I-101：§5.1「落定同步带」须带可核对的口径与达标带，「定锚」须写字数比例做法。

    I-096 拆出「落定同步带」时只写「到位偏差以帧计」，§六 判据列的「帧上可核对」
    对这一项无从核对。本门只钉判据要素、不钉整句措辞：落定同步带行须同时含口径
    （到位偏差 = 元素到位帧 − 关键词起音帧）、达标带两端（起音前 3 帧、结束后
    6 帧）与「不是机器门」；定锚行须含「字数比例」、「实测词窗」（字数比例只是没有
    实测词窗时的替代，有则以实测为准）与「人声的起点」「人声时长」（公式的句首与
    句长各取人声量；泛词「人声」同行「早到人声之前」另有一处，不钉）；研究文档须有
    「落定同步带基线」小节并写明样本量（65 个声明落点、36 个进主统计）。
    """
    import re

    craft = read_ref("DIRECTING-CRAFT.md")
    band = "- **落定同步带**"
    assert lines_with(craft, band), (
        "DIRECTING-CRAFT §5.1 缺「落定同步带」行（I-096 三量拆分）"
    )
    for needle in ("到位偏差以帧计", "关键词起音前 3 帧", "结束后 6 帧", "不是机器门"):
        assert lines_with(craft, band, needle), (
            f"§5.1「落定同步带」行缺「{needle}」：判据须带可核对的口径、达标带，"
            "并标明是抽帧加听感核对的判据、不是机器门（I-101）"
        )
    onset_diff = re.compile(r"到位偏差\s*=\s*(?:元素)?到位帧\s*[−-]\s*关键词起音帧")
    assert any(onset_diff.search(ln) for ln in lines_with(craft, band)), (
        "§5.1「落定同步带」行缺口径「到位偏差 = 元素到位帧 − 关键词起音帧」（I-101）"
    )

    for needle, why in (
        ("字数比例", "关键词时刻须按句内字数比例估，不凭感觉取"),
        ("实测词窗", "字数比例只是没有实测词窗时的替代估法，有实测词窗以实测为准"),
        ("人声的起点", "公式的句首取这句人声的起点，不取配音片段的起点"),
        ("人声时长", "公式的句长取人声时长，不取配音片段的时长"),
    ):
        assert lines_with(craft, "- **定锚**", needle), (
            f"§5.1「定锚」行缺「{needle}」：{why}（I-101）"
        )

    research = (
        skill_root()
        .joinpath("docs", "research", "directing-craft.md")
        .read_text(encoding="utf-8")
    )
    head = re.search(r"^(#{2,3}) .*落定同步带基线", research, re.MULTILINE)
    assert head is not None, (
        "docs/research/directing-craft.md 缺「落定同步带基线」小节（I-101 实测基线）"
    )
    nxt = re.search(
        rf"^#{{1,{len(head.group(1))}}} ", research[head.end() :], re.MULTILINE
    )
    end = head.end() + nxt.start() if nxt else len(research)
    section = research[head.start() : end]
    for needle in ("65 个", "36 个", "30 fps"):
        assert needle in section, (
            f"研究文档「落定同步带基线」节缺「{needle}」：基线须写明样本量"
            "（三集成片 65 个声明落点、36 个进主统计）"
        )


def test_land_on_word_landing_rule_paired_in_06_and_craft():
    """I-101：06 的「动效落点对齐句内关键词」项与导演手艺 §5.1 须写同一个到位说法。

    §5.1「启动提前量」行按实测订正为「到位落在关键词说到一半前后」后，06 的同名项
    仍写着旧说法「词音落下时到位」并以 §5.1 为依据，同一落点规则两处相反；I-096 的
    回归锚又把两份文件成对钉同一组判据数值，只改一处即假绿。本门钉三件事：06 该项与
    §5.1「启动提前量」行都含「说到一半前后」与「达标带」；两份文件都不含「词音落下
    时到位」。「关键词音前 4–6 帧启动」仍由 test_av_landing_three_quantities_split 钉。
    """
    craft = read_ref("DIRECTING-CRAFT.md")
    storyboard = read_ref("06-storyboard.md")

    assert lines_with(storyboard, "动效落点对齐句内关键词", "说到一半前后", "达标带"), (
        "06「动效落点对齐句内关键词」项缺项，或到位说法未与导演手艺 §5.1「启动提前量」"
        "行对齐：须含「说到一半前后」并指向达标带（I-101）"
    )
    assert lines_with(craft, "- **启动提前量**", "说到一半前后", "达标带"), (
        "导演手艺 §5.1「启动提前量」行缺「说到一半前后」或「达标带」：到位落在关键词"
        "说到一半前后是按实测订正后的落点规则，06 以此行为依据（I-101）"
    )
    stale = "词音落下时到位"
    for name, text in (("06-storyboard.md", storyboard), ("DIRECTING-CRAFT.md", craft)):
        assert stale not in text, (
            f"{name} 仍含「{stale}」：旧说法与实测不符，已按研究文档「落定同步带基线」"
            "节订正，残留即与 §5.1 现行落点规则相反（I-101）"
        )


def test_threshold_value_location_is_scoped():
    """I-135：§5.1「定锚取值」须写明阈值数值落点的辖域，正片与片头各落各处。

    该行把口径指向 SERIES-INTRO §二「三阈值一致口径」，数值写的是本集数据文件的
    头部注释；顺着指针读到的 SERIES-INTRO 落点却是「阈值与帧数本身见各集 T 表头注」，
    两处对「数值不入册、落在哪」各说各的，读者会把正片的阈值也写进 T 表头注。本门
    只钉判据要素、不钉整句措辞：定锚取值行须保留正片落点句，并带辖域从句（片头的
    阈值与帧数不在本条、仍落 T 表头注）；SERIES-INTRO 须仍含该行坑位从句引用的原句。
    """
    craft = read_ref("DIRECTING-CRAFT.md")
    row = "- **定锚取值**"
    assert lines_with(craft, row), (
        "DIRECTING-CRAFT §5.1 缺「定锚取值」行（定锚的「句首」「句长」在逐句 mp3 上量）"
    )
    assert lines_with(craft, row, "留在本集数据文件的头部注释。"), (
        "§5.1「定锚取值」行缺正片落点句「留在本集数据文件的头部注释。」："
        "辖域从句的「上面说的本集数据文件头部注释」指这一句（I-135）"
    )
    assert lines_with(craft, row, "片头的阈值与帧数不在本条", "T 表头注"), (
        "§5.1「定锚取值」把口径指向 SERIES-INTRO §二却没写两处落点各辖什么："
        "这一落点辖正片的逐句 mp3，片头的阈值与帧数不在本条、仍按 SERIES-INTRO "
        "落各集片头组件内的 T 表头注（I-135）"
    )

    intro = read_ref("SERIES-INTRO.md")
    quoted = "阈值与帧数本身见各集 T 表头注"
    assert quoted in intro, (
        f"SERIES-INTRO 缺「{quoted}」：DIRECTING-CRAFT §5.1「定锚取值」行的坑位从句"
        "按原文引用 SERIES-INTRO §二这一句，改写即引文失配（I-135）"
    )


def test_anchor_bias_reading_is_median_with_per_sentence_direction():
    """I-136：§5.1「定锚」的「整体偏早」须是中位读数，逐句偏差方向随关键词位置变。

    原句写「按片段起点与片段时长算会整体偏早」，读作逐句都偏早；按台账 I-128 记的
    误差式，关键词前字数占比 0.8 时估得偏晚 3.2 帧，两处并读像矛盾。实测里「整体
    偏早」是样本有符号误差的中位数（研究文档「落定同步带基线」节）。本门钉三件事：
    定锚行含「有符号误差的中位数」（读法）、含「随关键词位置」与「估得偏晚」（逐句
    方向随关键词位置变，靠句末反而估得偏晚）；不含无限定的「会整体偏早」。
    """
    craft = read_ref("DIRECTING-CRAFT.md")
    for needle, why in (
        ("有符号误差的中位数", "「整体偏早」是有符号误差的中位读数，不是逐句都偏早"),
        ("随关键词位置", "逐句偏早还是偏晚取决于关键词位置与首尾静音的长短"),
        ("估得偏晚", "关键词靠句末时估计反而偏晚，与台账 I-128 记的误差式一致"),
    ):
        assert lines_with(craft, "- **定锚**", needle), (
            f"§5.1「定锚」行缺「{needle}」：{why}（I-136）"
        )
    assert not lines_with(craft, "- **定锚**", "会整体偏早"), (
        "§5.1「定锚」行仍写「会整体偏早」：无限定的整体偏早读作逐句都偏早，"
        "与关键词靠句末时估得偏晚的读法相反（I-136）"
    )


def test_anchor_storage_declares_unconditional_rule():
    """I-137：§5.1「定锚取值的存放与重测」行须带无条件全局规则声明括注。

    量出值的存放纪律原文只写「不手抄进场景文件」，未声明这是无条件全局规则：
    Agent 可把它当条件规则，量出的数手抄一份进场景文件或写回 manifest.json，
    换 take 后旧数残留。本门钉该行既保留「不写回 `manifest.json`」去处禁令
    （锚行断裂即红），又含「（无条件全局规则：」声明括注（括注被删即红）。
    """
    craft = read_ref("DIRECTING-CRAFT.md")
    assert lines_with(craft, "定锚取值的存放与重测", "不写回 `manifest.json`"), (
        "DIRECTING-CRAFT §5.1「定锚取值的存放与重测」行缺「不写回 `manifest.json`」"
        "去处禁令：锚行断裂，存放去处失锚（I-137）"
    )
    assert lines_with(craft, "定锚取值的存放与重测", "（无条件全局规则："), (
        "DIRECTING-CRAFT §5.1「定锚取值的存放与重测」行缺「（无条件全局规则：」"
        "声明括注：量出的数只对量过的那份 mp3 有效，是无条件全局规则，"
        "条件化即漂移（I-137）"
    )
