# 导演手艺知识库的引入：调研综合、方案比选与数据契约 roadmap

> **结论先行**：以按需读取的工艺层知识库（[references/DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md)）承载「怎么导」的导演知识（景别/运镜/转场/节奏/构图/动画原则），五个阶段规格只注入指针+核心规范；镜头语言用约定写法落位（`@shot:` 景别落画面列——`check_script.py` 的 `--check-motion` 只读动效列 `cells[3]`，零 parser 改动）；机械门族（词表门/eye-trace/read-time lint）作为后续 RSI roadmap 显式存证于本文，「先有数据再有门」。协议：I-048（[台账](../.agents/issue.md)）。

## 一、问题：夹缝层的系统性缺失

双 Explore 实证（2026-10-07）：`景别`/`运镜`/`anticipation`/`staging`/`eye-trace`/`转场语义`/`视觉节奏曲线` 在 references/scripts/tests/SKILL **全仓零命中**。既有视觉质量资产是「实战事故驱动的补丁式积累」（四定式 I-032、Visual Hook I-039、Morph Continuity、MODELING-PLAYBOOK）——每条有实证锚点但无理论坐标系组织，未知失败形态（节奏均质化、焦点漂移、眼动跳切、镜头无动机）无判据可依。

**夹缝定位**：08 运动层（frozen）管「怎么动」的机制正确；MODELING-PLAYBOOK 管「画什么」的策略经验；[03:99-107](../../references/03-narration.md) 已有**声音表演导演学**（故事弧分块+情绪起伏曲线+表演标点）——「怎么导」（镜头语言层）恰是两者都不管的夹缝，且视觉侧没有声音侧导演学的对应物。

## 二、六路调研 → 落位映射（17 原则）

调研维度：动画十二原则（Disney）[1] / 镜头语言（cinematography for motion graphics）/ 剪辑与节奏（Murch [2]、认知心理学 [3]）/ 视觉叙事（Kurzgesagt、3B1B 访谈、信息可视化文献 [4][7][8]）/ 科普频道方法论（TED-Ed、Veritasium——misconception-first 实证 [6]）/ 导演工作流（Pixar 访谈、storyboard 教学 [9]）。综合排序 17 条原则——完整索引表见 DIRECTING-CRAFT 头部（原则 → 手册节 → 执法面三列映射），此处只记映射决策：

| 调研原则簇 | 既有纹理可挂靠 | 零覆盖需新建 |
|---|---|---|
| 旁白锚定时序 | 08 铁律「`rel(beat,'句id')` 句边界推导」 | 词级落点（Land on the Word）拆三个量：启动提前量 / 落定同步带 / 剧透带，口径见[导演手艺 §5.1](../../references/DIRECTING-CRAFT.md)；ITU-R BT.1359 的毫秒阈 [5] 只作类比，不是本仓数值门 |
| Overview-First | 四定式 1「全景坐标先行」 | 回看密度规则（每 2–3 局部镜回拉全景）+ 回拉层级澄清（最近一级全景） |
| 消融对比/基线标尺 | 四定式 3/4 | — |
| 情绪曲线 | 03 声音导演规则 | 视觉张力曲线（景别行程、呼吸幕） |
| 隐喻角色化 | MODELING-PLAYBOOK 策展回路 | 隐喻注册表（02 视觉语言节增量） |
| 运镜/景别/转场 | `@动词` 词表 + pushIn 唯一先例 | 五档景别、动机律、转场语义三分法 |
| 节奏系统 | 记忆点 60–90s | 1/f 长短交替、时长底线、重音镜、呼吸幕 |
| 动画原则 | DUR 六档/easing 四条/spring 三档（token 已备） | AAS、Suppression、Eye-Trace 判据 |
| 数据本体红线 | 3D「弹簧过冲要钳行程」实践 | 泛化为 2D 全域红线 |

**回拉层级澄清（I-060 补）**：§4.1 回看密度规则的回拉目标定为「能同时看清当前焦点及其
直接上下文的最近一级全景（层级结构即父层）」，仅幕首或换层（§1.3 语义断裂）回到全片根
全景——依据是信息检索 mantra 的「overview 先行、zoom and filter 按需下钻」[10] 与
semantic zoom 文献的多层抽象按需切换 [11]（全图常驻反而是噪声）。

