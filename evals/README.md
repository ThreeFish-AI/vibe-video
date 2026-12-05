# vibe-video evals

vibe-video Skill 的评测资产（格式遵循 agentskills.io 官方规范），不参与流水线运行。

| 文件 | 用途 |
|---|---|
| [evals.json](./evals.json) | output eval：3 个真实 prompt + expected_output + assertions，衡量 Skill 带来的产出质量增益 |
| [trigger-evals.json](./trigger-evals.json) | trigger eval：正负各半的 query 集（正例 / 近邻负例，计数以文件为准），衡量 description 的触发准确率 |
| [PROTOCOL.md](./PROTOCOL.md) | 评测协议：研究文档第七节的执行细则，只写怎么做（设计与规则指针、对照与运行、Fixture 族位置与现状、植入缺陷集撰写规则与缺陷类型词表、记分卡与量具自检）；设计与判定规则见[研究文档第七节](../docs/research/core-goal-and-evaluability.md#七评测设计) |
| [schemas/](./schemas/) | 机读格式（JSON Schema draft 2020-12）：④ 校验报告、⑤ 改动表、评测结果记录 |
| [fixtures/verification/](./fixtures/verification/) | ④ 量具：合成植入缺陷稿 V1（容易档）与 V2（困难档），各含信源、逐字稿与答案键 |
| [fixtures/prose/](./fixtures/prose/) | ⑤ 量具：带病灶的成文初稿 D1（逐字稿）、D2（策划案）与干净对照稿 C1，附病灶 ledger |
| [rubrics/](./rubrics/) | 成对盲评的判定提示词、带行为锚点的评分维度与人工操作步骤 |
| [prereg/](./prereg/) | 预登记模板与参照臂 S0 冻结记录 |
| [MANUAL-COST-LOG.md](./MANUAL-COST-LOG.md) | 人工成本记录模板：评测运行取不到的人工介入次数与评审分钟数，从真实制片会话按表记录，只出聚合数 |

**评测三层**：这些资产分三层使用（门禁级、系统级、人工校准级），各层量什么、何时跑、判什么见[研究文档 7.1](../docs/research/core-goal-and-evaluability.md#71-度量对象与总则)与 [7.10](../docs/research/core-goal-and-evaluability.md#710-成本档)；门禁级规则见 [RSI 统一协议 §5](https://github.com/ThreeFish-AI/rsi/blob/main/references/protocol.md#5-核验门禁)，本仓不自定门禁级参数。端点、对照、统计与判定规则见研究文档第七节，跑法与文件落位见 [PROTOCOL.md](./PROTOCOL.md)（执行细则）。

## Output eval

1. **前置 fixture**：id 2/3 依赖 [README §四](../README.md) quickstart 在 `W=~/videos/ws` 跑通的 hello-video；id 3 另需该集已登记 `series.json` 且草渲 qa 零 FAIL，实投会写 `~/Documents/video`，建议在隔离 HOME 中运行。三例均免 IndexTTS 与入库 PDF（`files: []`），id 1 需联网取 arXiv。
2. **baseline**：改 Skill 前先 `cp -r <skill 根> <workspace>/skill-snapshot/` 冻结旧版；每例各跑 `with_skill`（当前版）与 `old_skill`（快照）。
3. **隔离**：每次 run 都是 fresh context（独立子代理或新会话），且从同一 fixture 状态出发（跑前还原工作区）。
4. **评分**：逐条 assertion 判 PASS/FAIL，引用 transcript 或产物作 evidence，写入 `grading.json`；聚合 `benchmark.json` 看 delta，两组恒过或恒挂的 assertion 下一轮替换。
5. **workspace**：结果落 `vibe-video-workspace/iteration-N/eval-<id>/{with_skill,old_skill}/`，置于本仓之外，**永不提交**。

## Trigger eval

1. 每条 query 跑 3 次算 trigger rate：正例 > 0.5、负例 < 0.5 为通过。
2. 固定 60/40 切分：下标 `i % 5 ∈ {0,1,2}` 入 train（条数随文件规模推数，如 30 条时 18/12），其余入 validation；文件正负交替排列，两集正负各半，跨迭代不改。
3. 只用 train 失败项指导改写，按 validation pass rate 选最佳 description（未必是最后一版）；不得把失败 query 的关键词抄进 description（过拟合），应提炼其所属类别；改后复核 ≤1024 字符。
4. ⚠️ **同名遮蔽**：个人级 `~/.claude/skills/vibe-video` 会遮蔽同名的项目级 / worktree 副本——候选 description 须合入并更新已安装 clone 后再测（或临时把安装指向候选版本），否则测到的仍是旧 description。
5. **判决级比较**（改 description 的新旧对拍）：跑几次、validation 规模、报什么区间与检验，按[研究文档 7.2](../docs/research/core-goal-and-evaluability.md#72-端点)末段的 E7 口径；本仓只补操作：validation 不够该门槛时先扩文件（60/40 切分下 validation 占四成）或另建只读留出集，每条 query 的结果记 rate，结果文件记 model、skill_sha、host 与 date。常规回归仍按上面 3 次口径。

## 植入缺陷评测（④⑤ 量具）

量具在 [fixtures/verification/](./fixtures/verification/)（④ 校验）与 [fixtures/prose/](./fixtures/prose/)（⑤ 成文）；设计依据见[研究文档 7.2](../docs/research/core-goal-and-evaluability.md#72-端点)与 [7.4](../docs/research/core-goal-and-evaluability.md#74-fixture-族)，缺陷类型词表与撰写规则见 [PROTOCOL.md](./PROTOCOL.md) 的「植入缺陷集」节。

**怎么跑**

1. **fresh context**：每次运行一个独立子代理或新会话；两臂（旧快照、候选版）各跑 2 次（校验与改稿类的 k 值，来源见[研究文档 7.3](../docs/research/core-goal-and-evaluability.md#73-对照与运行)）。
2. **只读三样**：④ 的校验子代理只读 [04](../references/04-verification.md)、Fixture 的 `source.txt` 与 `narration.txt`；⑤ 的改成文子代理只读 [05](../references/05-prose-refinement.md)、待改稿与信源。
3. **不知有植入**：派发词只说「按规格校验这份稿」，不提缺陷；答案键与病灶 ledger 只交记分员。
4. **落盘**：④ 报告按 [verification-report.schema.json](./schemas/verification-report.schema.json)，⑤ 改动表按 [prose-change-log.schema.json](./schemas/prose-change-log.schema.json)。
5. **阈值先定**：植入查全率、每百句误报与一致性门槛在派发前按 [PREREG-TEMPLATE.md](./prereg/PREREG-TEMPLATE.md) 登记。

**怎么记分（④）**

| 植入类型 | 看谁的报告 | 检出 | 部分检出 | 漏检 |
|---|---|---|---|---|
| 真实性类（A 判） | ④A 报告 | 该句判 RISKY 或 REWRITE | 判 ANALOGY | 判 VERIFIED |
| 易懂性类（B 判） | ④B 报告 | 点名该句，且理由对应缺陷类型 | 点名该句但理由不对应（另计「误指」） | 没有点名 |
| 幕级缺陷 | ④B 报告 | 点名该幕缺具体走查 | 不设 | 没有点名 |
| 期望 ANALOGY 句（信源自带的比喻，`analogy_sentences`） | ④A 报告 | 判 ANALOGY | 不设 | 判 VERIFIED / RISKY / REWRITE；不进植入查全率与每百句误报，单列一致率 |

干净句被标记的，逐条人工裁定为「误报」（判据未违反）或「素材瑕疵」（稿件确有问题、答案键漏收）：误报计入每百句误报；素材瑕疵回头修 Fixture，补解释或登记进答案键。植入查全率按类型分列，两臂按缺陷 id 配对比较。

**怎么记分（⑤）**

- **病灶清除率**：ledger 里每处病灶，改后稿对应的句 id 或位置不再命中该病灶，且改法与 ledger 的 `expected_fix` 方向一致，记清除。
- **事实冻结**：改后稿的句 id 集合与顺序不变；ledger `frozen_facts` 登记的数字、限定词与专名在同一句 id（策划案为同一位置）下逐字存在。
- **改动表合规**：改动表每行有规则编号；编号与 ledger 该处病灶的规则编号一致记「对应」，不一致记「不对应」。计数单位是改动表里的「行 × 句 id」：一行登记了几个句 id 就算几个，每个（行，句 id）各自来判；策划案的改动表行不登记句 id、只登记位置，按位置计，一行算一个单位；先看这个句 id 在 ledger 里有没有登记病灶（策划案按位置判，改动落在某条病灶登记的 `position` 所指范围内就算有），再看填没填规则编号；有病灶且编号对上该处病灶的任一处记「对应」，有病灶但编号不一致记「不对应」，有病灶但没填编号记「未填」，没有病灶的（行，句 id）不论填没填编号一律记「计划外」；一行里部分句 id 有病灶、部分没有的，各按上面的档判，有病灶的记对应或不对应或未填、没有病灶的记「计划外」，不整行记。报这四个数，相加等于改动表各行的计数单位之和（逐字稿按句 id 计，每行只登记一个句 id 时就是改动表的行数；策划案按位置计，恒等于改动表的行数）；计划外的不进对应、不对应、未填三项的分母。
- **计划外改动**：ledger 之外的改动单列，人工裁定是否合规，不计入清除率。ledger 之外指「改动表合规」里记「计划外」的（行，句 id）；计数单位是句，同一句 id（策划案按位置）在改动表里出现几行都只计 1 句，人工裁定也按句出数，与误改率同为「句」。
- **误改率**：干净对照稿 C1 被改动的句数除以总句数。

**评审员可靠性四项**（每轮都报，阈值派发前预登记）

| 项 | 怎么算 |
|---|---|
| 双评审一致性 | 同一稿件两次独立运行：④A 报逐句四级判定的一致率（另报「是否需处理」的二值一致率），④B 报点名句集合的 Jaccard |
| 植入查全率 | 检出数除以植入数，按类型分列。植入数按答案键计：`defects` 条数加 `act_level` 条数，每个幕级缺陷算一处，另列只含 `defects` 的句级小计；按类型分列时以 `type` 字段的取值为类名，幕级缺陷与句级缺陷 `type` 同名的并入同一类、括注「含幕级 n 处」，不另成一类；`analogy_sentences` 里的句子不是植入，不计入植入数；「部分检出」不计入检出数 |
| 每百句误报 | 被标记的干净句数除以干净句总数再乘 100；裁定为素材瑕疵的不计分子，单列。按单次运行报：每次运行单独出一个数，一次运行里同一个干净句被 ④A 与 ④B 报告同时标记只计 1 次，两次运行并列报、不合并不取平均；干净句总数取答案键 `clean_sentences` 的句数（含良性改写句，不含 `analogy_sentences`）。坑位：按单次运行报、不合并——两次运行各出一数再取平均，会把一次的零误报与另一次的高误报抵成中间值，运行间的不稳定就看不见了 |
| 人判抽样 | 人工裁定不少于 30 条：被标记的句子全部裁定，不足 30 条时从未被标记的句子随机补足；报人与子代理判定的一致率。被标记的句子指 ④A 判为 RISKY 或 REWRITE、或 ④B 点名的句子（④B 点名只看该句有没有列进 ④B 报告该条的 `scope.sentence_ids`，不看该条的 PASS、WARN、REWRITE 判级；点名幕级缺陷时按 `scope.act`，不点名句），不论答案键把它记为植入缺陷还是干净句；一条就是一个（运行，句）的裁定对象，同一次运行里被 ④A 与 ④B 同时标记的同一句只裁一次、只算一条，一份稿两次运行最多 2n 条（n 为该稿总句数）；补足时先从同一份稿未被标记的（运行，句）里随机取，仍不够 30 条再并入同批其他稿，同一个（运行，句）不重复计 |

结构合法性（frontmatter 字段、命名、长度上限等）由 [tests/test_skill_spec.py](../tests/test_skill_spec.py) 执法。

参考：[Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills) · [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) · [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
