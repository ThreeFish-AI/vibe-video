# 双引擎实施方案（已批准）：改动清单、爆炸半径与版本建议

> **结论先行**：分四期落地。A 期只做引擎中立的地基（`render.engine` 字段、ffmpeg 解析器、按引擎选模板的骨架门），存量 Remotion 集零行为变化，由前后输出逐字对拍证明；B 期加 HyperFrames 骨架、时间轴编译与渲染分派；C 期把 [路由协议](../../references/ENGINE-ROUTING.md) 迁入 `references/` 并接上策划声明；D 期由 owner 选一集真实内容试点。改动约 20 个文件，爆炸半径最大的是 `verify_skeleton.py`，所有存量集都过它。版本我建议 0.1.0（兼容的大功能新增，符合 minor 的定义），按约定须 owner 声明，不声明就按默认 patch。审批前不动任何代码，证据见 [审计报告](video-engine-dual-audit.md)，台账 [I-146](../.agents/issue.md)。

## 一、目标与硬约束

| 编号 | 约束 | 验证方式 |
|---|---|---|
| C1 | 存量 Remotion 集行为不变：`assets/video-skeleton/` 字节不变；全 Remotion 工作区跑 `verify_skeleton.py --strict` 前后输出逐字相同 | 测试对拍 fixture 工作区；negentropy 真实分集只读对拍一次 |
| C2 | 时间轴 SSOT 唯一：timing.json 加 manifest；HF 的 `data-start` 只能由编译脚本生成，不手写秒数 | 测试：编译产物帧数等于 `timeline.compute()` |
| C3 | HF 集有对等的门：骨架字节门、抽帧 QA、`hyperframes lint` | B 期验收清单 |
| C4 | 依赖经审计：HF 精确钉版，GSAP 本地 vendor 并附许可说明，完整 ffmpeg 是机器前置而不是 npm 依赖 | PIPELINE.md §八、§九 与 README 前置依赖表 |
| C5 | 全量测试本地总时长仍在 3 分钟内；真渲染的集成测试默认跳过 | 每期跑 RSI.md 的 machine_checks 并记录耗时 |

## 二、改动清单与爆炸半径

| 文件 | 改动 | 爆炸半径 | 期 |
|---|---|---|---|
| [scripts/config.py](../../scripts/config.py) | SCHEMA 加 `render.engine`，取值 remotion 或 hyperframes，缺省 remotion | 所有读 pipeline.toml 的入口；缺省值保证存量集不变 | A |
| [scripts/qa_frames.py](../../scripts/qa_frames.py)、[record_archify.py](../../scripts/record_archify.py)、[record_archify_all.py](../../scripts/record_archify_all.py)、[archify_lead.py](../../scripts/archify_lead.py)、[tempo_audio.py](../../scripts/tempo_audio.py) | 按分集引擎分派 ffmpeg（[engines.py](../../scripts/engines.py)）：hyperframes 集读 `VIBE_VIDEO_FFMPEG`，未设即大声退出；Remotion 集不读环境变量，沿用现在的 `pnpm exec remotion ffmpeg` 与 `find_remotion()`；archify 录制经 `--project $P` 得知分集引擎 | 抽帧 QA、archify 录制、提速链；Remotion 集行为不变 | A |
| [scripts/verify_skeleton.py](../../scripts/verify_skeleton.py) | 按集读 `render.engine` 选模板与 skeleton.toml；I1 按（系列, 引擎）分组；缺字段按 remotion | 全部存量集，风险最高，须前后逐字对拍 | A |
| [references/PIPELINE.md](../../references/PIPELINE.md) | §七 改写引擎结论并指向路由协议；§八 加 HyperFrames 与 GSAP 许可行；§九 加 HF 钉版策略；环境变量表登记 `VIBE_VIDEO_FFMPEG`；pipeline.toml 字段表加 `render.engine` | 全部阶段规格的引用面 | A、B |
| `assets/hyperframes-skeleton/`（新） | `skeleton.toml`；根 `index.html` 模板（字幕带、章节进度条、字体自声明）；`compositions/` 场景样例；`vendor/gsap.min.js` 与许可文件；`package.json.tmpl`（精确钉版）；`pnpm-workspace.yaml`；`pipeline.toml.tmpl`（带 `[render] engine`）；三份引擎无关的薄包装 | 只影响 `--engine hyperframes` 新建的集 | B |
| [scripts/hf_compile.py](../../scripts/hf_compile.py)（新，名字待定） | 读 manifest、timing.json 与 chapters.json，调用 `timeline.compute()`，生成根 `index.html` 的音频、字幕与场景挂载（`data-start`、`data-duration`，秒 = 帧 ÷ fps），句级 beat 偏移以变量传给场景子合成 | 只影响 HF 集；复用 [timeline.py](../../scripts/timeline.py)，不另写时间轴 | B |
| [scripts/scaffold.py](../../scripts/scaffold.py) | 加 `--engine {remotion,hyperframes}`，缺省 remotion；HF 分支换模板目录，钉版提示按引擎打印 | 建集入口；缺省分支产物逐字节不变 | B |
| [scripts/pipeline.py](../../scripts/pipeline.py) | `render` 按引擎分派，HF 分支先编译再渲染，并注入遥测与自动更新关闭、ffmpeg 路径；`--lang en` 预检只对 Remotion 集比文件；`doctor` 加完整 ffmpeg 检查 | 渲染入口；Remotion 分支命令不变 | B |
| [scripts/check_script.py](../../scripts/check_script.py) | `--check-scenes` 对 HF 集改扫 `compositions/*.html` 的 beat 引用，做不到就点名跳过 | ④⑥ 内容门 | B |
| [references/08b-hyperframes-implementation.md](../../references/08b-hyperframes-implementation.md)（新） | HF 场景写法、seek 规则、字体自声明、渲染红线、钉版与升级 | 只影响 HF 集 | B |
| 路由协议迁入 `references/`，[02 规格](../../references/02-planning.md) 加「渲染引擎」头部声明 | 本提案转正；`pipeline.py check` 加声明与字段一致性门 | ② 策划 | C |
| [SKILL.md](../../SKILL.md) 与 [stages.toml](../../references/stages.toml) | ⑧ 的 name 与 gate 措辞改成引擎中立，`id = "remotion-scenes"` 不改名（改名牵动测试与外部引用）；`skill` 仍指 08，08 开头加一句「HF 集转 08b」；关键不变量补「系列内引擎固定」 | 路由壳；快速表门禁列逐字抄 stages.toml，测试钉住 | C |
| `tests/` | 见第三章各期验收 | 新增测试预算 20 秒以内 | A 至 C |
| [README.md](../../README.md) | 前置依赖表加完整 ffmpeg 一行（仅 HF 集必需） | 门面 | B |
| [CHANGELOG.md](../../CHANGELOG.md)、[issue.md](../.agents/issue.md)、[knowledge-map.md](../.agents/knowledge-map.md) | 按既有约定每期登记 | 无 | 每期 |