## 三、方案比选（G2）

### 3.1 知识落位比选

| 方案 | 取舍 | 决策 |
|---|---|---|
| A 知识库 + 指针注入（新建 references/DIRECTING-CRAFT.md，规格只带指针+核心规范） | 大写跨阶段手册家族先例（VOICE-CLONING 551 行 / INDEXTTS 784 行）；按需读取不常驻；08 已 6150 字全仓最大，继续追加 bury 新知识于中段（长上下文中段利用率下降） | **采纳** |
| B 全写进各阶段规格正文 | 违反 RSI.md:129 转移熵禁令精神；02「六节节名不动」gate 约束 | 否决 |
| C 进 MODELING-PLAYBOOK | 定位不同（建模=策略层经验、导演=语言本体）；手册 CAP=3000 撑不下；未验证的调研知识不是「经验条目」（不变量 15 精神——证据驱动策展） | 否决 |

### 3.2 镜头语言标注落位比选

| 方案 | 取舍 | 决策 |
|---|---|---|
| A 约定写法：`@shot:` 落画面列（archify 标注同列先例）、运镜复用动效列 `@动词`+动机散文 | **零 parser 改动**（check_motion 只读 cells[3]——check_script.py:973 实证）；误写动效列得「不在词表」WARN=免费护栏 | **采纳（本期）** |
| B 扩第六列（Camera 列） | Visual Lock「第 5 列=人工契约」定位被稀释；三份表格面同步；景别是画面属性与验收契约语义不符 | 否决 |
| C parser 扩展（`@cam/@frame/@focus` 落动效列 + parse_shot_tags + 词表门） | 执法强，但 `@cam:pushIn@p2-04` 不剥离时 MOTION_TAG_RE 污染出 `['cam','p2']` 双假动词（正则实测）——剥离顺序修正必须钉死回归；改动面大 | **deferred（roadmap）** |

### 3.3 交付形态比选

| 方案 | 取舍 | 决策 |
|---|---|---|
| 单 I-048（知识+约定+目检，零机器门） | 最小干预；首集实践产出校准数据 | **采纳** |
| 三期 I-048/049/050（契约→知识→门） | 执法强但公式常数未经本仓校准（eye-trace 九宫格/read-time 公式误报风险中级）；ISSUE-167/188 前车之鉴（假 WARN 毁信噪比） | 降级为 roadmap |

## 四、数据契约 roadmap（后续 RSI 的显式设计——本期不实施）

**「先有数据再有门」顺序论证**：本期约定写法先落，首集 `@shot` 实际使用率与失约样本恰是未来门族的校准输入；未校准的公式直接上门有 ISSUE-167（判据必须先在干净帧上验证零报警）与 ISSUE-188 的前车之鉴。

**触发条件**（满足其一即评估立项）：
1. ≥2 集实际使用 `@shot` 标注（有数据可校准）；
2. 出现「约定失真」事故（拼错档位无护栏漏到成片 / 运镜动机缺失成片后才发现）；
3. `tts.py` 词级时间戳（WordBoundary）落地（Land on the Word 机械审计的前置）。

**契约设计存证**（Plan B 调研产出，直接可用）：

```
动效列（第 4 列）标注族（与 @动词 同格同列）：
  @cam:<move>[@<句id>]   move ∈ {hold, pushIn, pullOut, pan, settle, tracking}
                         move≠hold 必须带动机锚句 id（锚句不存在 → FAIL，ISSUE-190 同类）
  @frame:<tier>          tier ∈ {ECU, CU, MS, WS, EWS}
  @focus:<cell>          cell ∈ 九宫格 {C,L,R,T,B,TL,TR,BL,BR}
  @stagger:<n>           波次数（read-time 预算输入）
  eye-trace-ok: <理由>   豁免注记（caption-dup-ok 立场：逃逸口必须存在且被记录）

门族（check_script.py，zh 完整门缺省）：
  [cam-vocab]      WARN   词表外 move（封闭枚举，声明了才管）
  [cam-anchor]     FAIL   动机锚句 id 不在 narration.json（渲染期才炸的跳号引用）
  [cam-motivation] WARN→FAIL（校准后晋升）  move≠hold 无锚句
  [eye-trace]      WARN   幕内相邻镜焦点 Chebyshev ≥2 格且无 pan/tracking 引导/豁免
  [read-time]      WARN   beatSec < 1.5 + 元素数×0.8–1.2（元素数取 @stagger:n，缺省 distinct @动词数）
报告（qa_frames.py）：--pacing  exit 0——逐幕 beat 时长表/方差/pattern-interrupt 密度

parser 顺序修正（必钉回归测试）：parse_motion_tags 先剥离 @cam/@frame/@focus 前缀 token
再跑 MOTION_TAG_RE——否则 @cam:pushIn@p2-04 污染出 ['cam','p2'] 双假动词（正则实测确认）。
词表 SSOT = check_script.py 模块常量 + docstring（check_playbook 常量先例）；
未来 frozen 相机原语落地后词表迁 hooks.ts use* 派生（与 @动词 同构）。
```

