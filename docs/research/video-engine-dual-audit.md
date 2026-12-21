# 视频引擎双引擎审计：触发器核验、能力矩阵与同样本试跑

> **结论先行**：两条再评估触发器截至 2026-12-20 都没有触发。HyperFrames 仍是 0.10.56，没有 1.0，也没有成文的 API 稳定承诺，近两个 minor 都写明 breaking [1][2][3]；Remotion 停在 4.0.550，5.0 未发布，收紧条款还在一个开了 20 个月的 PR 里 [4][5]。所以这次转向双引擎属于 owner 决策启动，审计要回答的是「怎么做才安全」。我的推荐：**Remotion 保持默认引擎，HyperFrames 作为按系列 opt-in 的第二引擎**，只接 HTML 原生信源、数据图表与地图这类 Remotion 现有资产帮不上忙的任务，系列内引擎固定，集内不混用。同样本试跑（24.7 秒、741 帧、4 句 edge 配音）证明 HyperFrames 能吃下现有 manifest 时间轴：帧数与 [timeline.py](../../scripts/timeline.py) 相等，5 次渲染字节相同，抽帧 QA `FAIL 0 · WARN 0`，热渲 10.4 秒，同机 Remotion 15.8 秒。代价也测到了三处：中文字体被静默换成 Noto Sans SC，Remotion 自带的裁剪版 ffmpeg 跑不动它的音频混流，遥测默认开启。路由规则见 [路由协议](../../references/ENGINE-ROUTING.md)，改动清单与版本建议见 [实施方案](video-engine-dual-implementation-plan.md)，台账 [I-146](../.agents/issue.md)。

## 一、触发器现状核验

触发器的定义在 [dependency-policy-and-asset-tools.md §2.4](dependency-policy-and-asset-tools.md) 与 [PIPELINE.md §七](../../references/PIPELINE.md)，本章只核验现状，数据均为 2026-12-20 实测。

### 1.1 触发器①：HyperFrames 1.0 与 API 稳定承诺（未触发）

| 核验项 | 实测 | 判读 |
|---|---|---|
| 最新版本 | 0.10.56，2026-12-20T06:49:52Z 发布；npm 共 743 个版本、690 个稳定版，没有 1.x [1] | 未到 1.0 |
| minor 节奏 | 0.8.0（08-18）、0.9.0（11-02）、0.10.0（11-30）[1] | 约一个月一个 minor |
| minor 是否 breaking | 0.9.0 发布说明首句 "This is a breaking release" [2]；0.10.0 列出 Breaking Changes（Undici 8、Node ≥ 22.19）[3] | pre-1.0 的 minor 按 major 对待 |
| patch 是否改行为 | v0.10.50 "Two defaults changed"；v0.10.49 起 lint 把高代价循环改报 error [6] | patch 也会改默认值 |
| 发布频率 | 稳定版 10 月 123 个、11 月 111 个、12 月前 20 天 47 个 [1] | 日均 3 到 4 个 |
| 稳定承诺 | README 与 CONTRIBUTING 没有 semver 或稳定性条款，CLI 文档只写自动更新「1.0 前不跨 minor」[7][8] | 无成文承诺 |

热度与定位有变化：GitHub 110,780 stars（09-27 复核时 53.4k）、10,352 forks、290 个 open issue；仓库描述改成 "Open-source AI video editor … By HeyGen"，上层出了按月订阅的 Studio，框架本体仍是 Apache-2.0 [7]。star 翻倍不改变判读，触发器要的是稳定承诺。

### 1.2 触发器②：Remotion 5.0 license 收紧（未触发，方向已写明）

npm 上 `remotion` 最新 4.0.550（2026-12-14），没有任何 5.x，`alpha` 标签还停在 2023 年；本仓模板钉 4.0.529 [4]。现行 LICENSE.md（2026-11-09 最后一次提交）规定个人、≤3 名员工的营利组织、非营利组织与评估用途免费，其余须买 Company License；文件头写着 "In Remotion 5.0, the license will slightly change"，指向 PR #3750 [9]。

PR #3750 于 2024-04-22 创建，2026-11-18 仍有更新，未合并 [5]。diff 里的许可改动有三处：① 团队规模口径从「员工」改成「最多 3 人的组织或团队」，外包与合同工计入；② Company License 绑定新的条款与条件；③ 新增一条不论是否免费都禁止的用途：未经书面许可，不得运营「允许终端用户带入或上传自己 Remotion 代码」的渲染服务。同一 PR 还带着 5.0 的默认值改动（colorSpace 默认 bt709、gl 默认 angle、移除 `getVideoMetadata()`、Node ≥ 22）。

