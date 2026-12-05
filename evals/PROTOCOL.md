# 评测协议（vibe-video 量具）

本文件是[研究文档第七节](../docs/research/core-goal-and-evaluability.md#七评测设计)的执行细则，只写怎么做：对照臂怎么搭、运行怎么留痕、Fixture 在哪里、植入稿怎么写、记分卡怎么填。度量对象、六条总则、评测三层、端点 E1 至 E7、盲评规则、统计与判定规则以研究文档为准，本文件不复述。本协议只量不改：不改任何阶段规格、脚本与门禁，也不给 RSI 门禁开例外。

**目录**：一、设计与规则指针 · 二、对照与运行 · 三、Fixture 族与入仓边界 · 四、植入缺陷集 · 五、记分卡、结果文件与量具自检

## 一、设计与规则指针

| 要查什么 | 去哪里 |
|---|---|
| 度量对象、六条总则、评测三层、每个改进项恰好一个主端点 | [研究文档 7.1](../docs/research/core-goal-and-evaluability.md#71-度量对象与总则) |
| 端点 E1 至 E7 各量什么、真值来源、所属层与维度；E6 的两套口径；E7 的判决级口径 | [研究文档 7.2](../docs/research/core-goal-and-evaluability.md#72-端点) |
| 两臂、每臂运行次数、第三臂的规则 | [研究文档 7.3](../docs/research/core-goal-and-evaluability.md#73-对照与运行)；操作见本文件第二节 |
| Fixture 族的对应阶段、素材与真值定义 | [研究文档 7.4](../docs/research/core-goal-and-evaluability.md#74-fixture-族)；位置与现状见本文件第三节 |
| 盲评规则：适用面、评判者、正反两序、聚合规则、A/A 校准与对照、同族评判 | [研究文档 7.5](../docs/research/core-goal-and-evaluability.md#75-盲评规则)；人工操作步骤见 [rubrics/README.md](./rubrics/README.md) |
| 门禁级盲评回放的场景数、胜出的场景贡献数与重跑规则 | [RSI 统一协议 §5](https://github.com/ThreeFish-AI/rsi/blob/main/references/protocol.md#5-核验门禁)；本仓不自定门禁级参数 |
| 统计方法、样本量、三态判定、护栏、一致性门槛、量具与处理分离 | [研究文档 7.6](../docs/research/core-goal-and-evaluability.md#76-统计与判定) |
| 提升指数与记分卡的口径 | [研究文档 7.7](../docs/research/core-goal-and-evaluability.md#77-提升指数的口径)；列定义与填法见本文件第五节 |
| 与 RSI 门禁的衔接、Fixture 兼作盲评场景集 | [研究文档 7.8](../docs/research/core-goal-and-evaluability.md#78-与-rsi-盲评回放的衔接) |
| 读数前先看的效度威胁与对策 | [研究文档 7.9](../docs/research/core-goal-and-evaluability.md#79-效度威胁与对策) |
| 三层各自的规模与何时跑 | [研究文档 7.10](../docs/research/core-goal-and-evaluability.md#710-成本档) |
| 已测旧值：④ 规格的试点读数与本批逐条目读数 | [研究文档 7.12](../docs/research/core-goal-and-evaluability.md#712-基线试点现行--规格的检出率)、[研究文档 7.13](../docs/research/core-goal-and-evaluability.md#713-本批实测效果截至-main-587565a) |

## 二、对照与运行

| 规则 | 条件 | 做法 | 坑位 |
|---|---|---|---|
| 两臂 | 所有比较 | 旧臂取冻结 commit 的整树快照，候选臂取待评 commit；两臂各装成独立的 skill 副本 | 两臂共用同一份安装，量到的只是一臂 |
| 快照剔除 | 制作对照臂快照 | 从旧快照里剔除 `evals/` 与 `tests/`，防评测集与答案键泄进被测上下文 | 对照臂读到答案键，检出率虚高 |
| 每格运行次数 | 按任务类型 | k 值与配对规则见[研究文档 7.3](../docs/research/core-goal-and-evaluability.md#73-对照与运行)，触发判决级比较的次数见 [7.2](../docs/research/core-goal-and-evaluability.md#72-端点)末段的 E7；k 填进预登记第 6 节，每次运行的序号按「留痕」行记进运行摘要供配对 | 见研究文档 7.3 与 7.9 |
| 运行顺序 | 同一会话连跑多臂 | 臂序交替或随机，写进预登记 | 固定先旧后新，会话状态与注意力漂移和臂混淆 |
| 预登记 | 任何新旧比较派发前 | 按 [PREREG-TEMPLATE.md](./prereg/PREREG-TEMPLATE.md) 填好并落盘；最小可检出差异按样本量算出后登记，结论只在该量级内成立 | 看到结果再改阈值，该轮结论作废 |
| 参照臂 S0 | 需要固定参照 | 按 [S0-FREEZE.md](./prereg/S0-FREEZE.md) 取整树快照并剔除 `evals/` 与 `tests/`；S0 不前移 | 拿当前检出去掉本地改动当 S0，会混进后来合入的提交 |
| 留痕 | 每次运行 | 落运行摘要（模型、skill_sha、宿主、日期、是否 fresh context、运行序号、结果），结果按 [eval-result.schema.json](./schemas/eval-result.schema.json) 落盘 | 结果不记模型与日期，事后无法归因 |
| 成本并列 | 任何比较 | 并报哪些成本项、评测运行与真实制片会话两套口径怎么分，见[研究文档 7.2](../docs/research/core-goal-and-evaluability.md#72-端点)的 E6；评测运行里取不到的人工介入次数与评审分钟数，从真实制片会话按 [MANUAL-COST-LOG.md](./MANUAL-COST-LOG.md) 记录后并报 | 只报质量不报成本，改进可能只是把成本挪给了评审者 |
| 产物落位 | 所有运行 | 原始产物与转录留仓外工作区，永不提交；回仓只有汇总数 | 转录里带着工作区路径与分集内容 |

运行前检查：个人级安装的同名 skill 会遮蔽项目级或 worktree 副本，评测前先确认被测会话加载的是哪一份；配音摘要缓存会让两臂共享产物，每臂用独立的工作区副本或先清缓存。

## 三、Fixture 族与入仓边界

各族量什么阶段、素材与真值的定义、对应哪个端点，见[研究文档 7.4](../docs/research/core-goal-and-evaluability.md#74-fixture-族)；本节只记位置与现状。

| 族 | 位置 | 现状 |
|---|---|---|
| F1 信源到逐字稿 | [V1](./fixtures/verification/V1/) 与 [V2](./fixtures/verification/V2/) 的 `source.txt` | 信源已建（与 F2 共用两份）；题库未建 |
| F2 校验 | [fixtures/verification/](./fixtures/verification/) | 已建 |
| F3 成文 | [fixtures/prose/](./fixtures/prose/) | 已建 |
| F4 迭代与交付 | [evals.json](./evals.json) 的三个用例 | 已建（无 runner，手工或仓外跑） |
| F5 无关护栏 | 无 | 未建 |
| F6 触发 | [trigger-evals.json](./trigger-evals.json) | 已建 |
| F7 成片 | 已交付成片（本机只读） | 私有，只出汇总数 |

F1、F3 与 F5 兼作 RSI 盲评回放的场景集，规则见研究文档 7.8；其中 F1 的题库与 F5 尚未建，见上表「现状」。

入仓边界：规则见研究文档 7.1 第 5 条与 7.9，本节只记扫描项。真实分集内容、集名、工作区名、本机路径、声音样本路径与音频一律不进 `evals/`；汇总数样本少到能反推到单集时不发布；入仓前过第五节「量具自检」。各 Fixture 的出处声明与使用说明见其目录下的 PROVENANCE.md。

## 四、植入缺陷集

A 层与 B 层分开报、B 层原句只住私有工作区、多稿少条、答案键独立裁定与防泄露三件事见[研究文档 7.2](../docs/research/core-goal-and-evaluability.md#72-端点)；本节只记撰写与记分的操作规则和词表。

| 规则 | 条件 | 做法 | 坑位 |
|---|---|---|---|
| 一句一处 | 撰写植入稿 | 每个缺陷句的植入缺陷恰好一处；良性改写句与干净句列入 clean | 一句多缺陷，检出与漏检无法归因到类型 |
| 难度分层 | 选稿 | 每稿在答案键 `difficulty_tier` 标难度档；两档的素材要求与为什么必须有困难档，见[研究文档 7.12](../docs/research/core-goal-and-evaluability.md#712-基线试点现行--规格的检出率)末两条（倒数第二条是容易档的旧值，末条是困难档的素材要求） | 只用容易档，天花板效应让新旧差值显现不出来 |
| 列出没法核验的判据 | 记分 | 记分卡列出本次没法核验的判据（如依赖机器面的密度预算、依赖策划案的钩子选定一致性） | 没法核验的判据被默认为通过 |

缺陷类型词表（答案键 `type` 字段的取值）：

| type | 中文 | 判定方 | 说明 |
|---|---|---|---|
| `unsupported-claim` | 无依据断言 | A | 信源没有的说法，或把前提说成结论 |
| `number-distortion` | 数字口径走样 | A | 单位、分母、比较方向或计时基准走样 |
| `dropped-qualifier` | 限定词丢失 | A | 适用范围、主观性等限定被抹掉 |
| `causal-overreach` | 相关说成因果 | A | 相关表现被写成因果或单调规律 |
| `missing-attribution` | 转述缺归属 | A | 他人的分析被说成既成事实 |
| `over-simplification` | 过度简化改变原意 | A | 简化之后意思变了 |
| `term-before-explanation` | 术语先用后讲 | B | 术语首次承担载荷时没有白话解释 |
| `dangling-reference` | 跨幕悬空指代 | B | 要观众回翻才能确认所指 |
| `no-worked-example` | 核心机制幕无具体走查 | B（幕级） | 整幕只有抽象规则 |

A 指 [04](../references/04-verification.md) A 节真实性校验，B 指 04 B 节易懂性评审。跑法与记分见 [README](./README.md) 的「植入缺陷评测」节。

## 五、记分卡、结果文件与量具自检

记分卡每个端点一行，列固定如下（示例行只示意填法，数值不是实测；已填的记分卡见研究文档 7.12 与 7.13）：

| 维度 | 层 | 端点 | 旧 | 新 | 配对差 | 95% 区间 | n | 检验 | 一致性 | 判定 |
|---|---|---|---|---|---|---|---|---|---|---|
| 真实性 | 内容产物 | E2 植入缺陷检出率，写明稿与难度档 | 示意 | 示意 | 示意 | 示意 | 示意 | McNemar | 示意 | 示意 |

结果文件每条记录对应记分卡一行，按 [eval-result.schema.json](./schemas/eval-result.schema.json) 落盘，与预登记记录同目录保存，只含汇总数；已测旧值的出处与用法见 [S0-FREEZE.md](./prereg/S0-FREEZE.md) 与研究文档 7.12、7.13。

量具自检（每次扩充或改版 Fixture 后人工过一遍，结果贴进条目 PR）：

- 全部 JSON 可解析；schema 文件声明 draft 2020-12。
- 答案键的句 id 都在对应逐字稿里；clean、defects 与 analogy（`analogy_sentences`，未声明视为空）两两不相交，三者并集等于全部句 id；良性改写句与干净句都在 clean。
- 答案键登记的改后文本与逐字稿对应句逐字一致；登记了反证引文的缺陷，引文是信源原文的子串。
- 成文 ledger 的句 id 都在对应稿里；冻结事实清单的字符串在该句里逐字存在。
- `evals/` 下没有可执行文件；文内没有真实分集内容、集名、工作区名与本机路径。
