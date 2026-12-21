# 视频引擎路由协议：按任务特征在 Remotion 与 HyperFrames 之间选型

> **适用**：每个新集在建集与 ② 策划时按本协议判渲染引擎。选型证据见 [审计报告](../docs/research/video-engine-dual-audit.md)，实施分期见 [实施方案](../docs/research/video-engine-dual-implementation-plan.md)，台账 [I-146](../docs/.agents/issue.md)；HF 集的场景写法见 [08b](./08b-hyperframes-implementation.md)。

> **一句话**：② 策划阶段按第二章的决策表自上而下匹配，第一条命中的规则决定引擎，没有规则命中就用 Remotion；系列首集定下的引擎，系列内不再切换。

## 一、判定时机与输入特征

判定分两步。建集时用当时已知的特征预判一次，决定 [scaffold.py](../scripts/scaffold.py) 带不带 `--engine hyperframes`：F0、F1、F3、F7、F8 通常在接需求时就清楚，其余特征按「否」计。② 策划写 `script/planning.md` 头部声明时用全部特征定案；两次结论不同按第五章改判，这时还没有场景代码，只需换 `video/` 子树。[pipeline.py](../scripts/pipeline.py) `check` 的一致性门保证定案与 `[render] engine` 一致。⑧ 写场景时发现判错，同样按第五章回退，整棵 `video/` 子树换骨架，不在一集里混用两种引擎的场景。

输入特征由 agent 从 owner 指令、信源、策划与系列状态读出，每个特征只取布尔值或枚举值：

| 特征 | 含义 | 取值来源 |
|---|---|---|
| F0 `owner_engine` | owner 显式指定的引擎 | owner 原话；没说就是空 |
| F1 `series_engine` | 同系列已有集的引擎 | series.json 同系列其他集的 `pipeline.toml [render] engine`，缺字段按 remotion |
| F2 `needs_3d_cad` | 要用 Three.js 3D 或 CAD 资产 | 策划的视觉契约与分镜意图 |
| F3 `bilingual` | 要出英文版 | owner 指令或策划声明 |
| F4 `archify_replay` | 要录制或回放 archify 图 | 策划的素材清单 |
| F5 `serif_cjk_hero` | 金句卡或标题依赖宋体衬线等特定中文字形 | 策划的风格档与视觉契约 |
| F6 `host_ffmpeg_full` | 本机有带 psnr、afade、alimiter 滤镜的完整 ffmpeg | `VIBE_VIDEO_FFMPEG` 指向的 ffmpeg，`"$VIBE_VIDEO_FFMPEG" -hide_banner -filters` 可查；HF 集建好后 `pipeline.py doctor` 复查路径与同目录 ffprobe |
| F7 `html_native_source` | 信源本身是网页、HTML/CSS/SVG 原型或站点，成片要复用它的 DOM 与样式 | ① 信源类型 |
| F8 `data_viz_led` | 全集主体是图表竞速、地图流向、计数仪表这类数据动效 | 策划的分镜意图 |
| F9 `long_episode` | `[narration] target_minutes` 上限超过 10 | pipeline.toml |

## 二、决策表

自上而下匹配，第一条命中即停。「谓词」列是可机器求值的形式，「推荐引擎」是命中后的结论。

| 规则 | 谓词 | 推荐引擎 | 回退路径 | 不适用场景 |
|---|---|---|---|---|
| R0 owner 指定 | F0 非空 | F0 | 无 | 指定的引擎与 R1 至 R6 冲突时，先列出冲突项与风险，owner 确认后照办 |
| R1 系列连续 | F1 非空 | F1 | 无；要换引擎须新开系列 | 系列首集 |
| R2 3D 与 CAD | F2 | remotion | 无 | 无 |
| R3 双语 | F3 | remotion | 无（HF 双语没测） | 无 |
| R4 archify 回放 | F4 | remotion | 无 | 无 |
| R5 衬线字形 | F5 | remotion | hyperframes，前提是骨架自声明 `local()` 字体且 owner 看帧确认字重 | 无 |
| R6 HF 前置不满足 | ¬F6 ∨ F9 | remotion | 装完整 ffmpeg 或把集拆短后重判 | 无 |
| R7 HTML 原生信源 | F7 | hyperframes | remotion（DOM 改写成 TSX 场景） | 只借了信源截图、不复用 DOM 的集 |
| R8 数据动效主导 | F8 | hyperframes | remotion（motion 层原语手写） | 只有一两个图表镜头、其余是叙事卡片的集 |
| R9 缺省 | 以上都不命中 | remotion | 无 | 无 |

排序理由：R0 让 owner 的显式意图优先，但不允许静默越过硬约束；R1 放在能力规则前面，是因为同一系列换引擎会让字幕带、进度条与动效层两套实现并存，观众能看出来；R2 到 R6 是 HF 当前做不到或没验证过的能力，全部落 Remotion；R7、R8 是 HF 唯一的入口，把维护面翻倍的代价限制在确有增量的集上。

## 三、判定流程

```mermaid
flowchart TD
  S([② 策划：判渲染引擎]) --> R0{R0 owner 指定?}
  R0 -- 是 --> E0[按指定，冲突项先确认]
  R0 -- 否 --> R1{R1 系列已有集?}
  R1 -- 是 --> E1[沿用系列引擎]
  R1 -- 否 --> R2{R2 3D 或 CAD?}
  R2 -- 是 --> RM[remotion]
  R2 -- 否 --> R3{R3 双语?}
  R3 -- 是 --> RM
  R3 -- 否 --> R4{R4 archify 回放?}
  R4 -- 是 --> RM
  R4 -- 否 --> R5{R5 衬线字形?}
  R5 -- 是 --> RM
  R5 -- 否 --> R6{R6 无完整 ffmpeg 或长集?}
  R6 -- 是 --> RM
  R6 -- 否 --> R7{R7 HTML 原生信源?}
  R7 -- 是 --> HF[hyperframes]
  R7 -- 否 --> R8{R8 数据动效主导?}
  R8 -- 是 --> HF
  R8 -- 否 --> R9[R9 缺省 remotion]
```

