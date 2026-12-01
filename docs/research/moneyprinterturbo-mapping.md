# MoneyPrinterTurbo ↔ vibe-video 机制映射报告

> 声明：只评估不改规格；锚点均经实际代码核验（`grep -n` 实测，本仓取文基线 origin/main `e81e7a5`）。评估协议循 [I-068 先例](./opus5-video-techniques.md)四步：钉版取证（harry0703/MoneyPrinterTurbo `86f89116f`，2026-11-28）→ 许可核实（MIT）→ 净增量判定 → 引入形态比选。材料侧论断以钉版仓库源码为准，出处记 `文件:行号`（路径相对该仓根）；[精读 257](https://github.com/ThreeFish-AI/negentropy/pull/1253) 里原型的实跑数字一律不取用。

## 结论先行

**13 个机制点中 7 条已对齐（形态可以不同）、3 条架构前提不同不可迁移、3 条部分对齐**。净增量只有两类：**一处事实订正已落**（[opus5 §五](./opus5-video-techniques.md) 的 cue 路线输入写明词级时间戳须先落地、TTS manifest 现只有句级时长，回归锚钉在 `tests/test_skill_spec.py`）；**四处路线输入进台账既有条目**（[I-054](../.agents/issue.md#I-054)、[I-061](../.agents/issue.md#I-061) 与 [I-071](../.agents/issue.md#I-071) 暂缓跟踪表的 W6、W9），不新开编号，不进 Skill 工程文件。三条不可迁移的（排序压重复、适配画布、素材站条款）卡在同一处前提：MoneyPrinterTurbo 拼的是与内容无关、来源异构的库存素材池，本仓画面全部由逐字稿句 id 驱动的代码动画与逐章录制的 archify 图件生成，没有可互换的素材，也没有装配期的裁剪与留边决策。

## 映射总表

| # | 材料机制（出处） | 本仓对应 | 锚点 | 判定 |
| :--- | :--- | :--- | :--- | :--- |
| 5-1 | 切片读长 = 单片最长时长 × 播放速度，不按速度反推则慢放跳画面、快放变碎（`app/services/video.py:1017-1022`，每片自上一片读长处续读 `1062-1063`） | 不切片：archify cue 一章锚一句，每章从录制期实测的 lead 起读，不存在片间偏移链；读长与窗长的关系由 rate 预演（rate = 章时长 ÷ 锚句时长，越界自动降 `hold`/`trim`）与 `fit` 三档承载 | [06-storyboard.md:44-47](../../references/06-storyboard.md)；[record_archify.py:15-19](../../scripts/record_archify.py)；[check_archify.py:184-208](../../scripts/check_archify.py)；[config.py:218-224](../../scripts/config.py) | ✅ 已对齐 |
| 5-2 | 排序压重复：随机模式每个源素材只把最长的一片放前排并打乱，余片留作后备；顺序模式按关键词轮次排、轮内按已用次数轮转（`app/services/video.py:231-296`） | 无库存素材池：镜是 narration.md 连续句 id 区间共享同一主画面，archify cue 一句一图、同锚句双 cue 直接 FAIL，顺序由逐字稿 SSOT 决定；渲染帧驱动、禁随机数；补位走 `fit` 三态与空窗扩窗，不取同源余片；画面多样性由 archify 丰富度门承载 | [06-storyboard.md:47,70](../../references/06-storyboard.md)；[08-remotion-implementation.md:224](../../references/08-remotion-implementation.md)；[DIRECTING-CRAFT.md:139](../../references/DIRECTING-CRAFT.md)；[check_archify_coverage.py:10](../../scripts/check_archify_coverage.py)；[I-023](../.agents/issue.md#I-023) | ⛔ 不可迁移（架构前提不同） |
| 5-3 | 目标长度 = 配音长度 + 0.1 秒余量（按帧拼接后总长可能短几十毫秒，`app/services/video.py:80-83`、`209-217`）；候选用完不够就把处理好的片段从头循环（`1271-1282`） | 帧栅格时间轴 SSOT：音频与场景 Sequence 从同一游标取 from / durationInFrames，句窗 = round((durationSec + gap) × fps)，总长含片尾余量，不存在片段求和短亏；素材短于句窗走 `hold` 原速播完冻结末帧补足；archify 图每句独占，没有候选池，也没有循环复用的对应物 | [timing.ts:24-45](../../assets/video-skeleton/video/src/timing.ts)；[timeline.py:8-12,84](../../scripts/timeline.py)；[check_archify.py:197-202](../../scripts/check_archify.py)；[config.py:215](../../scripts/config.py) | ✅ 已对齐 |
| 5-4 | 全部片段用 FFmpeg 一次性串联，`-t` 钉在配音时长处截断，只串联与编码一次（`app/services/video.py:674-683`、`1300-1306`） | Remotion 对整条 Composition 做一次 render（渲帧→编码一段完成），Composition 时长由音频 manifest 现算的 totalDurationInFrames 钉死，没有中间拼接件；archify `trim` 是父级 Sequence 裁切，不重编码素材；deliver 是字节复制 | [pipeline.py:872-873](../../scripts/pipeline.py)；[Root.tsx:31-33](../../assets/video-skeleton/video/src/Root.tsx)；[10-final-render.md:22-25](../../references/10-final-render.md)；[deliver.py:29-34](../../scripts/deliver.py) | ✅ 已对齐 |
| 5-5 | 裁剪填满取较大缩放比再居中裁掉多余部分；留边适配取较小缩放比居中放黑底（`app/services/video.py:920-966`） | 严禁下载或嵌入站点图片素材，画布恒 1920×1080；archify 录制在源头钉 16:9 整视口，录制期断言末帧 PNG 与视频同宽高；hold 接缝走「同构同框」，不做 cover / contain 二选一 | [01-source-extraction.md:66,138](../../references/01-source-extraction.md)；[Root.tsx:43-44](../../assets/video-skeleton/video/src/Root.tsx)；[record_archify.py:12,877-881](../../scripts/record_archify.py)；[08-remotion-implementation.md:294-297](../../references/08-remotion-implementation.md) | ⛔ 不可迁移（架构前提不同） |
| 5-6 | 打不开的素材记一行 warning 后跳过，不中断流水线（`app/services/video.py:1051-1055`）；下载失败的候选由后续候选补足（`app/services/material.py:2807-2809`） | 录制器单图失败即隔离重启 browser 继续下一图，批次末尾 failed 非空即非零退出并逐图点名，失败图的产物 mtime 被污染以防下次被当作已齐跳过；缺素材由 check_archify ③ 判 FAIL；门脚本对损坏 sidecar 裸 `json.loads` 是已登记残差 [I-061](../.agents/issue.md#I-061)，路线输入见该条 | [record_archify_all.py:58-72,133-141,456-467,497-498](../../scripts/record_archify_all.py)；[check_archify.py:118-131](../../scripts/check_archify.py)；[check_archify_coverage.py:31-38](../../scripts/check_archify_coverage.py) | ◐ 部分对齐 |
| R1 | 先定基准再取材料：目标时长取配音落盘文件的真实长度（`app/services/task.py:640-642` → `video.py:209-217`），不取最后一个词的结束时刻 | manifest 每句 `durationSec` 是 mp3 实测时长，全片时间轴、beat 窗、烧录字幕、外挂字幕都由它派生；写稿期的估计口径只作规划门，TTS 后由实测口径执法 | [PIPELINE.md:223](../../references/PIPELINE.md)；[tts.py:402-403](../../scripts/tts.py)；[timeline.py:84](../../scripts/timeline.py)；[captions.py:53](../../scripts/captions.py)；[02-planning.md:53](../../references/02-planning.md)；[check_script.py:263-264](../../scripts/check_script.py)；[stages.toml:119](../../references/stages.toml) | ✅ 已对齐 |
| R2 | 不可控的环节只留少数几步：模型只写文案与搜索词，两步都带失败判定；配音、字幕、取画面、FFmpeg 全是确定性代码（`app/services/task.py:1786-1823`、`1846-1953`） | 不可控环节由 stages.toml 的 `kind`（authored / tooled）机器可读声明，pipeline.py 只跑工具与质量门；每个 authored→tooled 边界都有格式契约加确定性硬失败（台本三表白名单、核查表四级判定、评审行三段式格式） | [stages.toml:16-18](../../references/stages.toml)；[pipeline.py:12](../../scripts/pipeline.py)；[build_narration.py:177-180,499-526](../../scripts/build_narration.py)；[03-narration.md:111-112](../../references/03-narration.md)；[04-verification.md:9-14](../../references/04-verification.md)；[05-prose-refinement.md:147](../../references/05-prose-refinement.md) | ✅ 已对齐 |
| R3 | 够用即停并记住查过的：候选按顺序累加、首次超过配音时长即停（`app/services/material.py:2807-2810`、`2851-2857`）；搜索结果 24 小时缓存，返回空列表不写缓存（`2156-2169`、`2235-2240`） | 缓存：逐句 `.sha` 摘要 sidecar，mp3 非零校验后才写，命中即跳过；indextts 走内容寻址库；信源台账按 URL 幂等跳过；不做阶段状态文件。早停：需求是闭集（句清单），只合成待合成块，没有「取到够为止」的开放式取材环 | [tts.py:375-394,406-420](../../scripts/tts.py)；[pipeline.py:9-11](../../scripts/pipeline.py)；[source_ledger.py:286,295-297](../../scripts/source_ledger.py)；[07-tts-voice.md:26,52](../../references/07-tts-voice.md) | ✅ 已对齐 |
| R4 | 先写临时文件，验过再发布：成片写同目录临时文件、编码成功后 `os.replace`（`app/services/video.py:444-460`）；拼接结果写 staged 文件、非空校验后才发布（`689-712`）；字幕先写 staged 文件再 `os.replace`（`task.py:694`、`731`） | 已同形四处：deliver 归档副本 `.part` 后 `os.replace`；逐句 mp3 以 `.sha` 为提交标记；末帧 PNG 先写 `.tmp.png`、ffmpeg 成功才替换；archify 录制 sidecar 最后写、失败时污染产物 mtime。残差：`out/final.mp4` 是直写终名的渲槽位，deliver 与 status ⑩ 行两个直接消费者只查存在与时间戳，已登记 [I-054](../.agents/issue.md#I-054)，路线输入见该条 | [deliver.py:246,300-312](../../scripts/deliver.py)；[tts.py:375-394](../../scripts/tts.py)；[record_archify.py:341,628](../../scripts/record_archify.py)；[record_archify_all.py:58-72](../../scripts/record_archify_all.py)；[pipeline.py:281-286,306](../../scripts/pipeline.py)；[10-final-render.md:24,62](../../references/10-final-render.md) | ◐ 部分对齐 |
| R5 | 失败要早、要具体、要留得住：开工前预检在进度 5% 处拦完（`app/services/task.py:1590-1602`），失败把阶段名与错误原文写进任务记录并停在最后到达的进度（`294-303`）；批量清单在首个任务启动前完成预检（`README.md:558-560`） | 没有全局开工点，每个昂贵子命令各自预检（`tts` 前置门、`--final-voice` 主闸先于工程文件读取、录制前预检全部先验完再开录、非主语言骨架预检）；失败点名语言、耗时、退出码；已完成部分靠 sidecar 续跑；预检有 CLI 级测试钉住。任务记录形态本仓刻意不采用 | [pipeline.py:186,674-691,796-852](../../scripts/pipeline.py)；[tts.py:337,1286,1375](../../scripts/tts.py)；[record_archify_all.py:295-322](../../scripts/record_archify_all.py)；[test_tts_resume.py:560-567](../../tests/test_tts_resume.py)；[test_record_archify_all.py:205](../../tests/test_record_archify_all.py)；[PIPELINE.md:120](../../references/PIPELINE.md) | ✅ 已对齐 |
| C1 | 字幕的时间从哪来：配音服务的词时间按标点切行拼回文案，条数与行数对不上就一条不写（`app/services/voice.py:3879-3901`）；本地 Whisper 是配置显式选用的另一路，不自动回退（`app/services/task.py:674`、`README.md:576-579`） | 逐句合成，字幕时间 = 句起点 + 实测 durationSec，不存在「词拼回行」；词级落点层制片时没有词级时间戳，关键词时刻按句内字数比例估，有静音带实测词窗时以实测为准；WordBoundary 是研究文档点名的待落地项。opus5 §五 的 cue 路线输入写明词级时间戳须先落地并加回归锚；路线输入进 I-071 暂缓跟踪表 W9 | [captions.py:4,6,53](../../scripts/captions.py)；[tts.py:388-391,403](../../scripts/tts.py)；[DIRECTING-CRAFT.md:169,171](../../references/DIRECTING-CRAFT.md)；[directing-craft.md:64](./directing-craft.md)；[MODELING-PLAYBOOK.md:15](../../references/MODELING-PLAYBOOK.md)；[SERIES-INTRO.md:25](../../references/SERIES-INTRO.md)；[opus5-video-techniques.md:94](./opus5-video-techniques.md)；[I-101](../.agents/issue.md#I-101) | ◐ 部分对齐 |
| C2 | 批量取画面与素材站条款：三个库存源每个关键词只搜一页、不翻页（`app/services/material.py:432`、`545`、`706`），候选逐轮预选、取够即停 | 无库存素材链路：不使用任何未经授权的第三方图片/音频素材，严禁下载或嵌入站点图片素材；外部免费服务的调用礼仪已有同形态（edge-tts 有界并发与逐句缓存并带条款注记、信源取源钉不可变引用）；cue 系统路线钉 CC0 音源 | [PIPELINE.md:274](../../references/PIPELINE.md)；[01-source-extraction.md:66,138](../../references/01-source-extraction.md)；[tts.py:126,375-394](../../scripts/tts.py)；[VOICE-CLONING.md:528](../../references/VOICE-CLONING.md)；[source_ledger.py:136,295-297](../../scripts/source_ledger.py)；[opus5-video-techniques.md:92](./opus5-video-techniques.md) | ⛔ 不可迁移（架构前提不同） |

## 逐条说明（差异与建议，仅展开有实质差异者）

### 5-4 一次串联只转码一次（已对齐，路线输入进 W6）

**材料怎么做**：处理好的片段全部写进 concat 列表，一条 FFmpeg 命令串联并以 `-t` 钉在配音时长处截断，源码注释写明只做一次串联与编码、避免逐段合并时反复重编码（`app/services/video.py:626-715`、`1300-1306`）。

**本仓现状**：Remotion 对整条 Composition 做一次 render，渲帧与编码是同一条命令的两段，判完成以编排层的完成标记为准（[10-final-render.md:22-25](../../references/10-final-render.md)、[pipeline.py:872-873](../../scripts/pipeline.py)）；Composition 时长由 `calculateMetadata` 从音频 manifest 现算（[Root.tsx:31-33](../../assets/video-skeleton/video/src/Root.tsx)），没有中间拼接件；archify `trim` 是父级 Sequence 裁切，素材文件不重编码（[check_archify.py:203-208](../../scripts/check_archify.py)）；deliver 是字节复制（[deliver.py:29-34](../../scripts/deliver.py)）。

**差异本质**：两边都是「终编码只做一次」，本仓还少一道拼接。可借鉴的只剩一条实施约束：本仓的渲染断点续跑尚在暂缓（[I-071](../.agents/issue.md#I-071) 暂缓跟踪表 W6），将来分块时仍须保住这条约束。

**本次落地**：路线输入进 W6：分块须断在帧采集层或区间渲帧层，终编码只做一次，不分段各出 mp4 再拼接转码；完成行信号契约不变。触发条件与预期落位沿用 W6 原文，不实施。

### 5-6 坏素材跳过（部分对齐，路线输入进 I-061）

**材料怎么做**：逐段素材打开失败时记一行 warning 后 `continue`（`app/services/video.py:1051-1055`）；下载阶段按轮预选候选，下载失败的候选由后续候选补足（`app/services/material.py:2807-2809`）。坏素材靠候选池冗余吸收，流水线不中断。

**本仓现状**：archify 图是每句独占的无冗余资产（[config.py:215](../../scripts/config.py)），静默跳过等于让该句无图，所以录制器的做法是隔离继续加大声收尾：单图失败即隔离重启 browser 继续下一图（[record_archify_all.py:133-141](../../scripts/record_archify_all.py)），批次末尾 failed 非空即非零退出并逐图点名（同文件 456-467、497-498 行），失败图的产物 mtime 被污染以防下次被当作已齐跳过（同文件 58-72 行）；缺素材由 check_archify ③ 判 FAIL（[check_archify.py:118-126](../../scripts/check_archify.py)）。残差在门脚本层：check_archify ③ 对损坏 sidecar 裸 `json.loads`（同文件 131 行），一张图坏即整门 traceback 退出，已登记 [I-061](../.agents/issue.md#I-061)。

**差异本质**：目的相同（单个坏素材不该中断整批），立场相反。MoneyPrinterTurbo 靠冗余兜底所以可以不声张；本仓资产无冗余，跳过必须点名，否则该句无图而门面全绿。

**本次落地**：路线输入进 I-061：修复方向仍是该条既有的「点名 WARN 并跳过该图」，外部先例支持「不中断」，限定是「点名，绝不静默」（覆盖门文件头的 skip 语义，[check_archify_coverage.py:31-38](../../scripts/check_archify_coverage.py)），退出码语义不变。不新开编号，不实施。

### R4 先写临时文件，验过再发布（部分对齐，路线输入进 I-054）

**材料怎么做**：成片先写同目录的临时文件，编码成功后 `os.replace`（`app/services/video.py:444-460`）；拼接结果写 staged 文件，FFmpeg 退出且文件非空才发布（`689-712`）；字幕先写 staged 文件，校验通过再 `os.replace`（`app/services/task.py:694`、`731`）。中断留下的半个文件不会出现在正式路径上。

**本仓现状**：四个产物已同形：deliver 归档副本先写 `.part` 再 `os.replace`，异常清理 `.part`（[deliver.py:29-34](../../scripts/deliver.py)、[300-312](../../scripts/deliver.py)）；逐句 mp3 直写终名，但 `.sha` 提交标记在非空校验后才写，缓存命中条件含 `.sha` 匹配，半截 mp3 不会被当成缓存命中（[tts.py:375-394](../../scripts/tts.py)）；末帧 PNG 先写 `.tmp.png`，ffmpeg 返回 0 且文件在才替换（[record_archify.py:341](../../scripts/record_archify.py)）；archify 录制 sidecar 最后写，失败时污染产物 mtime（[record_archify.py:628](../../scripts/record_archify.py)、[record_archify_all.py:58-72](../../scripts/record_archify_all.py)）。TTS 音频版本库的入库写入（`store_deposit`）委托 vibe-tts 仓，本仓 `tts.py` 只调用（[tts.py:528,542](../../scripts/tts.py)）。残差一处：`out/final.mp4` 是直写终名的渲槽位，编码期是不完整产物，判完成靠编排层的完成标记（[10-final-render.md:24,62](../../references/10-final-render.md)）；两个直接消费者不验完整性：deliver 落盘前只 `is_file()`（[deliver.py:246](../../scripts/deliver.py)），status ⑩ 行只比 mtime（[pipeline.py:281-286](../../scripts/pipeline.py)、[306](../../scripts/pipeline.py)）。被杀终渲留下的截断 mp4 会被 deliver 归档成 vN，并因「绝不覆写」永久占号（[deliver.py:31-33](../../scripts/deliver.py)）。

**差异本质**：MoneyPrinterTurbo 是单进程任务，发布点只有一处；本仓是幂等子命令加内容寻址缓存，「验过再发布」分散在每个产物的提交标记上，终渲产物是唯一没有提交标记的槽位。

**本次落地**：路线输入进 I-054（残差锚点与两个候选方向：`deliver` 落盘前按 `total_duration_in_frames` 复算实测时长、偏差超一帧即拒；`render` 改写临时槽位、进程成功退出后再改名）。触发条件沿用 I-054，不新开编号，不实施。

### C1 字幕的时间从哪来（部分对齐，事实订正与路线输入进 W9）

**材料怎么做**：整段文案一次合成配音，字幕必须拿配音服务的词时间拼回文案行：文案按标点切成行，词级条目逐行匹配，起点取该行第一个词的开始时刻、终点取最后一个词的结束时刻，条数与行数对不上就记 warning 并一条不写（`app/services/voice.py:3852-3905`）；本地 Whisper 是配置显式选用的另一路，不自动回退（`app/services/task.py:674`、`README.md:576-579`）。

**本仓现状**：逐句合成，一句一 clip，字幕时间 = 句起点 + 实测 durationSec（[captions.py:4,6,53](../../scripts/captions.py)），时间轴由 timeline 确定性推出（[timeline.py:84](../../scripts/timeline.py)），「词拼回行」这一步结构性不存在，争议在字幕层没有发生面。词级落点（Land on the Word）层：制片时没有词级时间戳（[DIRECTING-CRAFT.md:169](../../references/DIRECTING-CRAFT.md)），关键词时刻按句内字数比例估，有静音带实测词窗时以实测为准（[DIRECTING-CRAFT.md:171](../../references/DIRECTING-CRAFT.md)、[MODELING-PLAYBOOK.md:15](../../references/MODELING-PLAYBOOK.md) M-005、[SERIES-INTRO.md:25](../../references/SERIES-INTRO.md) §二）；字数比例定锚的实测误差（中位 2 帧、P90 9 帧）见[研究文档「落定同步带基线」节](./directing-craft.md)与 [I-101](../.agents/issue.md#I-101)。词级时间戳（WordBoundary）是研究文档点名的待落地项（[directing-craft.md:64](./directing-craft.md) §四 触发条件第 3 条），TTS 层 edge 路径只落音频流、不消费 WordBoundary 事件（[tts.py:388-391](../../scripts/tts.py)），manifest 条目只有 id、scene、text、durationSec（[test_captions.py:60](../../tests/test_captions.py)）。

**差异本质**：架构前提不可直接比。MoneyPrinterTurbo 整段合成所以必须拼回，才有「词时间 vs 本地听写」的二选一与「对不上整条字幕都没有」的风险；本仓逐句合成，字幕层无此争议。可比的是词级落点层：本仓已有它的回退法（按字数比例摊），并多走了实测误差这一步。可锚定的残差只有一处：opus5 §五 的 cue 路线输入把词级时间戳写成 TTS manifest 的既有能力，而 manifest 只有句级时长，该段正是 W9（cue 系统）的路线依据，词级驱动的前置被写成了已存在的能力。

**本次落地**：① 事实订正：[opus5 §五](./opus5-video-techniques.md) 该行写明词级时间戳须先落地（TTS manifest 现只有句级时长），词级路线指向研究文档 §四 触发条件第 3 条或静音带实测词窗，句级时间下的替代估法指向导演手艺 §5.1；回归锚在 `tests/test_skill_spec.py` 的 `test_spec_fact_corrections_stay_corrected`，两头钉住：旧串「可复用 TTS manifest 词级时间戳」不得回退，新表述含「词级时间戳须先落地」。② 路线输入进 W9：词级驱动的前置是词级时间戳；外部先例是 MoneyPrinterTurbo 整段合成后消费配音服务词时间拼字幕，对不上则一条不写，不自动回退本地听写。

### 5-2、5-5、C2 的架构前提（不可迁移，合并说明）

这三条机制的输入都是库存素材：排序（`app/services/video.py:231-296`）与适配画布（`920-966`）处理的是来源异构、切片间可互换的库存视频，素材站条款（`app/services/material.py:432`、`545`、`706`）是批量取库存画面的副产品。本仓没有这条输入链路：画面全部由逐字稿句 id 驱动的代码动画与逐章录制的 archify 图件生成（[06-storyboard.md:70](../../references/06-storyboard.md)、[record_archify.py:17-19](../../scripts/record_archify.py)），顺序由 SSOT 决定、渲染禁随机数（[08-remotion-implementation.md:224](../../references/08-remotion-implementation.md)），严禁下载或嵌入站点图片素材（[01-source-extraction.md:66,138](../../references/01-source-extraction.md)），不使用任何未经授权的第三方素材（[PIPELINE.md:274](../../references/PIPELINE.md)）。所以排序没有可打乱的对象，长宽比在录制源头就被钉成与画布一致、录制期机器门断言（[record_archify.py:877-881](../../scripts/record_archify.py)），素材站条款没有对应面。三条只留判定行存证，不进规格，不进暂缓表。

### 已对齐的七条

5-1、5-3、5-4、R1、R2、R3、R5 的净增量为零，判定与锚点见映射总表，不展开。

## 落地建议汇总

- **做**（已完成的两类）：① 事实订正，opus5 §五 cue 路线输入的词级时间戳表述改为「须先落地」并加回归锚；② 四处路线输入，全部追加在台账既有条目上（I-061、I-054、[I-071](../.agents/issue.md#I-071) 暂缓跟踪表 W6 与 W9），不新开编号，不进 Skill 工程文件。
- **暂缓**（触发条件沿用台账原文，此处只点名）：[I-061](../.agents/issue.md#I-061)（门脚本对损坏 sidecar 点名 WARN 并跳过该图）、[I-054](../.agents/issue.md#I-054)（终渲产物完整性预检）、W6（渲染断点续跑）、W9（cue 系统）。

## 交叉引用

- [MoneyPrinterTurbo 精读与通俗拆解](https://github.com/ThreeFish-AI/negentropy/pull/1253)（精读 257：机制详解与破坏性实验；合并后位于该仓 `docs/research/video-production/257-moneyprinterturbo.md`）
- [anatomy-skill-mapping.md](./anatomy-skill-mapping.md)（[I-071](../.agents/issue.md#I-071) 映射报告先例：已对齐项一行登记、锚点带文件:行号）
- [opus5-video-techniques.md](./opus5-video-techniques.md)（I-068 外部借鉴四步协议先例；§五 cue 系统路线图输入）
- [directing-craft.md](./directing-craft.md)（§四 数据契约 roadmap 的触发条件第 3 条；「落定同步带基线」节的实测误差）
- [RSI.md](../../RSI.md)（评估类条目登记与派发协议；第九节不变量清单）
- [台账](../.agents/issue.md)（I-054、I-061、I-071 暂缓跟踪表 W6 与 W9、I-101）
