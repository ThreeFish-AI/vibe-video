# MoneyPrinterTurbo ↔ vibe-video 机制映射报告

> 声明：只评估、不引入机制，残差的修复另行立项；锚点均经实际代码核验（`grep -n` 实测，本仓取文基线 origin/main `e81e7a5`）。评估协议循 [I-068 先例](./opus5-video-techniques.md)四步：钉版取证（harry0703/MoneyPrinterTurbo `86f89116f`，2026-11-28）→ 许可核实（MIT）→ 净增量判定 → 引入形态比选。材料侧论断以钉版仓库源码为准，出处记 `文件:行号`（路径相对该仓根）；[精读 257](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/research/video-production/257-moneyprinterturbo.md) 里原型的实跑数字一律不取用。每条判定都经过对抗核验：先逐条查锚，再由专人尝试推翻；下文六处仓内残差均已实跑复现，复现步骤登记在对应条目里。

## 结论先行

**13 个机制点：7 条已对齐，3 条只差本仓自身的执法残差，3 条架构前提不同不可迁移；需要从 MoneyPrinterTurbo 引入的机制为零。** 净增量是它的六条规则照出了本仓六处执法残差，均已实跑复现并登记为待修条目，修复各自另派，不在本评估里改脚本：

| 照出残差的规则 | 本仓残差（一句话） | 条目 |
| :--- | :--- | :--- |
| 底层规律 2：规定输出格式并逐项校验 | 逐字稿近失句行被 build 静默丢弃，退出码仍为 0 | [I-118](../.agents/issue.md#I-118) |
| 机制五「切片与速度」：读长按真实窗口反推 | rate 预演对求和扩窗 cue 按首段句窗算倍率 | [I-119](../.agents/issue.md#I-119) |
| 底层规律 3、4：缓存只替真正拿到的结果作保 | edge 配音重写中断后，半截 mp3 被当成缓存命中 | [I-120](../.agents/issue.md#I-120) |
| 底层规律 1：先量真实长度 | 分幕复检排期器读的是收尾才写的 manifest | [I-121](../.agents/issue.md#I-121) |
| 底层规律 5：失败要早、要具体 | 改稿增删一句后，重跑 `tts` 被自己的前置门拦下 | [I-122](../.agents/issue.md#I-122) |
| 底层规律 3：返回空结果不写缓存 | 信源台账把 HTTP 空体照常登记，之后被幂等跳过 | [I-123](../.agents/issue.md#I-123) |

随本评估落地的还有两类。**两处事实订正**，各带回归锚：[opus5 §五](./opus5-video-techniques.md) 的 cue 路线输入把词级时间戳写成既有能力；[10-final-render.md](../../references/10-final-render.md) 对「终渲中断后留下什么」的描述停在旧版渲染器的口径。**两条暂缓项**：[I-071](../.agents/issue.md#I-071) 暂缓跟踪表的 W6 得一条路线指针（渲染断点续跑的分块不得引入二次编码），W13 新增（edge-tts 调用方式的条款判断）。三条不可迁移的（排序压重复、适配画布、素材站条款）卡在同一处前提：MoneyPrinterTurbo 拼的是与内容无关、来源异构的库存素材池，本仓画面全部由逐字稿句 id 驱动的代码动画与逐章录制的 archify 图件生成，没有可互换的素材，也没有装配期的裁剪与留边决策。

## 映射总表

| # | 材料机制（出处） | 本仓对应 | 锚点 | 判定 |
| :--- | :--- | :--- | :--- | :--- |
| 5-1 | 切片读长 = 单片最长时长 × 播放速度，不按速度反推则慢放跳画面、快放变碎（`app/services/video.py:1017-1022`，每片自上一片读长处续读 `1062-1063`） | 现行路径不切片：archify 素材逐章录制，每章从录制期实测的 lead 起读，「整段录完再按时间戳切片」已弃用并写明理由；cue 的 `fit` 三档承载「读长 = 窗长 × 速度」，越界自动降 `hold`/`trim`。本仓对这条规则的执法面是 rate 预演门，它对求和扩窗 cue 按首段句窗算倍率：合法的显式 `stretch` 被误拦，越界的被放到渲染期才抛，自动档的长冻结不进清单，见 [I-119](../.agents/issue.md#I-119) | [record_archify.py:15-22](../../scripts/record_archify.py)；[06-storyboard.md:44-47](../../references/06-storyboard.md)；[check_archify.py:212-245](../../scripts/check_archify.py)；[config.py:218-224](../../scripts/config.py)；[PIPELINE.md:184](../../references/PIPELINE.md) | ◐ 部分对齐（机制无需引入；门脚本残差 I-119） |
| 5-2 | 排序压重复：随机模式每个源素材只把最长的一片放前排并打乱，余片留作后备；顺序模式按关键词轮次排、轮内按已用次数轮转（`app/services/video.py:231-296`） | 无库存素材池：外部图片与素材明文禁入，分镜验收要求画面可代码化；镜是 narration.md 的连续句 id 区间，archify cue 一句一图、同锚句双 cue 直接 FAIL，画面顺序由逐字稿 SSOT 决定，编排层换档也是导演决策；补位走 `fit` 三态与空窗扩窗，不取同源余片。同一张图的不同章按自然顺序连续播放是设计基线（Map-First 回拉、母题同形出场），与「同一切片相邻重现」不是一个层级；「画面别单调」由导演手艺的反单调族、导演级人工目检与冻帧 WARN 承载，archify 丰富度门只是宽松地板 | [01-source-extraction.md:66](../../references/01-source-extraction.md)；[PIPELINE.md:274](../../references/PIPELINE.md)；[06-storyboard.md:47,70,132,134](../../references/06-storyboard.md)；[DIRECTING-CRAFT.md:47,142](../../references/DIRECTING-CRAFT.md)；[check_archify_coverage.py:12-13,598-615](../../scripts/check_archify_coverage.py)；[I-023](../.agents/issue.md#I-023) | ⛔ 不可迁移（架构前提不同） |
| 5-3 | 目标长度 = 配音长度 + 0.1 秒余量（按帧拼接后总长可能短几十毫秒，`app/services/video.py:80-83`、`209-217`）；候选用完不够就把处理好的片段从头循环（`1271-1282`） | 帧栅格时间轴 SSOT：音频与场景 Sequence 从同一游标取 from / durationInFrames，句窗 = round((durationSec + 句间停顿) × fps)，句间停顿折成的帧数远大于取整误差；唯一有限素材 archify 章短于句窗时走 `hold` 原速播完冻结末帧补足；archify 图每句独占，没有候选池，也没有循环复用的对应物 | [timing.ts:24-45](../../assets/video-skeleton/video/src/timing.ts)；[timeline.py:8-12,84](../../scripts/timeline.py)；[check_archify.py:236-240](../../scripts/check_archify.py)；[06-storyboard.md:44-45](../../references/06-storyboard.md)；[tts.py:391](../../scripts/tts.py) | ✅ 已对齐 |
| 5-4 | 全部片段用 FFmpeg 一次性串联，`-t` 钉在配音时长处截断；「只串联与编码一次」只对 concat 子步成立（`app/services/video.py:674-683`，注释在 `681-682`）；端到端另有逐片段预处理与合字幕音轨后的成片写入两道编码（`1181-1191`、`1990-1996`） | Remotion 对整条 Composition 做一次 render（渲帧→编码一段完成），Composition 时长由音频 manifest 现算的 totalDurationInFrames 钉死，没有中间拼接件；archify `trim` 是父级 Sequence 裁切，不重编码素材；deliver 是字节复制。渲染断点续跑仍在暂缓（[I-071](../.agents/issue.md#I-071) 暂缓跟踪表 W6），本次只给一条路线指针 | [pipeline.py:952-953](../../scripts/pipeline.py)；[Root.tsx:31-33](../../assets/video-skeleton/video/src/Root.tsx)；[check_archify.py:241-245](../../scripts/check_archify.py)；[deliver.py:29-34](../../scripts/deliver.py) | ✅ 已对齐（W6 得一条路线指针） |
| 5-5 | 裁剪填满取较大缩放比再居中裁掉多余部分；留边适配取较小缩放比居中放黑底（`app/services/video.py:920-966`） | 严禁下载或嵌入站点图片素材，画布恒 1920×1080；archify 录制在源头钉 16:9 整视口，录制期断言末帧 PNG 与视频同宽高；hold 接缝走「同构同框」，不做 cover / contain 二选一 | [01-source-extraction.md:66,138](../../references/01-source-extraction.md)；[Root.tsx:43-44](../../assets/video-skeleton/video/src/Root.tsx)；[record_archify.py:12,877-881](../../scripts/record_archify.py)；[08-remotion-implementation.md:294-297](../../references/08-remotion-implementation.md) | ⛔ 不可迁移（架构前提不同） |
| 5-6 | 打不开的素材记一行 warning 后跳过，不中断流水线（`app/services/video.py:1051-1055`）；下载失败的候选由后续候选补足（`app/services/material.py:2807-2809`） | 更严：批量录制器单图失败即隔离重启 browser 继续下一图，批次末尾 failed 非空即非零退出并逐图点名，失败图的产物 mtime 被污染以防下次被当作已齐跳过；缺源图在录制前整批 FAIL，缺素材由 check_archify ③ 判 FAIL。MoneyPrinterTurbo 敢静默跳过靠的是候选池冗余，本仓 archify 图每句独占、没有冗余，跳过必须点名。结构门读损坏 sidecar 时裸 `json.loads` 是既有登记 [I-061](../.agents/issue.md#I-061)，修复方向已定，与本次评估无关 | [record_archify_all.py:58-63,133-141,295,456-467,497-498](../../scripts/record_archify_all.py)；[PIPELINE.md:293](../../references/PIPELINE.md)；[check_archify.py:134-147](../../scripts/check_archify.py)；[check_archify_coverage.py:231-235,665-668](../../scripts/check_archify_coverage.py) | ✅ 已对齐（形态更严） |
| R1 | 先定基准再取材料：目标时长取配音落盘文件的真实长度（`app/services/task.py:640-642` → `video.py:209-217`），不取最后一个词的结束时刻 | 时序 SSOT 是 TTS 落盘 mp3 的实测文件全长，edge、克隆逐句、story 块三条合成路径同口径写入 manifest `durationSec`（尾音本就在文件全长之内，句间停顿与片尾是额外的静默，不用来补偿尾音）；全片时间轴、beat 窗、烧录与外挂字幕、archify cue 倍率全部由 manifest 派生，缺 manifest 即拒渲。估计口径在 pre-TTS 即有阻断力，TTS 后与实测口径并用。评估同时照出一处工具取数源残差：克隆长跑中途的分幕复检读陈旧 manifest，见 [I-121](../.agents/issue.md#I-121) | [tts.py:386,391,534,801](../../scripts/tts.py)；[Root.tsx:22-34](../../assets/video-skeleton/video/src/Root.tsx)；[timeline.py:84](../../scripts/timeline.py)；[check_script.py:260,297-306](../../scripts/check_script.py)；[captions.py:51](../../scripts/captions.py)；[PIPELINE.md:223](../../references/PIPELINE.md) | ✅ 已对齐（另有工具残差 I-121） |
| R2 | 不可控的环节只留少数几步：模型只写文案与搜索词，两步都带失败判定；配音、字幕、取画面、FFmpeg 全是确定性代码（`app/services/task.py:1786-1823`、`1846-1953`） | 不可控环节由 stages.toml 的 `kind`（authored / tooled）机器可读声明，pipeline.py 只跑工具与质量门。已有确定性硬失败的边界：台本三表白名单、发音标注、storyboard 对 narration.json 的全句覆盖、archify 标注计数断言、config 未知键、场景代码 tsc；核查表与评审行的格式契约是规格有、机器门无，属记录在案的决策。残差一处：narration.md → narration.json 这条 SSOT 边界对近失句行静默丢弃，见 [I-118](../.agents/issue.md#I-118) | [stages.toml:16-18,52,68,101](../../references/stages.toml)；[pipeline.py:12](../../scripts/pipeline.py)；[build_narration.py:69,124-196,217-220,539-566](../../scripts/build_narration.py)；[03-narration.md:30](../../references/03-narration.md)；[05-prose-refinement.md:91-92](../../references/05-prose-refinement.md)；[check_script.py:306](../../scripts/check_script.py) | ◐ 部分对齐（一处边界残差 I-118） |
| R3 | 够用即停并记住查过的：候选按顺序累加、首次超过配音时长即停（`app/services/material.py:2807-2810`、`2851-2857`）；搜索结果 24 小时缓存，返回空列表不写缓存（`2156-2169`、`2235-2240`） | 早停不适用：需求是闭集（句清单），只合成待合成块，脚本面唯一的开放式查询（`paper_extract.py find --limit`）已取够即停，没有按次计费或配额型外部服务；edge 免费但有上游限流面，由并发上限与有界重试承载。缓存正常路径已对齐：逐句 `.sha` 摘要 sidecar、indextts 机器级内容寻址库、空音频不写 sidecar、archify 重录齐备跳过且失败污染 mtime。失败路径两处残差：edge 重写中断后半截 mp3 被当成缓存命中（[I-120](../.agents/issue.md#I-120)）；信源台账把 HTTP 空体照常登记、之后被幂等跳过（[I-123](../.agents/issue.md#I-123)） | [tts.py:126,373-389,516-522,785-789](../../scripts/tts.py)；[record_archify_all.py:58-63](../../scripts/record_archify_all.py)；[source_ledger.py:329-336,353-375](../../scripts/source_ledger.py)；[paper_extract.py:125-126](../../scripts/paper_extract.py)；[pipeline.py:9-11](../../scripts/pipeline.py) | ◐ 部分对齐（早停不适用；两处失败路径残差 I-120、I-123） |
| R4 | 先写临时文件，验过再发布：成片写同目录临时文件、编码成功后 `os.replace`（`app/services/video.py:444-460`）；拼接结果写 staged 文件、非空校验后才发布（`689-712`）；字幕先写 staged 文件再 `os.replace`（`task.py:694`、`731`） | 自写产物逐点同形：deliver 归档副本 `.part` 后 `os.replace`；末帧 PNG 先写 `.tmp.png`、ffmpeg 成功才替换；archify 录制 sidecar 最后写、失败时污染产物 mtime。委托 Remotion 写的 `out/{draft,final}.mp4` 由骨架钉版的 4.0.529 承接同一机制：首遍编码写进程私有临时件，次遍写同目录候选件，ffmpeg 零退出才改名到终名，终名要么不存在、要么是完整文件。交付前的「验」是交付件清单里的核流摘要与全片抽帧，排在 deliver 之前 | [deliver.py:29-34,300-304](../../scripts/deliver.py)；[record_archify.py:340-343,628](../../scripts/record_archify.py)；[record_archify_all.py:58-63](../../scripts/record_archify_all.py)；[package.json.tmpl:13-19](../../assets/video-skeleton/video/package.json.tmpl)；[remotion.config.ts:4](../../assets/video-skeleton/video/remotion.config.ts)；[10-final-render.md:48-54](../../references/10-final-render.md) | ✅ 已对齐（成片原子性由钉版依赖承接；附带一处规格事实订正） |
| R5 | 失败要早、要具体、要留得住：开工前预检在进度 5% 处拦完（`app/services/task.py:1590-1602`），失败把阶段名与错误原文写进任务记录并停在最后到达的进度（`294-303`）；批量清单在首个任务启动前完成预检（`README.md:558-560`） | 没有全局开工点：`main()` 先硬校验配置，每个昂贵子命令各自预检（`tts` 前置门、`--final-voice` 主闸先于工程文件读取、录制前预检全部先验完再开录、非主语言骨架预检），另有 `doctor` 环境自检；失败点名语言、耗时、退出码；已完成部分靠 sidecar 续跑；预检有 CLI 级测试钉住。任务记录形态本仓刻意不采用（再存阶段状态即第二事实源）。机制族的未闭环项是本仓自登记的 [I-054](../.agents/issue.md#I-054)（并发渲染的入口检测）；评估同时照出一处门禁执法位置残差：改稿增删一句后 `tts` 被自己的前置门拦下，见 [I-122](../.agents/issue.md#I-122) | [pipeline.py:187,514,738-773,938,1036,1388](../../scripts/pipeline.py)；[tts.py:337,1289,1378](../../scripts/tts.py)；[record_archify_all.py:295](../../scripts/record_archify_all.py)；[tts_resume.py:562-566](../../scripts/tts_resume.py)；[test_tts_resume.py:567](../../tests/test_tts_resume.py)；[PIPELINE.md:120](../../references/PIPELINE.md) | ✅ 已对齐（未闭环项 I-054；另有门禁残差 I-122） |
| C1 | 字幕的时间从哪来：配音服务的词时间按标点切行拼回文案，条数与行数对不上就一条不写（`app/services/voice.py:3879-3901`）；本地 Whisper 是配置显式选用的另一路，不自动回退（`app/services/task.py:674`、`README.md:576-579`） | 逐句合成（一句 = 一条字幕 = 一段配音），字幕时间 = 句起点 + 实测 durationSec，「词拼回行」结构性不存在。唯一同形环节（story 块把一块音频切回多句）有对齐门：各句语音占比须落在期望带的 0.5 至 1.8 倍内，不过就退回逐句合成，字幕不丢。「不自动回退、大额开销不在用户不知情时发生」有同构物：IndexTTS 须本人显式点名才启用的主闸。词级落点层：制片时没有词级时间戳，关键词时刻按句内字数比例估，有静音带实测词窗时以实测为准；WordBoundary 是研究文档点名的待落地项。opus5 §五 的 cue 路线输入曾把词级时间戳写成既有能力，本次订正并加回归锚 | [captions.py:51-53](../../scripts/captions.py)；[timeline.py:84](../../scripts/timeline.py)；[03-narration.md:12](../../references/03-narration.md)；[tts.py:337,386,751](../../scripts/tts.py)；[DIRECTING-CRAFT.md:169,171](../../references/DIRECTING-CRAFT.md)；[directing-craft.md:64](./directing-craft.md)；[opus5-video-techniques.md:94](./opus5-video-techniques.md)；[I-101](../.agents/issue.md#I-101) | ✅ 已对齐（附带一处事实订正：opus5 §五） |
| C2 | 批量取画面与素材站条款：三个库存源每个关键词只搜一页、不翻页（`app/services/material.py:432`、`545`、`706`），候选逐轮预选、取够即停 | 不适用：本仓没有库存画面取材链路（评估基线上全仓检索「库存 / 素材站 / 素材池」零命中），未授权第三方素材禁入，「资产可代码复现」是设计前提。脚本面的外联只有信源台账、本地 TTS 健康检查与经 vibe-tts 的 edge-tts；edge-tts 的调用现况是有界并发、逐句缓存与成品标注义务。对「非官方免费端点做批量调用」的条款判断见 [I-071](../.agents/issue.md#I-071) 暂缓跟踪表 W13 | [dependency-policy-and-asset-tools.md:69](./dependency-policy-and-asset-tools.md)；[PIPELINE.md:274](../../references/PIPELINE.md)；[01-source-extraction.md:66,138](../../references/01-source-extraction.md)；[tts.py:126](../../scripts/tts.py)；[VOICE-CLONING.md:528](../../references/VOICE-CLONING.md)；[source_ledger.py:156](../../scripts/source_ledger.py) | ⛔ 不可迁移（架构前提不同） |

## 逐条说明（差异与建议，仅展开有实质差异者）

### 评估暴露的六处仓内残差（只登记，修复另行立项）

六处的形态相同：规则本身本仓早已采纳，缺口都在执法没覆盖到的那条路径上，而且失败是静默的。复现步骤、根因与候选方向住各条目，这里只点名：

- **逐字稿近失句行**（[I-118](../.agents/issue.md#I-118)）：`build` 的解析循环只认幕标题、空行和严格拼写的句行，其余非空行直接落空。`]` 后漏一个空格、星号项目符号或折行续行，整句（或后半句）就消失，退出码仍为 0；下游各门读的都是已被筛过的派生物。
- **rate 预演**（[I-119](../.agents/issue.md#I-119)）：覆盖门认可的求和扩窗 cue（`dur('a') + dur('b')`）在 rate 预演里仍按首段句窗算倍率，合法的显式 `stretch` 被误拦，越界的被放到渲染期才抛，自动档的长冻结不进清单。
- **edge 配音**（[I-120](../.agents/issue.md#I-120)）：流式输出直写终名 mp3，同参数重写中断后留下半截文件而 `.sha` 仍匹配，下一次重跑直接命中缓存。
- **分幕复检**（[I-121](../.agents/issue.md#I-121)）：`qa_frames.py --stills-plan` 的实测口径只读 `manifest.json`，而 `tts.py` 只在整集收尾写它，克隆长跑中途排出的帧号按上一版时长算。
- **`tts` 前置门**（[I-122](../.agents/issue.md#I-122)）：pre-TTS 门集带着「manifest 与 narration.json 句 id 集一致」校验，改稿增删一句后重跑 `tts` 被拦下，而重跑 `tts` 正是让两者重新一致的动作。
- **信源台账**（[I-123](../.agents/issue.md#I-123)）：`sync` 对 HTTP 200 空体照常打 ✅ 登记，之后同 URL 被幂等跳过。

### 5-4 一次串联只转码一次（已对齐，路线指针进 W6）

**材料怎么做**：处理好的片段先各写成一个临时片段（`app/services/video.py:1181-1191`），再写进 concat 列表，一条 FFmpeg 命令串联并以 `-t` 钉在配音时长处截断；源码注释写明这一步只做一次串联与编码，为的是避免逐段合并时反复重编码（`681-683`）。端到端并不止一次编码：逐片段预处理一次，合字幕音轨写最终成片又一次（`1990-1996`），所以「只转码一次」只对 concat 子步成立。

**本仓现状**：Remotion 对整条 Composition 做一次 render，渲帧与编码是同一条命令的两段，判完成以编排层的完成标记为准（[10-final-render.md:22](../../references/10-final-render.md)、[pipeline.py:952-953](../../scripts/pipeline.py)）；Composition 时长由 `calculateMetadata` 从音频 manifest 现算（[Root.tsx:31-33](../../assets/video-skeleton/video/src/Root.tsx)），没有中间拼接件；archify `trim` 是父级 Sequence 裁切，素材文件不重编码（[check_archify.py:241-245](../../scripts/check_archify.py)）；deliver 是字节复制（[deliver.py:29-34](../../scripts/deliver.py)）。

**差异本质**：两边目的相同，成片长度钉在配音、装配层只编码一次；本仓还少一道拼接。MoneyPrinterTurbo 可提供的只有一条实施约束，服务对象是仍在暂缓的渲染断点续跑（[I-071](../.agents/issue.md#I-071) 暂缓跟踪表 W6）。

**本次落地**：W6 行的来源列补一条指针。约束只有一句：将来分块不得引入二次编码。分块断在帧采集层还是区间渲帧层、段界是否落在关键帧，触发时先读 Remotion 的实现再比选；这层接缝风险是依据钉版源码的分析，不是 MoneyPrinterTurbo 的实证。完成行信号契约不变。

### R4 先写临时文件，验过再发布（已对齐，一处规格事实订正）

**材料怎么做**：成片先写同目录的临时文件，编码成功后 `os.replace`（`app/services/video.py:444-460`）；拼接结果写 staged 文件，FFmpeg 退出且文件非空才发布（`689-712`）；字幕先写 staged 文件，校验通过再 `os.replace`（`task.py:694`、`731`）。中断留下的半个文件不会出现在正式路径上。

**本仓现状**：自己写的产物逐点同形：deliver 归档副本先写 `.part` 再 `os.replace`，异常清理 `.part`（[deliver.py:29-34](../../scripts/deliver.py)、[300-304](../../scripts/deliver.py)）；末帧 PNG 先写 `.tmp.png`，ffmpeg 返回 0 且文件在才替换（[record_archify.py:340-343](../../scripts/record_archify.py)）；archify 录制 sidecar 最后写，失败时污染产物 mtime（[record_archify.py:628](../../scripts/record_archify.py)、[record_archify_all.py:58-63](../../scripts/record_archify_all.py)）。委托 Remotion 写的成片由依赖承接同一机制：骨架模板钉版 `@remotion/cli` 4.0.529（[package.json.tmpl:13-19](../../assets/video-skeleton/video/package.json.tmpl)），该版本的拼接器对 mp4 先写进程私有临时件，再写同目录的 `*.remotion-in-progress` 候选件，FFmpeg 零退出才改名到终名（`@remotion/renderer` 的 `stitch-frames-to-video.js` 与 `finalize-fast-start.js`）；骨架配置 `setOverwriteOutput(true)`（[remotion.config.ts:4](../../assets/video-skeleton/video/remotion.config.ts)）让改名分支恒走。所以 `out/{draft,final}.mp4` 这个终名要么不存在、要么是完整文件。交付前的「验」也在规格里：交付件清单把核流摘要与全片抽帧复检排在 deliver 之前（[10-final-render.md:48-54](../../references/10-final-render.md)）。

**事实订正**：[10-final-render.md](../../references/10-final-render.md) 此前写「编码进行到约 20% 时 `out/*.mp4` 是不完整产物（体积远小于最终值）」，那是旧版渲染器直写终名时的形态（4.0.512 的拼接器把 FFmpeg 输出直接对准终名并原地 faststart）。钉版 4.0.529 之后，编码期间终名不被写入：没有旧成片时终名下没有文件；有旧成片时它是上一版完整成片，本轮编码期间原封不动，误当新片去抽帧同样会得到假结论。被杀的终渲只可能多出 `*.remotion-in-progress` 残片。仍在旧代骨架上的存量集保持旧行为。操作结论不变：判完成一律以 `>> render 完成` 标记（或进程退出）为准。订正句钉在 `tests/test_skill_spec.py` 的 `test_spec_fact_corrections_stay_corrected`。

**被否决的方向**：不给 `deliver` 加成片时长复算，它与 [I-093](../.agents/issue.md#I-093) 的待信号项「deliver 前程序化检查」同槽，基线未出；不让 `render` 改走临时槽位再改名，钉版依赖已经做了同一件事。

### C1 字幕的时间从哪来（已对齐，一处事实订正）

**材料怎么做**：整段文案一次合成配音，字幕必须拿配音服务的词时间拼回文案行：文案按标点切成行，词级条目逐行匹配，起点取该行第一个词的开始时刻、终点取最后一个词的结束时刻，条数与行数对不上就记 warning 并一条不写（`app/services/voice.py:3852-3905`）；本地 Whisper 是配置显式选用的另一路，不自动回退（`app/services/task.py:674`、`README.md:576-579`）。

**本仓现状**：逐句合成，一句 = 一条字幕 = 一段配音（[03-narration.md:12](../../references/03-narration.md)），字幕时间 = 句起点 + 实测 durationSec（[captions.py:51-53](../../scripts/captions.py)），时间轴由 timeline 确定性推出（[timeline.py:84](../../scripts/timeline.py)），「词拼回行」这一步结构性不存在，争议在字幕层没有发生面。唯一同形的环节是 story 块模式把一块音频切回多句，本仓在切分处设了对齐门：各句语音占比须落在期望带的 0.5 至 1.8 倍内，不过就退回逐句合成，字幕不丢（vibe-tts 仓 `scripts/vibe_tts_blocks.py` 的语音占比门、[tts.py:751](../../scripts/tts.py)）。「不自动回退、大额开销不在用户不知情时发生」有同构物：IndexTTS 须本人显式点名才启用的主闸（[tts.py:337](../../scripts/tts.py)）。词级落点层：制片时没有词级时间戳（[DIRECTING-CRAFT.md:169](../../references/DIRECTING-CRAFT.md)），关键词时刻按句内字数比例估，有静音带实测词窗时以实测为准（[DIRECTING-CRAFT.md:171](../../references/DIRECTING-CRAFT.md)、[MODELING-PLAYBOOK.md:15](../../references/MODELING-PLAYBOOK.md) M-005、[SERIES-INTRO.md:25](../../references/SERIES-INTRO.md) §二）；字数比例定锚的实测误差（中位 2 帧、P90 9 帧）见[研究文档「落定同步带基线」节](./directing-craft.md)与 [I-101](../.agents/issue.md#I-101)。词级时间戳（WordBoundary）是研究文档点名的待落地项（[directing-craft.md:64](./directing-craft.md) §四 触发条件第 3 条），TTS 层 edge 路径只落音频流、不消费 WordBoundary 事件（[tts.py:386](../../scripts/tts.py)），manifest 条目只有 id、scene、text、durationSec（[test_captions.py:60](../../tests/test_captions.py)）。

**差异本质**：架构前提不可直接比。MoneyPrinterTurbo 整段合成所以必须拼回，才有「词时间 vs 本地听写」的二选一与「对不上整条字幕都没有」的风险；本仓逐句合成，字幕层无此争议。可比的是词级落点层：本仓已有它的回退法（按字数比例摊），并多走了实测误差这一步。MoneyPrinterTurbo 在这里只是外部先例：本仓研究文档点名的 WordBoundary 路线，有人在生产里消费，失败形态是对不上，缓解是不自动回退加字数比例。

**本次落地**：事实订正一处。opus5 §五 的 cue 路线输入曾把词级时间戳写成 TTS manifest 的既有能力，而 manifest 只有句级时长，该段正是 W9（cue 系统）的路线依据。现改为写明词级时间戳须先落地，并指向词级路线与句级时间下的替代估法；回归锚钉在 `tests/test_skill_spec.py`。前置条件只住这一处：W9 行的来源列本就指向 opus5 §五，不另复述。

### 5-2、5-5、C2 的架构前提（不可迁移，合并说明）

这三条机制的输入都是库存素材：排序（`app/services/video.py:231-296`）与适配画布（`920-966`）处理的是来源异构、切片间可互换的库存视频，素材站条款（`app/services/material.py:432`、`545`、`706`）是批量取库存画面的副产品。本仓没有这条输入链路：画面全部由逐字稿句 id 驱动的代码动画与逐章录制的 archify 图件生成（[06-storyboard.md:70](../../references/06-storyboard.md)、[record_archify.py:17-19](../../scripts/record_archify.py)），顺序由 SSOT 决定，严禁下载或嵌入站点图片素材（[01-source-extraction.md:66,138](../../references/01-source-extraction.md)），不使用任何未经授权的第三方素材（[PIPELINE.md:274](../../references/PIPELINE.md)），「资产可代码复现」是设计前提（[dependency-policy-and-asset-tools.md:69](./dependency-policy-and-asset-tools.md)）。所以排序没有可打乱的对象，长宽比在录制源头就被钉成与画布一致、录制期机器门断言（[record_archify.py:877-881](../../scripts/record_archify.py)），素材站条款没有对应面。三条只留判定行存证，不进规格，不进脚本；C2 另留一行暂缓项 W13，承接它在本仓唯一同形的那一面。

### 已对齐的其余三条（5-3、5-6、R5）

5-3、5-6、R5 的净增量为零，判定与锚点见映射总表。R5 另有两处只点名、不展开：机制族的未闭环项 [I-054](../.agents/issue.md#I-054) 是本仓自登记的排队条目；本次评估照出的 pre-TTS 前置门自锁另立 [I-122](../.agents/issue.md#I-122)。

## 落地建议汇总

- **做**（随本评估落地）：① 事实订正两处，均钉回归锚：opus5 §五 cue 路线输入的词级时间戳表述改为「须先落地」；10-final-render.md 的终渲中断残留描述改为钉版渲染器的现行行为，旧代骨架的存量集保持旧口径。② 六处仓内残差登记为待修条目 [I-118](../.agents/issue.md#I-118) 至 [I-123](../.agents/issue.md#I-123)，只登记、不改脚本。③ 暂缓项两条：[I-071](../.agents/issue.md#I-071) 暂缓跟踪表 W6 补一条路线指针，W13 新增。
- **不做**：不往 [I-061](../.agents/issue.md#I-061) 追加路线输入（MoneyPrinterTurbo 对它的修复方向零新增）；不给 [I-054](../.agents/issue.md#I-054) 追加候选（成片原子性已由钉版依赖承接，`deliver` 前检查另有 [I-093](../.agents/issue.md#I-093) 的待信号项）；MoneyPrinterTurbo 的任务记录、余片循环、排序与 cover / contain 均不引入本仓。
- **暂缓**（触发条件与候选方向住各条目，此处只点名）：[I-118](../.agents/issue.md#I-118) 逐字稿近失句行、[I-119](../.agents/issue.md#I-119) rate 预演窗长、[I-120](../.agents/issue.md#I-120) edge 半截 mp3、[I-121](../.agents/issue.md#I-121) 分幕复检取数源、[I-122](../.agents/issue.md#I-122) pre-TTS 前置门自锁、[I-123](../.agents/issue.md#I-123) 信源台账空体登记；W6 渲染断点续跑、W9 cue 系统、W13 edge-tts 条款判断。

## 交叉引用

- [MoneyPrinterTurbo 精读与通俗拆解](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/research/video-production/257-moneyprinterturbo.md)（精读 257：机制详解与破坏性实验；位于 maxwell 仓 `docs/research/video-production/257-moneyprinterturbo.md`）
- [anatomy-skill-mapping.md](./anatomy-skill-mapping.md)（[I-071](../.agents/issue.md#I-071) 映射报告先例：已对齐项一行登记、锚点带文件:行号）
- [opus5-video-techniques.md](./opus5-video-techniques.md)（I-068 外部借鉴四步协议先例；§五 cue 系统路线图输入）
- [directing-craft.md](./directing-craft.md)（§四 数据契约 roadmap 的触发条件第 3 条；「落定同步带基线」节的实测误差）
- [RSI.md](../../RSI.md)（评估类条目登记与派发协议；第九节不变量清单）
- [台账](../.agents/issue.md)（I-071 暂缓跟踪表 W6、W9、W13；I-118 至 I-123；I-054、I-061、I-093、I-101）