判读：方向是收紧，对用外包的小团队影响最明显，但 5.0 没发布，条款没生效。owner 目前是个人或小团队使用，影响低；第③条与本技能无关，本技能不对外提供渲染服务。5.0 升级按 [PIPELINE.md §九](../../references/PIPELINE.md) 走 RSI，届时复读 LICENSE，并对照 [08 的 5.0 重启触发器](../../references/08-remotion-implementation.md)。

### 1.3 触发器③与本次的启动口径

触发器③要求 B 轨试点用真实内容集实投并过四关，本次只跑了 4 句样本，不算触发。样本覆盖了四关里的三关（中文 TTS 对齐、audio-first 往返、与 Remotion 版同时刻对照帧），字形关没过（见 3.3）。三条都没触发，本次由 owner 决策启动：触发器规定的是「何时必须复审」，不限制 owner 主动复审。09-27 复核否决双引擎的两条论据（双份事实源、负向知识清零）今天仍然成立，第四章逐条给化解办法，化解不了的写进第六章。

## 二、能力矩阵

口径：Remotion 列以本仓现役实现（4.0.529 与 [08 规格](../../references/08-remotion-implementation.md)）为准，HyperFrames 列以 0.10.56 的一手文档与本次试跑为准。格内「实测」指第三章的同样本试跑，「没测」指本轮没有取证。

| 维度 | Remotion（现役） | HyperFrames 0.10.56 | 对路由的含义 |
|---|---|---|---|
| 中文字形与排版 | 实测：系统字体栈 PingFang SC、Songti SC、SF Mono 原样渲染（同时刻对照帧）；fitText 单行字幕与双语 chrome 已有 frozen 实现；只能在 macOS 渲染（08 事实条） | 实测：编译期把 `"PingFang SC"` 与 `"Songti SC"`（宋体衬线也算）静默映射成 Noto Sans SC，`"SF Mono"` 映射成 JetBrains Mono，首次编译从 fonts.gstatic.com 拉子集 [10]；HTML 里自声明 `@font-face { src: local("Songti SC") }` 可绕过，衬线保住了，600 字重没生效 | 宋体金句卡、双语字幕的集用 Remotion；HF 骨架必须自声明字体 |
| 数据与图表动效 | 现役：motion 层 `useCount`、`useDraw` 等原语加手写 SVG，没有现成图表块 | 文档：catalog 有图表、计数与地图块，支持高亮区域、画流向、气泡 [11]；实测：柱子 `scaleY` 与计数补间在 seek 下同步，抽帧时刻计数读 69%，与柱高一致 | 图表竞速、地图流向、计数仪表是 HF 的主场 |
| 3D 与 CAD 资产 | 现役：`@remotion/three`、08 的 3D 三条宪法、CAD 按集 opt-in（GLB 经 GLTFLoader），验收要求同帧 PNG 逐字节相同 | 文档：frame adapter 能 seek Three.js、Lottie、Web Animations [12]；3D 宪法与 CAD 链路在 HF 下没测 | 3D 与 CAD 的集留在 Remotion |
| 代码可复现 | 实测：同机 4 次渲染 MP4 的 md5 全同；帧号纯函数模型，没有需要注册的时间线契约 [13] | 实测：同机 5 次渲染 md5 全同（含 `--workers 1`），framemd5 逐帧 0 差异；文档自认跨机会差一个像素，精确复现要用 Docker [14]；规则没守住会静默渲错 [13] | 同机两边都确定；跨机两边都没测 |
| 渲染性能与缓存 | 实测：默认档（h264 CRF 18，并发 5）热渲 14.4 至 16.1 秒；冷启动 93.1 秒，其中含首渲下载 Chrome Headless Shell 149（93.5 MB）；有 bundle 缓存 | 实测：draft 档 10.4 秒，默认 looks 档（CRF 16）11.5 秒，静帧去重复用 37% 至 41% 的帧；文档给了分段捕获与 `--resume` [15]；官方对比页的 12 分 30 秒对 11 分 50 秒是一次会话的端到端耗时，不是渲染基准 [13] | 短样本 HF 快约三成；10 分钟级长集没测 |
| SSOT 与 manifest 同步 | 现役：`timing.ts` 读 manifest 实测时长，`timeline.py` 逐位镜像，双语共读 timing.json | 文档：HF 自带 Kokoro TTS，没有逐句实测时长清单，音频以带 `data-start` 的 `<audio>` 进时间线 [16]；实测：编译脚本从 manifest 与 timing.json 生成 `data-start`（秒 = 帧 ÷ fps），帧数 741 与 `timeline.py` 相等 | 时间轴 SSOT 不动，HF 只吃编译产物 |
| TypeScript 类型流 | 现役：TSX 场景加 `tsc --noEmit` 门；`beatWindow` 的调用形态同时是 `check_script.py --check-scenes` 分镜互比的解析契约 | 实测：样本是纯 HTML 加 GSAP，没有类型检查环节；`hyperframes lint` 报 0 error、2 warning（时间线过密、建议拆子合成） | HF 集失去类型门，靠 lint 与抽帧补 |
| 社区与许可风险 | 80,479 stars；source-available，超过 3 人的公司须 Company License，5.0 方向收紧 [9][5] | 110,780 stars；Apache-2.0；pre-1.0 高频发布；遥测默认开启，首次运行只提示，第二次起发送 [8]；GSAP 走 Standard "No Charge" 许可，不是 OSI 许可 [17] | HF 许可面更宽、稳定面更差，两边都必须精确钉版 |