**frozen 化触发条件**（08 注入条款的存证）：≥2 集真实使用 pullOut/pan 且评审出现「组合约定失真」事故 ⇒ 另立 RSI 评估（届时 `@cam` 实现对账并入 `--check-motion`）。

### 4.1 落定同步带基线（I-101）

I-096 把词级落点拆成三个量时，「落定同步带」只写了「到位偏差以帧计」，没有可核对的口径与数值，导演手艺 §六 判据列的「帧上可核对」对它不成立。本节先量现状分布、判读分辨率与定锚误差，再据此定达标带；判据正文见[导演手艺 §5.1](../../references/DIRECTING-CRAFT.md)。

**测量时间与样本**：2026-11-29 至 11-30。三集章节成片（30 fps，各约 4 分钟）。两名抽取子各自通读分镜表与逐字稿，列出「X 词落位时 Y 入场」的声明，只留两名都判为入场或运镜类的，每集按序每 3 个取 1 个，共 65 个事件；每集另有一名定位子读场景代码，补元素的可读文字、入场方式、动画时长与锚点比例。

**方法**：whisper（medium 档）把识别字序列与已知逐字稿做全局对齐，取关键词首字的起始时间作起音（三集直接对上的字占 90% 至 94%；whisper 平均晚 0.03 秒，按 389 个可核对端点的中位数补回）；成片抽帧（960×540 灰度）做帧差检测，取启动帧与到位帧；元素归属由两名互不知情的看图子代理按「段前｜段后」截图完成，代号随机、不含时间信息；另抽 12 个已归属事件做连续帧盲读复核。

**事件的去向**：65 个事件里 36 个进主统计（两遍归属一致或相容、入场落在所在句内、主口径到位帧成立、实测启动与代码锚点相差在 −5 至 40 帧内）。没进的 29 个：11 个实测启动与代码锚点差得离谱，记存疑（归属或锚点还原有误，含 3 个只有一遍归属）；6 个两遍都没归属上（运镜只有 5% 缩放、元素只有 6 至 12 像素、恰逢整场切换等）；5 个只有一遍归属且未存疑（敏感性分析里并入，n=40 时各中位数相差不到 2 帧，结论不变）；4 个是已有元素点亮而不是入场；2 个两遍归属一致但检测器找不到「之后 10 帧不再变」的到位帧；1 个闪现后回落，到位帧没有定义。

**现状分布**（主集，n=36，单位帧）：

| 量 | 中位 | 四分位 | P10 | P90 |
| :--- | ---: | :--- | ---: | ---: |
| 入场动画时长（启动到到位） | 13 | 11 至 17.5 | 9 | 23 |
| 关键词时长 | 16.5 | 12 至 22 | 7 | 28 |
| 到位 − 关键词起音 | +17 | +9 至 +33 | 0 | +45 |
| 关键词起音 − 启动（正值为提前） | −4 | −16 至 +6.5 | −26 | +20 |
| 到位 − 关键词结束 | +2 | −8 至 +11 | −25 | +23 |

**各判据的现状命中**（主集，n=36）：

| 判据 | 命中 |
| :--- | ---: |
| 到位与关键词起音相差不超过 3 帧 | 6% |
| 到位与关键词起音相差不超过 8 帧 | 14% |
| 到位落在关键词起音前 3 帧至结束后 3 帧 | 47% |
| 到位落在关键词起音前 3 帧至结束后 6 帧 | 53% |
| 到位与关键词结束相差不超过 8 帧 | 44% |
| 启动提前量在 4 至 6 帧 | 0% |
| 启动不晚于关键词起音 | 31% |