图与表的规则 ID 集合必须一致（R0 至 R9），由 [tests/test_engine_routing.py](../tests/test_engine_routing.py) 连同一致性门的规则 ID 取值域一起钉住，防止改了表忘了图。

## 四、落点：策划声明、pipeline.toml 与 scaffold

1. **planning.md 头部声明**：第一行是 `成本档位: 草集 | 正集 | 大集`（[02 规格](./02-planning.md)），第二行是 `渲染引擎: <remotion|hyperframes>（<规则 ID>；回退 <remotion|hyperframes|无>）`，例如 `渲染引擎: hyperframes（R8；回退 remotion）`。格式固定，`pipeline.py check` 在头部找这一行并按它解析：头部指首个 `##` 节标题或表格行之前，H1 标题与引用块可以写在上面，引用块里的同格式行也认，写进正文节就不算声明；括号与分号全角半角都认；右括号之后只解析第五章的「回退自 <原引擎>，原因：…」说明，其余文字不解析；两个头部声明相互正交，成本档位不因引擎变化。
2. **pipeline.toml 字段**：`[render] engine = "remotion" | "hyperframes"`，缺字段等同 remotion，存量集零改动。不用裸 `engine`：`[tts] engine` 已经是配音引擎（edge 或 indextts），`[render]` 表本来就放 `draft_scale` 与 `draft_jpeg_quality`，渲染引擎归这里语义最贴。
3. **scaffold 参数**：`scaffold.py <slug> --title … --engine hyperframes`。缺省 remotion，产物与现在逐字节相同；`--engine hyperframes` 复制 `assets/hyperframes-skeleton/`，并在 pipeline.toml 写入 `[render] engine = "hyperframes"`。
4. **下游消费**：`pipeline.py render`、`qa` 与 `check` 按字段分派，各引擎的模板、场景目录、字幕组件、ffmpeg 来源与能力集中登记在 [engines.py](../scripts/engines.py) 的 `ENGINES` 事实表，调用点不再写引擎名分支（[tests/test_engine_dispatch.py](../tests/test_engine_dispatch.py) 的 AST 守卫钉住）；`pipeline.py` 读配置时对 hyperframes 集再查两条前提：`narration.langs` 只能是 zh（R3，越界即退出），`target_minutes` 上限超过 10 分钟告警（R6）；[verify_skeleton.py](../scripts/verify_skeleton.py) 按字段选模板，系列内一致性按（系列, 引擎）分组；`pipeline.py doctor` 对 hyperframes 集检查完整 ffmpeg。
5. **一致性门**：`pipeline.py check` 在内容门之前先过这一道，实现是 [engines.py](../scripts/engines.py) 的 `check_declaration`。声明的引擎与 `[render] engine` 生效值不一致时报 FAIL 并点名两处取值；声明格式不对、引擎名或规则 ID 不在取值域内，同样 FAIL；规则与引擎的组合也查，每条规则只能配第二章里它的推荐引擎或回退引擎（R0、R1 两者都可；R5 可配 hyperframes；R7、R8 可配 remotion，即回退后的声明；R2、R3、R4、R6、R9 只能配 remotion），越界 FAIL，owner 要越过决策表就走 R0；回退槽同样对表，不能写声明的引擎本身，配推荐引擎时只能写该规则的回退引擎或「无」；配回退引擎（R5 配 hyperframes，R7、R8 配 remotion）就是回退后的声明，右括号后须写「回退自 <推荐引擎>，原因：…」且回退槽写「无」，缺一样都 FAIL；hyperframes 集的 planning.md 缺声明也 FAIL，因为 HF 是 opt-in，须写明命中的规则。Remotion 集缺声明不报（存量集与缺省路径），还没有 planning.md 的集跳过。

## 五、回退与改判

回退只在建集前或 ⑧ 早期发生。HF 集回退到 Remotion 的步骤：改 planning.md 的引擎声明与 `[render] engine`；重建 `video/` 子树为 Remotion 骨架（逐字稿、manifest、mp3 与 timing.json 都与引擎无关，原样复用）；重写场景；照常走 ⑨ 抽帧 QA。反方向同理。回退后规则 ID 不变（按第三章重判仍命中原规则），引擎换成回退路径里的引擎，回退槽写「无」（回退路径已经用掉），右括号后写「回退自 <原引擎>，原因：…」，例如 `渲染引擎: remotion（R8；回退 无）回退自 hyperframes，原因：数据镜头渲染超时`；反方向的 R5 写成 `渲染引擎: hyperframes（R5；回退 无）回退自 remotion，原因：owner 看帧确认字重`。`pipeline.py check` 按第四章第 5 条核对这一行。回退原因计入撤销条件的统计（[审计报告第六章](../docs/research/video-engine-dual-audit.md)），统计按声明里的原规则 ID 归集，保留来源规则，分得出回退来自 R5、R7 还是 R8；所以回退时不改写规则 ID，也不改走 R0。

改判规则（增删 R 行、调整顺序或谓词）走 RSI，同一个 PR 同步改表格、流程图与测试。新增 HF 入口规则时，须附至少一集的实投证据，不能只凭上游文档。