## 三、同样本试跑实证

### 3.1 样本与环境

样本是 2 幕 4 句的中文逐字稿，`pipeline.py tts` 走 edge 配音，实测时长 5.472、4.848、5.328、4.296 秒，`timeline.py` 推导总长 741 帧（24.7 秒）。两条路径吃同一份 mp3 与 manifest。Remotion 路径用 [scaffold.py](../../scripts/scaffold.py) 建集，加两个最小场景（标题、双柱、计数）。HyperFrames 路径用一个 145 行的编译脚本，把 manifest、timing.json 与 Subtitle.tsx 的字幕几何（最大宽 1600、字号 44、底板 0.68 透明度）编进 `index.html`，GSAP 3.13.0 放在本地 vendor 目录。环境：Apple M4、24 GB、macOS 27.3、Node 24.22.1、pnpm 11.25.0。试跑工程与日志都在 `.temp/engine-audit/`，不入库。

### 3.2 结果

| 项 | Remotion 4.0.529 | HyperFrames 0.10.56 |
|---|---|---|
| 帧数（ffprobe 计数） | 741 | 741 |
| 视频规格 | h264 1920×1080 yuvj420p 30fps，AAC 48 kHz 双声道 | h264 1920×1080 yuv420p 30fps，AAC 48 kHz 双声道 |
| 热渲耗时（两引擎背靠背交替各 2 次） | 16.06、15.80 秒（另一轮 14.44 秒） | draft 10.47、10.39 秒；looks 11.52 秒 |
| 首次渲染 | 93.08 秒，含下载 Chrome Headless Shell | 用 Remotion 的 ffmpeg 时失败（见 3.3），换完整 ffmpeg 后 16.3 秒 |
| 机器有负载时 | 没测 | 25.3 秒（自动 worker）、22.1 秒（`--workers 1`） |
| 确定性 | 4 次 md5 全同 | draft 5 次 md5 全同 |
| 抽帧 QA | 现役门，本次没重跑 | [qa_frames.py](../../scripts/qa_frames.py) `--last-n 4 --check` 输出 `FAIL 0 · WARN 0`，ffmpeg 由环境变量注入 |
| 文件体积 | 1.13 MB | draft 1.01 MB，looks 0.98 MB |
| 依赖体积 | 分集 node_modules 606 MB | 119 MB，另有用户级缓存 409 MB（Chrome Headless Shell 158 约 402 MB，加字体） |

关键日志原文（节选）：

```text
# HyperFrames，looks 档
961.9 KB · 24.7s video · rendered in 10.0s
drawelement capture · hardware gpu · compile 0.2s · audio 0.8s · setup 1.0s · capture 8.1s · assemble 0.5s
[static-dedup] reused 169/414 frame(s) (41%)
# Remotion，首次渲染
Downloading Chrome Headless Shell https://www.remotion.dev/chrome-headless-shell
Concurrency 5x … Rendered 741/741 … Encoded 741/741
# 确定性（md5）
4dde579cce2f0ada048d5d4ce93e60a3   HyperFrames draft ×5
c9a93bf20204483f4ece28bf3c8783c8   Remotion ×4
# 抽帧 QA（HyperFrames 产物）
自动体检 · FAIL 0 · WARN 0
```

