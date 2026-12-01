# 成文 Fixture：出处声明与使用说明

> **结论先行**：`D1-narration-draft.txt` 与 `D2-planning-draft.txt` 是 Stage ⑤ 成文优化的带病灶初稿，`C1-narration-clean.txt` 是 D1 的干净对照稿，[ledger.json](./ledger.json) 登记每处病灶与冻结事实。全部由 AI 子代理于 2026-11-25 自撰，内容虚构，事实面逐句可回溯到 [V2 信源](../verification/V2/source.txt)；许可随仓库（MIT，见仓库根 [LICENSE](../../../LICENSE)）。

## 文件

| 文件 | 稿型 | 规模 | 刻意植入的病灶 |
|---|---|---|---|
| [D1-narration-draft.txt](./D1-narration-draft.txt) | 逐字稿初稿（v2，已过双重校验） | 29 句三幕 | 20 处：幕内平铺无分段 3、破折号密度 7、「不是……而是……」2、段末小结 3、逗号悬置半句 2、三项并列 3 |
| [D2-planning-draft.txt](./D2-planning-draft.txt) | 说明体策划案初稿（六节） | 6 节 | 6 处：节首句不是结论 1、话题标签式小标题 2、叙事要点名词堆叠 1、通用段落 1、边界没写取舍理由 1 |
| [C1-narration-clean.txt](./C1-narration-clean.txt) | 逐字稿干净对照稿 | 29 句三幕，句 id 与 D1 一一对应 | 0 处；它是 D1 每处病灶的修法示范 |
| [ledger.json](./ledger.json) | 病灶 ledger 与冻结事实清单 | 26 处病灶、冻结事实若干 | 不适用 |

- 素材用 `.txt` 扩展名：Fixture 是素材，不是知识文档，不进知识索引。
- 规则编号以 [05](../../../references/05-prose-refinement.md) 现文为准（`四-8`、`L2-4`、`Z9` 一类）；05 改号时同批改 ledger。
- ledger 只登记刻意植入的病灶。稿件里可能有没登记、但 ⑤ 按规则也能改的地方，那些改动按「计划外改动」处理，见下。

## 使用说明

- 条件：派改成文子代理。做法：只给三样东西，[05](../../../references/05-prose-refinement.md)、待改稿、V2 信源；每次运行 fresh context。坑位：子代理读到 ledger，量到的就不是病灶识别能力。
- 条件：记分。做法：以 ledger 为真值，病灶句被改掉且改法与 `expected_fix` 方向一致记清除；ledger 之外的新增改动单列为「计划外改动」，人工裁定是否合规，不计入清除率。坑位：把合规的计划外改动算成误改，或把没登记的病灶算成清除。
- 条件：用对照稿 C1。做法：同样跑 ⑤，理想结果是不改动或只有带规则编号的合规改动；C1 的改动率就是成文优化的误改率。
- 事实冻结的真值是 ledger 的 `frozen_facts`：每句登记的数字、限定词与手势类型名，在改后稿的同一句 id（策划案为同一位置）下逐字存在。
- 条件：制作对照臂快照。做法：剔除 `evals/` 与 `tests/`。坑位：ledger 泄进被测上下文。
- 条件：修改 05 或撰写新稿。做法：规格与新稿不抄本目录的病灶原句。坑位：病灶句进了规格，模型照着规格就能认出这一句。

跑法与记分见 [README](../../README.md) 的「植入缺陷评测」节；端点定义见[研究文档 7.2](../../../docs/research/core-goal-and-evaluability.md#72-端点)。