不改的：`assets/video-skeleton/` 全部文件、`timing.json` 默认值、`timeline.py` 的计算、[build_narration.py](../../scripts/build_narration.py) 与 TTS 链路。HF 集与 Remotion 集共用 ① 到 ⑦ 的全部产物和 ⑩ 的字幕与交付，分叉只在 ⑧ 的场景代码与 ⑨⑩ 的渲染命令。

## 三、分期与验收

**A 期：地基，零行为变化**。验收：① 全量测试绿；② 新测试覆盖 `render.engine` 的缺省、合法值与非法值；③ ffmpeg 解析器在环境变量设与不设两种情况下的返回；④ `verify_skeleton.py` 在全 Remotion 的 fixture 工作区上，新旧版本输出逐字相同，在混合工作区上按（系列, 引擎）分组；⑤ 用 negentropy 真实分集只读对拍一次 `verify_skeleton.py --strict` 前后输出。A 期可以单独合并，即使 B 期不做也没有副作用。

**B 期：HF 骨架与渲染**。验收：① `scaffold.py --engine hyperframes` 建出的集过 `verify_skeleton.py`；② 编译产物帧数等于 `timeline.compute()`（单元测试，不真渲染）；③ 端到端一次：build、tts、render、`qa --check` 得 `FAIL 0`，两次渲染 md5 相同，`hyperframes lint` 0 error；④ 字体：PingFang 与 Songti 经 `local()` 自声明后，标题 600 字重与衬线在抽帧里都对（本次试跑字重没过，B 期必须解决）；⑤ 真渲染的端到端测试默认跳过，用环境变量打开，不计入 3 分钟预算。

**C 期：路由入规格**。验收：① 路由协议在 `references/` 落地，表格与流程图的规则 ID 集合由测试钉住；② planning.md 声明行的解析与一致性门有正反用例；③ SKILL.md 与 stages.toml 的现有测试全绿。

**D 期：首个真实 HF 集**。owner 从命中 R7 或 R8 的选题里挑一集，按试点对待：⑧ 写场景时把 HF 特有的坑记进 08b，交付前与同系列预期视觉对拍。前 3 集的回退情况计入[审计报告第六章](video-engine-dual-audit.md)的撤销条件。

## 四、关键设计决策