### 3.3 试跑踩到的坑

这六处都是双引擎的真实成本，实施方案逐条有对应改动：

1. **ffmpeg**：HF 要求宿主 ffmpeg 带 psnr、afade、alimiter 等滤镜。Remotion 内置的 n7.1 是裁剪版，只有 49 个滤镜，首渲报 `audio_processing_failed … FFmpeg exited with code 8` 失败，drawElement 自校验也退回截图捕获。换成完整的 ffmpeg 6.0（484 个滤镜），经 `HYPERFRAMES_FFMPEG_PATH` 注入后通过。HF 不信任 node_modules 与项目目录里的 PATH 条目 [18]。结论：双引擎需要一台装了完整 ffmpeg 的机器，这是新增的机器前置依赖。
2. **字体静默替换**：见矩阵第一行。最危险的是宋体衬线被换成黑体且不报错，lint 与抽帧 QA 都抓不到，只有看帧或像素对拍能发现。
3. **遥测与自动更新**：遥测默认开启，采集命令名、渲染性能与环境粗指纹 [8]。本次全程设了 `HYPERFRAMES_NO_TELEMETRY=1`、`HYPERFRAMES_NO_UPDATE_CHECK=1`、`HYPERFRAMES_NO_AUTO_INSTALL=1`、`HYPERFRAMES_SKIP_SKILLS=1`。
4. **pnpm 发布冷却期**：pnpm 11.25 默认带发布冷却期，装当天发布的 0.10.56 时，pnpm 往 pnpm-workspace.yaml 自动写入了 `minimumReleaseAgeExclude: [hyperframes@0.10.56]`（实测）。冷却期的本意是挡住刚发布的版本 [19]；HF 日均 3 到 4 个发布，钉版应选发布满一天的版本，不靠豁免项放行。
5. **流水线隐性耦合**：HF 集缺分集薄包装 `scripts/tts.py` 时 `pipeline.py tts` 退出码 2；series.json 漏 `cardSub` 时 build 报 KeyError。HF 骨架也必须带三份引擎无关的薄包装，series 字段同一套。
6. **frozen chrome 缺位**：对照帧里 Remotion 顶部有章节进度条，HF 样本没有，因为 ChapterProgress 是 Remotion 组件。字幕几何能抄，进度条与动效层要在 HF 骨架里另写一份，两份视觉一致只能靠对拍。

## 四、双引擎的代价与化解

09-27 否决双引擎的两条论据，放到本方案下的处理：

| 原论据 | 今天的证据 | 化解办法 | 残余风险 |
|---|---|---|---|
| 双份事实源：timing、骨架门、QA 都以唯一引擎为前提 | manifest 与 timing.json 能单向编译成 HF 时间轴，帧数相等 | 时间轴 SSOT 不动，HF 只消费编译产物；[verify_skeleton.py](../../scripts/verify_skeleton.py) 按集声明的引擎各对各的模板 | 字幕带、进度条这类 frozen chrome 各有一份实现，一致性靠对拍，不靠字节门 |
| 负向知识清零 | Remotion 上沉淀的陷阱（Sequence 局部时长、regioned 指纹、七条渲染红线）对 HF 不适用，HF 有自己的静默失败类 | Remotion 保持默认，HF 只接路由命中的集；HF 的负向知识单独落 `08b`，从零积累但范围窄 | HF 首批集返工概率高，前 3 集按试点对待 |

脚本层还盘到 7 处对 Remotion 的硬耦合：`qa_frames.py` 4 处写死 `pnpm exec remotion ffmpeg`，`pipeline.py render` 写死 `remotion render Main`，`--lang en` 预检比的是 Remotion 文件，archify 录制与 [tempo_audio.py](../../scripts/tempo_audio.py) 经 `find_remotion()` 借 ffmpeg，`check_script.py --check-scenes` 只扫 `scenes/*.tsx`，pre-TTS 门读 Subtitle.tsx，`scaffold.py` 打印 remotion 钉版。试跑时把 `qa_frames.py` 的 4 处换成环境变量后，HF 产物直接过了抽帧门，说明一个引擎中立的 ffmpeg 解析器就够，不需要为 HF 另写 QA。改法见实施方案第二章。

## 五、推荐方案与取舍