读法：现行做法是动画跟着关键词起音启动（中位晚 4 帧），关键词说完时到位（中位晚 2 帧）。动画中位 13 帧与关键词中位 16.5 帧同量级，所以相对起音读是晚 17 帧，相对结束读是晚 2 帧。实测时规格写的「提前 4 至 6 帧启动、词音落下时到位」在样本里没有一例：按 4 至 6 帧提前启动、动画又要 11 至 17 帧，元素必然在起音后 5 至 13 帧才到位，两句话对多数动画时长本来就对不上。

**判读分辨率**：

| 环节 | 读数 | 依据 |
| :--- | :--- | :--- |
| 关键词起音 | 约 ±3 帧 | 可核对端点上 whisper 偏差的 P10 至 P90 在 −0.10 至 +0.11 秒之间；句首与短语首两种位置的偏差中位数只差 0.02 秒；谱通量吸附与原值相差中位 0.5 帧、最大约 3 帧 |
| 启动帧 | 中位差 2.5 帧（最大 20 帧） | 12 个复核事件；差 20 帧的那一个，盲读没把起跳前的轻微回拉算作启动，只报了主移动 |
| 到位帧 | 中位差 3.5 帧（12 个里 11 个不超过 5 帧） | 淡入收尾的最后几帧变化极小，人眼判「不再变」比阈值早或晚几帧，方向不固定 |
| 检测器与代码 | 启动比锚点晚 6 帧（四分位 5 至 9）；到位比名义结束晚 4 帧（四分位 1 至 7） | 33 个能还原锚点的事件；淡入类动画头几帧肉眼与阈值都辨不出，属预期滞后 |

按预登记规则，分辨率取 4 帧，大于 1.5 帧的线：候选带「关键词起音 ± 3 帧」窄于分辨率，核实不了。

**定锚误差**（只拿得到句级时间时，能把关键词定到多准）：

| 估计法 | 误差（帧） | 样本 |
| :--- | :--- | :--- |
| 句内字数比例（句起音 + 关键词首字前的字数 ÷ 非标点字数 × 句语音时长） | 中位 2，P75 7，P90 9，P95 16；不超过 3 帧 62%，不超过 8 帧 83%，不超过 10 帧 91% | 全部 65 个事件 |
| 场景代码里手取的比例 | 中位 9.5，P90 31 | 主集里能还原锚点的 33 个 |

字数比例估计的误差落在「半个关键词时长 + 3 帧」以内的占 94%（主集）。也就是说，按字数比例定锚，入场的启动与到位可以落在关键词发声区间内；手取比例做不到。

**达标带怎么取**：取关键词发声区间（起音前 3 帧至结束后 6 帧），不取「起音 ± 3 帧」。后者窄于 ±4 帧的判读分辨率，字数比例定锚也只有 62% 能进 ±3 帧；前者按关键词中位时长 16.5 帧算带宽约 25 帧，字数比例定锚的误差 94% 落在「半个关键词时长 + 3 帧」以内，现状命中 53%（结束后 3 帧的变体是 47%）。两端余量取 3 与 6 帧：到位帧判读分辨率是 ±4 帧，晚到一侧留 6 帧；早到一侧取 3 帧（30 fps 下约 100 毫秒），再早就有抢跑感。

**结论**：① 「落定同步带」的达标带取「关键词起音前 3 帧至结束后 6 帧」，口径是到位偏差 = 元素到位帧 − 关键词起音帧；它是抽帧加听感核对的判据，不是机器门。② 制片时拿不到词级时间，关键词时刻按句内字数比例估（中位 2 帧、P90 9 帧），不手取比例。③ 提前量随动画时长走，约等于动画时长减半个关键词时长，4 至 6 帧只是 13 帧左右动画的典型值。