1. **字段名 `render.engine`**：`[tts] engine` 已经占了 engine 这个词，裸 `engine` 会让 agent 和读者在两个引擎之间猜。`[render]` 表本来就放渲染参数。
2. **ffmpeg 走机器前置**：用 Homebrew 的系统 ffmpeg，经 `VIBE_VIDEO_FFMPEG` 指给 HF 与 QA。不把 ffmpeg-static 加进 npm 依赖：它的二进制是 GPL-3.0-or-later，放进模板依赖等于给每集带一份 GPL 二进制，过不了 [RSI.md](../../RSI.md) 第九节第 14 条「不引入未审计第三方依赖或新许可冲突」。HyperFrames（Apache-2.0）与 GSAP 两项新依赖的审计记录就是本方案与审计报告。试跑里用它只是临时工具，装在 `.temp/` 下。
3. **字体自声明，不用 Noto**：HF 骨架用 `@font-face` 加 `local()` 把 PingFang SC、Songti SC、SF Mono 声明成自有族名，渲染约束与 Remotion 一样只在 macOS。选这条而不选 Noto，是因为 R1 规定系列内引擎固定，但同一个频道的不同系列之间，观众仍会对比字形；Noto 方案能跨平台，可它让 HF 集和 Remotion 集长得不一样。字重问题按「每个字重一条 `@font-face`，`local()` 指向具体字重的 PostScript 名」在 B 期验证。
4. **GSAP 本地 vendor**：上游样例从 jsdelivr 拉 GSAP，渲染期依赖网络不可接受。钉一个版本放进骨架，附许可文件；GSAP 的 Standard "No Charge" 许可不是 OSI 许可，登记进 PIPELINE.md §八。
5. **HF 钉版策略**：精确钉版，选发布满一天的版本（pnpm 冷却期）；同一 minor 内的 patch 追新按 `[[skeleton.drift]]` 登记；跨 minor 一律走 RSI，因为 pre-1.0 的 minor 都写明 breaking。遥测、自动更新、自动装 skill 四个开关由 `pipeline.py render` 强制注入，不靠用户记得。
6. **场景用子合成**：每幕一个 `compositions/P<n>.html` 子合成，根 `index.html` 由编译脚本生成。句级 beat 偏移以变量传入，场景里按句 id 取时点，对应 Remotion 的 `beatWindow`，分镜互比门照样能解析。

## 五、版本建议

约定：未经人为声明只升 patch，major 与 minor 不得擅自升级。CHANGELOG 的 `[Unreleased]` 已经排着一个 Breaking 节，标注建议发版 0.0.3（更名与阶段重编号）。

我的判断是 minor。双引擎是兼容的大功能新增：缺省值保证存量集零改动，新能力全部 opt-in，正好落在「兼容的、常规的、大的新增功能升 minor」这一档；按 patch 发，版本号会把一个新渲染引擎和一次错字修复放在同一档，下游读版本号时无从区分。

具体建议：先把现有 `[Unreleased]` 按已定的 0.0.3 发掉；双引擎在 A 到 C 期全部合并后发 0.1.0。前提是 owner 明确声明 minor；不声明就按默认发 0.0.4。A 期单独合并时不发版，跟随 C 期一起发，避免出现一个只有地基、没有功能的版本。

## 六、风险、回滚与 owner 决策

| 风险 | 概率 | 影响 | 应对 |
|---|---|---|---|
| `verify_skeleton.py` 改动误伤存量集 | 中 | 高：所有系列的漂移门 | A 期强制前后逐字对拍，含真实分集只读对拍 |
| HF 钉版窗口内上游 breaking | 高 | 中：只影响 HF 集 | 精确钉版，跨 minor 走 RSI，撤销条件②兜底 |
| 字重或字形在 B 期修不好 | 中 | 中：HF 集观感 | 撤销条件③；R5 已把衬线主导的集挡在 HF 外 |
| HF 长集性能或 16 MB 上限 | 未知 | 中 | R6 把超过 10 分钟的集挡在 HF 外，D 期再取证 |
| 维护面翻倍拖慢 Remotion 主线 | 中 | 中 | HF 入口只有 R7 与 R8 两条；撤销条件①兜底 |

回滚：A 期对行为中立，可单独保留；B、C 期新增文件为主，回滚等于删除 HF 骨架、编译脚本与分派分支，Remotion 路径不受影响。

owner 2026-12-20 按推荐全部批准四项决策：

1. 批准「Remotion 默认、HF 按系列 opt-in」与第二章的路由表，按 A 到 D 期推进。
2. 字段名用 `[render] engine`。
3. 双引擎合并后发 0.1.0（owner 已声明 minor）。
4. HF 骨架字体走 `local()` 自声明，文档标明仅 macOS；出现 Linux 渲染需求时再评估 vendor Noto。