| 方案 | 判定 | 理由 |
|---|---|---|
| A. 维持 Remotion 单引擎 | 不采纳 | owner 已决策；HF 在 HTML 原生信源和图表块上确有增量，单引擎下这类集只能手写 SVG |
| B. HyperFrames 替代 Remotion | 否决 | pre-1.0 的 minor 都是 breaking；字体静默替换；丢掉类型门、archify 回放、3D 宪法与双语 chrome；全部负向知识清零 |
| **C. 双引擎，Remotion 默认，HF 按系列 opt-in** | **推荐** | 存量与默认路径零变化；HF 只在路由命中时启用，坏了回退 Remotion，最坏情况损失一集的场景代码 |
| D. 双引擎平权，agent 每集自由挑 | 否决 | 系列内视觉与骨架门分组会碎；没有缺省值的路由每集都要重新论证，噪声大 |

C 的代价是维护面翻倍的那一部分：两套骨架、两份 frozen chrome、两条渲染分支。这个代价换来的增量只在路由命中时兑现，所以路由协议把 HF 的入口收得很窄（R7、R8 两条），其余全部落到 Remotion。不做的事：存量集迁移、集内混用两个引擎、HF 双语、HF 的 3D 与 CAD、HF Docker 渲染。

## 六、局限与撤销条件

已知局限：