**局限**：三集是连续章节，场景代码同源，结论对其他系列是否成立没有量；关键词起音的真值没有人工标注，whisper 的时间只在句首与短语首（停顿之后）有静音沿可核，句中连续语流里无法直接核；样本成片的配音未提速，提速后的语速下帧数会等比缩小；强调类（已有元素点亮）与运镜类事件没有进统计。词级时间戳（上文触发条件 3）落地之前，任何帧数容差都只能靠抽帧加听感核对，做不成机器门；whisper 词级时间戳的偏移特性另见[核心目标调研](core-goal-and-evaluability.md)。

## 五、撤销条件与已知局限

- **撤销条件**：若 `@shot` 约定在 ≥3 集中零使用（Agent 不认领），说明约定写法的摩擦大于价值——撤销画面列约定、改走 roadmap 的动效列契约或纯目检路线；DIRECTING-CRAFT 知识本体不受影响（§二–§七判据独立于标注形态）。
- **已知局限**：① `@shot` 拼写错误本期无机器护栏（目检兜底）；② read-time 公式常数（1.5s 基线、0.8–1.2s/元素——segmenting 口径 [3]；13 CPS——通用阅读速度估值）来自文献未经本仓校准，仅作人工判据参考；③ eye-trace 「1/3 屏宽」是文献阈值的一维近似 [2]，帧上人工判读有主观带；④ 声音 cue 轨（原则 17）不落地——BGM 留空轨是 02「不做的事」既有边界，推翻须用户决策。

## References

[1] F. Thomas and O. Johnston, *The Illusion of Life: Disney Animation*. New York: Disney Editions, 1981（动画十二原则原始出处）.
[2] W. Murch, *In the Blink of an Eye: A Perspective on Film Editing*, 2nd ed. Los Angeles: Silman-James Press, 2001（剪辑六律、eye-trace）.
[3] R. E. Mayer, *Multimedia Learning*, 3rd ed. Cambridge: Cambridge Univ. Press, 2020（redundancy/signaling/segmenting 原则）.
[4] J. Heer and G. Robertson, "Animated transitions in statistical data graphics," *IEEE Trans. Vis. Comput. Graph.*, vol. 13, no. 6, pp. 1240–1247, 2007（动画转场优于静态跳切的实证）.
[5] ITU-R BT.1359-1, *Relative time-advance of sound with vision*. Geneva: ITU, 1998（音画异步感知不对称阈）.
[6] D. E. Muller, "Designing effective multimedia for physics education," Ph.D. dissertation, Univ. of Sydney, Sydney, Australia, 2008（clear-explanation 零增益与 misconception-first 三段式实证——Veritasium 创始人的博士研究）.
[7] J. Hullman, "Why authors don't visualize uncertainty," *IEEE Trans. Vis. Comput. Graph.*, vol. 26, no. 1, pp. 10–14, 2020（图解叙事的注意力引导）.
[8] B. Tversky, J. B. Morrison, and M. Bétrancourt, "Animation: Can it facilitate?," *Int. J. Hum.-Comput. Stud.*, vol. 57, no. 4, pp. 247–262, 2002（动画有效性的边界条件——时机与编排）.
[9] Kurzgesagt 团队制作流程与色彩策略的公开分享 [Online]. Available: <https://kurzgesagt.org/>；3Blue1Brown（G. Sanderson）关于 Manim 设计哲学与动画作为注意力语言的公开访谈 [Online]. Available: <https://www.dwarkesh.com/p/grant-sanderson>；TED-Ed 动画协作模式（educator–animator collaboration，动画承载讲解的一部分）[Online]. Available: <https://ed.ted.com/>。

[10] B. Shneiderman, "The eyes have it: A task by data type taxonomy for information visualizations," in *Proc. IEEE Symp. Visual Languages*, Boulder, CO, USA, 1996, pp. 336–343, doi: 10.1109/VL.1996.545307（"Overview first, zoom and filter, then details-on-demand" 信息检索 mantra 的原始出处——回拉层级澄清的主依据）.

[11] K. Perlin and D. Fox, "Pad: An alternative approach to the computer interface," in *Proc. 20th Annu. Conf. Computer Graphics and Interactive Techniques (SIGGRAPH)*, Anaheim, CA, USA, 1993, pp. 57–64, doi: 10.1145/166117.166125（semantic zooming 概念的提出——多级抽象按需切换、细节渐次浮现，佐证「最近一级全景」而非全图常驻）.
