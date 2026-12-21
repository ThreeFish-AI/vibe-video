# 知识索引（全仓文档的唯一索引）

本文件是仓内文档的全量索引。README「文档地图」只列入口文档并指向这里；文档目录有增删、改名或迁移时，同一次提交里同步本表。目录布局遵循 [Agent Skills 规范](https://agentskills.io/specification)（I-008）。

## 入口与路由

| 文档 | 内容 | 读者 |
|---|---|---|
| [SKILL.md](../../SKILL.md) | Skill 路由壳：任务分流、工作流、十阶段速查、关键不变量、运行时陷阱、按需加载 | Agent（激活即加载） |
| [README.md](../../README.md) | 门面：核心能力、安装、前置依赖、Quickstart、许可 | 人 |
| [CHANGELOG.md](../../CHANGELOG.md) | 版本史与迁移记录 | 人 / Agent |

## 机制契约与阶段规格（references/）

| 文档 | 内容 |
|---|---|
| [PIPELINE.md](../../references/PIPELINE.md) | 机制 SSOT：路径变量 `$T/$W/$P/$V` 唯一定义、环境变量注册表、目录约定、脚本清单、`pipeline.toml` 字段表、交付归档、复用边界、双语渲染、新集脚手架清单 |
| [stages.toml](../../references/stages.toml) | 全部阶段的唯一机器可读声明（id / 序号 / 规格指针 / 子命令 / 通过门） |
| [01](../../references/01-source-extraction.md) · [02](../../references/02-planning.md) · [03](../../references/03-narration.md) · [04](../../references/04-verification.md) · [05](../../references/05-prose-refinement.md) · [06](../../references/06-storyboard.md) | 内容层阶段规格 ①–⑥：信源取证、策划、逐字稿、双重校验、成文优化、分镜 |
| [07](../../references/07-tts-voice.md) · [08](../../references/08-remotion-implementation.md) · [08b](../../references/08b-hyperframes-implementation.md) · [09](../../references/09-render-qa.md) · [10](../../references/10-final-render.md) | 生产层阶段规格 ⑦–⑩（⑧ 按引擎分两支：Remotion 读 08，HyperFrames 读 08b） |
| [ENGINE-ROUTING.md](../../references/ENGINE-ROUTING.md) | 视频引擎路由协议：输入特征 F0 至 F9、R0 至 R9 决策表与判定流程（表图 ID 由测试钉住）、建集预判与 ② 定案、planning.md 引擎声明与 `pipeline.py check` 一致性门、回退与改判（I-146） |
| [VOICE-CLONING.md](../../references/VOICE-CLONING.md) | 声音克隆操作手册：部署、样本、风格档、合成、缓存、排障 |
| [INDEXTTS-2.5-ADVANCED.md](../../references/INDEXTTS-2.5-ADVANCED.md) | 上游能力面与进阶：机制循证、配音质量提升路线图 |
| [PRON-GLOSSARY.md](../../references/PRON-GLOSSARY.md) | 易错字台账：发音标注跨集复用表 |
| [MODELING-PLAYBOOK.md](../../references/MODELING-PLAYBOOK.md) | 动效画面建模手册（有界经验库，门 `check_playbook.py`） |
| [DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md) | 导演手艺知识库：镜头语言/节奏/动画原则/导演级审查判据（`@shot` 词表 SSOT，I-048） |
| [SERIES-INTRO.md](../../references/SERIES-INTRO.md) | 系列片头资产契约：独立音轨/静音带 T 表方法论/改稿五同步/双语 drift 登记/NARRATION-SUBS 口播容器命名约定（I-051） |

## 元机制、评测与研究

| 文档 | 内容 |
|---|---|
| [RSI.md](../../RSI.md) | 自改进回路（通用协议已上收统一仓库 [ThreeFish-AI/rsi](https://github.com/ThreeFish-AI/rsi)）：仓内触发分流、ledger 纪律、子代理附加纪律、统一 G0–G4 门禁指针与 machine_checks、不变量保护清单、建模经验分支 |
| [issue.md](./issue.md) | RSI ledger（`I-xxx`，头部索引表 + 主体详情双层） |
| [evals/README.md](../../evals/README.md) | 输出质量评测、触发评测与植入缺陷评测（④⑤ 量具）的跑法与记分口径（`evals.json` / `trigger-evals.json`） |
| [evals/PROTOCOL.md](../../evals/PROTOCOL.md) | 评测协议：研究文档第七节的执行细则，只写怎么做（设计与规则指针、对照与运行、Fixture 族位置与现状、植入缺陷集撰写规则与缺陷类型词表、记分卡与量具自检）（I-098） |
| [evals/schemas/](../../evals/schemas/) | 机读格式（JSON Schema）：④ 校验报告、⑤ 改动表、评测结果记录（I-098） |
| [fixtures/verification/](../../evals/fixtures/verification/)（[PROVENANCE](../../evals/fixtures/verification/PROVENANCE.md)）· [fixtures/prose/](../../evals/fixtures/prose/)（[PROVENANCE](../../evals/fixtures/prose/PROVENANCE.md)） | ④⑤ 量具：合成植入缺陷稿 V1/V2 与答案键；带病灶成文初稿 D1/D2、干净对照稿 C1 与病灶 ledger；出处声明与使用说明（I-098） |
| [blind-pairwise-judge.md](../../evals/rubrics/blind-pairwise-judge.md) · [checklist-content.md](../../evals/rubrics/checklist-content.md) · [checklist-structure.md](../../evals/rubrics/checklist-structure.md) · [rubrics/README.md](../../evals/rubrics/README.md) | 成对盲评判定提示词、带行为锚点的评分维度、去标识与打乱标签的人工步骤（I-098） |
| [PREREG-TEMPLATE.md](../../evals/prereg/PREREG-TEMPLATE.md) · [S0-FREEZE.md](../../evals/prereg/S0-FREEZE.md) | 预登记模板；参照臂 S0（a7debf9）冻结记录、用途与取用方式（I-098） |
| [MANUAL-COST-LOG.md](../../evals/MANUAL-COST-LOG.md) | 人工成本记录模板：评测运行取不到的人工介入次数与评审分钟数，从真实制片会话按表记录，口径与汇总规则（I-098） |
| [modeling-experience-distillation.md](../research/modeling-experience-distillation.md) | 建模经验有界沉淀的理论、证据（IEEE 引用）与方案比选 |
| [prose-refinement.md](../research/prose-refinement.md) | ⑤ 成文优化的语料取证、理论依据（IEEE 引用）与方案比选（落位 / 插入位置 / 执法力度） |
| [dependency-policy-and-asset-tools.md](../research/dependency-policy-and-asset-tools.md) | 依赖版本策略比选、HyperFrames 复核（vs Remotion）与 text-to-cad 评估（I-016 循证） |
| [motion-engineering.md](../research/motion-engineering.md) | Visual Lock、Morph Continuity、过渡/循环抽帧验收与 Motion Blur opt-in 的方案依据 |
| [directing-craft.md](../research/directing-craft.md) | 导演手艺知识库的调研综合、方案比选（G2）、机械门族数据契约 roadmap（I-048）、回拉层级依据（I-060 补）与落定同步带实测基线（I-101） |
| [understand-anything.md](../research/understand-anything.md) | Understand-Anything 工程能力融入评估：事实快照（钉版）、图谱字段 S0/S1/L 定级、引入形态八案比选与概念移植采纳清单（I-060） |
| [opus5-video-techniques.md](../research/opus5-video-techniques.md) | Opus 5.5 视频生态五仓评估：onetake carry score / lemo-opuscar 风格骨架与原创配乐路线 / Remotion 官方 skill 对读 / 反模式交叉核对，引入形态七案比选与待信号清单（I-068） |
| [anatomy-skill.md](../research/anatomy-skill.md) | Anatomy skill（等距机器图解）精读与通俗拆解：真实数字单一模型、几何审计归零、反糊弄与苛刻自验五组机制，含实测复跑与破坏性实验（I-071） |
| [anatomy-skill-mapping.md](../research/anatomy-skill-mapping.md) | Anatomy ↔ vibe-video 机制映射报告：10 条映射判定（7 对齐 / 2 并入 / 1 落地），另 4 项暂缓住 ledger，净增量收敛于规模成本门控行为学（I-071） |
| [moneyprinterturbo-mapping.md](../research/moneyprinterturbo-mapping.md) | MoneyPrinterTurbo ↔ vibe-video 机制映射报告：画面拼接机制与底层规律、核心争议共 13 个机制点的判定（7 已对齐 / 3 只差本仓执法残差 / 3 不可迁移），需引入的机制为零；净增量是六处仓内残差的登记（I-118 至 I-123）与两处事实订正（I-116） |
| [core-goal-and-evaluability.md](../research/core-goal-and-evaluability.md) | 核心目标重审与可评测改进：核心目标重述与度量原则、理论与行业实践证据（IEEE 引用）、现状盘点与实测基线、缺口映射、候选改进方案比选与分阶段计划、以客观端点为主的评测设计、不做与待信号清单及撤销条件（I-093）、本批实测效果（I-109） |
| [video-engine-dual-audit.md](../research/video-engine-dual-audit.md) | 视频引擎双引擎审计：再评估触发器现状核验（一手来源，IEEE 引用）、HyperFrames 与 Remotion 八维能力矩阵、同样本试跑实证、原论据化解与撤销条件（I-146） |
| [video-engine-dual-implementation-plan.md](../research/video-engine-dual-implementation-plan.md) | 双引擎实施方案（已批准）：硬约束、改动清单与爆炸半径、A 至 D 四期验收、关键设计决策、SemVer 建议与 owner 四项决策（I-146） |

## 资产

| 路径 | 内容 |
|---|---|
| [assets/video-skeleton/](../../assets/video-skeleton/) | 分集 Remotion 骨架模板（档位与漂移判据见其 `skeleton.toml`） |
| [SVG Visual Renderer](../../assets/video-skeleton/video/src/visual/index.ts) | frame-driven SVG path draw/Morph/path-follow；React 封装见 [VisualLayer.tsx](../../assets/video-skeleton/video/src/components/VisualLayer.tsx)，行为测试通过 `pnpm test:visual` 运行 |
| [assets/workspace/](../../assets/workspace/) | 内容工作区模板（`scaffold.py --init-workspace` 实例化） |
| [assets/quickstart/](../../assets/quickstart/) | README Quickstart 的两幕示例场景与成片 Demo 动图（`hello-video.gif`） |
| [docs/diagrams/](../diagrams/) | 架构图源（archify HTML / PNG、mermaid 源），每图一目录（对齐全局 Archify 规范）；pipeline-layers 另入库 candidate JSON 与 finalize 四门回执，其余旁车由 deliver 重生、不入库；重出时加 `--no-update-notice`（回执记录的 deliver 命令已带），照回执重出与入库 HTML 逐字节相同 |