- 样本只有 24.7 秒、2 幕，没有 3D、双语与 archify 回放。10 分钟级长集的渲染耗时与内存、16 MB 单文件上限 [15] 都没测。
- 单机取证：M4 上背靠背各跑 2 次，有负载时 HF 会慢到 22 到 25 秒，耗时只能当量级参考。跨机复现两边都没测；HF 的 Docker 渲染没测，本机 Docker 没在运行。
- HF 字体只验证了 `local()` 能保住衬线，试跑时字重映射没解决（只有一条不分字重的 `@font-face`，600 没生效）；B 期逐字重声明后已解决，抽帧证据见 [08b 第四章](../../references/08b-hyperframes-implementation.md#四字体与渲染平台)。Noto 方案的视觉差异没有给 owner 看过。
- `hyperframes check`（浏览器内的布局与对比度检查）没跑，本次只跑了 lint、snapshot 与 render。

撤销条件，任一成立就把 HF 降回「不默认提供」，骨架保留不删：① HF 首批 3 集中有 2 集因 HF 特有问题回退到 Remotion；② 钉版窗口内 HF 连续两个 minor 弄坏骨架（编译或渲染失败），维护成本超过收益；③ owner 判定 HF 集字形不可接受，且 `local()` 方案修不好字重。

## 参考文献

[1] HeyGen, "hyperframes," npm registry（`time`、`versions`、`dist-tags`、`license` 字段，实测 2026-12-20：latest = 0.10.56，2026-12-20T06:49:52Z 发布；743 个版本、690 个稳定版、无 1.x；0.8.0、0.9.0、0.10.0 分别发布于 2026-08-18、2026-11-02、2026-11-30；Apache-2.0）. [Online]. Available: <https://www.npmjs.com/package/hyperframes>

[2] HeyGen, "Release v0.9.0," HyperFrames GitHub Releases（首句 "This is a breaking release"：移除 Plan v1 分布式传输与 producer 导出）. [Online]. Available: <https://github.com/heygen-com/hyperframes/releases/tag/v0.9.0>

[3] HeyGen, "Release v0.10.0," HyperFrames GitHub Releases（Breaking Changes：Undici 8、Node ≥ 22.19）. [Online]. Available: <https://github.com/heygen-com/hyperframes/releases/tag/v0.10.0>

[4] Remotion, "remotion," npm registry（实测 2026-12-20：latest = 4.0.550，2026-12-14 发布；无 5.x；`alpha` 标签停在 2023 年的 4.1.0-alpha12）. [Online]. Available: <https://www.npmjs.com/package/remotion>

[5] Remotion, "`remotion`: Prepare Remotion 5.0," Pull Request #3750, remotion-dev/remotion（2024-04-22 创建，2026-11-18 仍有更新，未合并；含 LICENSE 改动与 5.0 默认值改动）. [Online]. Available: <https://github.com/remotion-dev/remotion/pull/3750>

[6] HeyGen, "Release v0.10.50" 与 "Release v0.10.49," HyperFrames GitHub Releases（v0.10.50 "Two defaults changed"；v0.10.49 起 lint 把高代价循环与冻结改报 error）. [Online]. Available: <https://github.com/heygen-com/hyperframes/releases/tag/v0.10.50> ; <https://github.com/heygen-com/hyperframes/releases/tag/v0.10.49>

[7] HeyGen, "HyperFrames," GitHub repository（README 与 CONTRIBUTING 无 semver 或 API 稳定性条款；实测 2026-12-20：110,780 stars、10,352 forks、290 个 open issue；仓库描述 "Open-source AI video editor … By HeyGen"；运行要求 Node 22.19+ 与系统 FFmpeg）. [Online]. Available: <https://github.com/heygen-com/hyperframes>

[8] HeyGen, "CLI," HyperFrames Docs（自动更新在 1.0 前不跨 minor；"The first run only shows the telemetry notice and sends nothing. Events start on the next run"；`HYPERFRAMES_NO_TELEMETRY`、`DO_NOT_TRACK` 等关闭开关）. [Online]. Available: <https://hyperframes.heygen.com/packages/cli>

[9] Remotion, "LICENSE.md," remotion-dev/remotion（最后提交 c86fc72b，2026-11-09；≤3 名员工的营利组织、个人、非营利与评估免费，其余须 Company License；"In Remotion 5.0, the license will slightly change"）. [Online]. Available: <https://github.com/remotion-dev/remotion/blob/main/LICENSE.md>

[10] HeyGen, "packages/core/src/fonts/aliases.ts" 与 "deterministicFonts.ts," HyperFrames 源码（`FONT_ALIAS_MAP` 把 `pingfang sc`、`songti sc`、`hiragino sans gb`、`heiti sc` 映射到 `noto-sans-sc`，`sf mono`、`menlo` 映射到 `jetbrains-mono`；HTML 内已有 `@font-face` 的族不注入）. [Online]. Available: <https://github.com/heygen-com/hyperframes/blob/main/packages/core/src/fonts/aliases.ts>

[11] HeyGen, "Data and maps," HyperFrames Docs（"Prompt animated charts, count-up stats, and maps"，catalog 的 Data 块）. [Online]. Available: <https://hyperframes.heygen.com/prompting/data-and-maps>

[12] HeyGen, "Frame adapters," HyperFrames Docs（内置 seek 覆盖 GSAP、CSS、Anime.js、Lottie、Three.js、Web Animations、TypeGPU）. [Online]. Available: <https://hyperframes.heygen.com/concepts/frame-adapters>

[13] HeyGen, "HyperFrames vs Remotion," HyperFrames Docs（"Remotion is older and much more established"；Remotion 是 "One pure function of the frame number, no timeline to register, no contract to get subtly wrong"；HyperFrames 要守 paused timeline、无墙钟、无未播种随机数，"and breaks quietly if you don't"）. [Online]. Available: <https://hyperframes.heygen.com/guides/hyperframes-vs-remotion>

[14] HeyGen, "Determinism," HyperFrames Docs（"Fonts and Chrome versions differ between computers, so a local render can shift by a pixel from one machine to the next. Render in Docker when you need exact reproducibility"；macOS 不走 BeginFrame 捕获）. [Online]. Available: <https://hyperframes.heygen.com/concepts/determinism>

[15] HeyGen, "Rendering," HyperFrames Docs（质量档 draft、looks（默认，CRF 16）、delivery；单个 HTML 文件超过 16 MB 报 `COMPOSITION_TOO_LARGE`；分段捕获与 `--resume`）. [Online]. Available: <https://hyperframes.heygen.com/guides/rendering>

[16] HeyGen, "Voice and audio," HyperFrames Docs（本地免费 TTS 为 Kokoro，HeyGen 音色需 API key；音频以带 `data-start` 的 `<audio>` 进时间线）. [Online]. Available: <https://hyperframes.heygen.com/guides/voice-and-audio>

[17] GreenSock, "Standard 'No Charge' License"（npm `gsap` 的 license 字段指向此页，不是 OSI 许可；实测 2026-12-20 latest = 3.15.1）. [Online]. Available: <https://gsap.com/community/standard-license/>

[18] HeyGen, "packages/parsers/src/ffBinaries.ts," HyperFrames 源码（FFmpeg 解析顺序：`HYPERFRAMES_FFMPEG_PATH` 与 `HYPERFRAMES_FFPROBE_PATH`，否则可信 PATH；不信任 node_modules、项目目录与 cwd 下的 PATH 条目）. [Online]. Available: <https://github.com/heygen-com/hyperframes/blob/main/packages/parsers/src/ffBinaries.ts>

[19] pnpm, "Settings: minimumReleaseAge," pnpm Docs. [Online]. Available: <https://pnpm.io/settings>
