# vibe-video（已迁入 ThreeFish-AI/maxwell）

> 本仓已归档（只读）。Skill 已搬到 [ThreeFish-AI/maxwell](https://github.com/ThreeFish-AI/maxwell) 的 [`skills/arsenal/vibe-video/`](https://github.com/ThreeFish-AI/maxwell/tree/main/skills/arsenal/vibe-video)，以后在那边维护，提交历史也带过去了；新 Issue/PR 请到 [maxwell](https://github.com/ThreeFish-AI/maxwell/issues)。怎么装看[新地址的 README](https://github.com/ThreeFish-AI/maxwell/blob/main/skills/arsenal/vibe-video/README.md)；下面是归档前的说明，照里面的命令装到的是旧版。

[![License: MIT](https://img.shields.io/badge/License-MIT-informational.svg)](LICENSE) [![Platform: macOS](https://img.shields.io/badge/platform-macOS-333333.svg)](#三安装)

读透一份信源，交付一支 1080p30 的科普视频——由 AI Agent 执行、人做评审决策的十阶段流水线。

**vibe-video** 是一个可安装的 agent Skill（Claude Code 等）加 Python / Remotion 工具链：把「信源精读 → 逐字稿 → 配音 → 代码动画 → 终渲」固化为十个带通过门的阶段。内容层（①–⑥）的写作阶段产出**可回溯、像人写的逐字稿**（每句口播都能落到信源证据），生产层（⑦–⑩）的工具阶段完成声音克隆配音、React 场景动画、抽帧质检与终渲交付。全片派生自文本单一事实源——改稿后 `build → tts → render` 一条链重跑，全程不打开任何剪辑软件。

<p align="center">
  <img src="assets/quickstart/hello-video.gif" width="88%" alt="Demo：顶部分段章节进度条段宽随时长、填充跨段推进，标题 spring 入场、能力标签错峰弹入——画面、配音、字幕全部由代码生成">
</p>

## 一、核心能力

- **两档配音（I-034/040）**：全程（含终渲与交付）默认 edge-tts 草声（免费、秒级、需联网）——未点名重配即以 edge 成片交付；整集评审后由用户显式触发 IndexTTS-2.5 + 本人声音重配（10–14 秒干净样本克隆，风格档控制语气）。克隆实跑须本人显式点名并带 `--final-voice` 具名授权（zh/en 各算一次独立要求，agent 不得主动提议）；规则 SSOT 见 [references/07-tts-voice.md](references/07-tts-voice.md)，克隆机制见 [references/VOICE-CLONING.md](references/VOICE-CLONING.md)。
- **Remotion 全代码动画**：每个画面是一个 React 场景组件——可 review、可 diff、可编程复渲；frozen 运动层提供跨集一致的时序语汇（时长令牌 / 缓动 / 弹簧 / 错峰），主题与构图每集独立设计。
- **抽帧 QA 门**：草渲后按幕 / 句 / 末 N 句及 Transition/Loop 窗口抽帧，自动体检黑帧与安全区，连续性仍由人工验收——把「渲染缺陷靠肉眼全程盯」压缩为「机器点名 + 定点目检」。
- **archify 动效图例**：架构图（archify Skill 产物，见「相邻 Skill」）逐章录制为视频动效；覆盖门按句级锚定率执法「图与口播互证」，整幕零锚定即 FAIL。
- **字幕导出**：srt / vtt 双格式，cue 终点不含句间停顿——外挂字幕的静默期不留残字。
- **双语版本（zh/en）**：英文逐字稿与主稿句 id 1:1 对齐（分镜/场景全复用，时间轴随英文配音自动重排）、按语言独立的配音槽位与预算门、画面文案轻量 i18n、按语言后缀的渲染与交付归档——`--lang` 一参切换（机制见 [references/PIPELINE.md §五「双语渲染」](references/PIPELINE.md)）。
- **1080p30 终渲交付**：音频 manifest 驱动全片时间轴，零手工对轨；时序常数单一事实源（timing.json），TS 与 Python 两侧共读，双语言镜像漂移结构性不存在。

## 二、流水线总览

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/pipeline-layers/pipeline-layers-dark.png">
  <img src="docs/diagrams/pipeline-layers/pipeline-layers-light.png" alt="十阶段双层流水线：内容层（文档驱动）① 信源精读取证 → ② 策划案 → ③ 逐字稿单一事实源 → ④ 双重校验 → ⑤ 成文优化 → ⑥ 分镜表；生产层（工具驱动）由 ⑤ 定稿后下行 ⑦ TTS 合成、由 ⑥ 下行 ⑧ 场景实现（代码动画，引擎按系列选定），二者汇合经 ⑨ 草渲 + 抽帧 QA 迭代修正，最终 ⑩ 终渲交付 1080p30">
</picture>

①–⑥ 为**内容层**（写作产物，由人/代理撰写），⑦–⑩ 为**生产层**（由工具执行）：

| 阶段 | 产出 |
| --- | --- |
| ① 信源精读取证 | 取证笔记（A/B/C 三型分流） |
| ② 策划案生成 | planning.md（含钩子候选矩阵） |
| ③ 逐字稿写作 | narration.md（全片单一事实源），`build` 派生 narration.json |
| ④ 双重校验 | 真实性 + 易懂性双重校验（`check`） |
| ⑤ 成文优化 | 研究笔记 / 策划案 / 逐字稿 / 分镜按「结构 → 衔接 → 句子 → 词句」四层改成人写模样，只改表达不改事实 |
| ⑥ 分镜表生成 | storyboard.md（`check` 执法 beat 覆盖与分镜↔代码互比） |
| ⑦ TTS 配音 | 逐句 mp3 + 时长 manifest（`tts`，幂等续跑），`captions` 导出 srt/vtt |
| ⑧ 场景实现 | 全代码动画：Remotion 集写 React 场景组件（tsc + 运动层单测），HyperFrames 集写 HTML 子合成加 GSAP（hyperframes lint）；引擎按 [路由协议](references/ENGINE-ROUTING.md) 判定，系列内固定 |
| ⑨ 草渲 + 抽帧 QA | draft.mp4（Remotion 半分辨率，HyperFrames 全分辨率）+ 抽帧自动体检（`render` / `qa`） |
| ⑩ 终渲与交付 | 1080p30 final.mp4（`render --final`）+ `deliver` 按系列子目录与集标题 vN 归档到可配根路径 |

全部阶段的唯一声明源是 [`references/stages.toml`](references/stages.toml)；各阶段**通过门**的权威速查见 [SKILL.md 十阶段速查](SKILL.md)（门列与 `stages.toml` 的 `gate` 逐字同源、测试执法），本表不再抄录——无执法的抄本必漂移（② 门曾缺「钩子候选矩阵」而无人察觉）。每阶段的代理规格见 [`references/`](references/)。

## 三、安装

Skill 本体是纯指令，零依赖即装即用；下表工具链（含配音机制 vibe-tts）仅运行流水线时需要。

### 前置依赖（Prerequisites）

| 依赖 | 说明 |
| --- | --- |
| macOS 渲染主机 | 场景字体走系统 CJK 字体栈（PingFang SC / Songti SC / SF Mono），未内嵌字体文件，渲染与抽帧 QA 仅支持 macOS（Remotion 与 HyperFrames 两种引擎都是） |
| [uv](https://docs.astral.sh/uv/) | 运行全部 Python 脚本（`uv run --no-project --with …` 按需取依赖，无需预装环境） |
| pnpm ≥ 12 | 分集工程（Remotion / HyperFrames）的依赖安装（workspace 隔离与构建脚本许可已按 pnpm 12 行为配好） |
| Node ≥ 23.6 | 运动层单测用 `node --test` 原生跑 TS |
| （HF 集）完整 ffmpeg | 只给 `render.engine = "hyperframes"` 的集用：渲染、抽帧 QA 与 `tempo_audio.py` 都要 psnr / afade / alimiter，Remotion 内置的裁剪版没有。用 `VIBE_VIDEO_FFMPEG` 指向（如 Homebrew 的 ffmpeg），ffprobe 须同目录，未设即大声退出；见 [references/08b](references/08b-hyperframes-implementation.md) 第五章 |
| playwright（Python） | archify 图解录制驱动（按需 `uv run --with playwright`，无需预装；进程纪律见 [references/PIPELINE.md](references/PIPELINE.md) §十） |
| 系统 Chrome | archify 录制器以 `channel="chrome"` 起真实 Chrome 的无头实例（无头优先、用后即关，见 [references/PIPELINE.md](references/PIPELINE.md) §十） |
| [ThreeFish-AI/vibe-tts](https://github.com/ThreeFish-AI/vibe-tts) | 配音机制原语（TTS SSOT）：`scripts/tts.py` import 时即定位，缺位即退出并打印安装命令（edge 草声也依赖）。安装：`git clone https://github.com/ThreeFish-AI/vibe-tts ~/projects/vibe-tts && ln -sfn ~/projects/vibe-tts ~/.claude/skills/vibe-tts`，或设 `VIBE_TTS_HOME=<clone 根>`；完整定位顺序见 [references/PIPELINE.md](references/PIPELINE.md)「环境变量」节 |
| （可选）IndexTTS-2.5 本地服务 | 声音克隆后端（默认 `127.0.0.1:8766`），部署见 [references/VOICE-CLONING.md](references/VOICE-CLONING.md) §二 |
| （可选）gh | 仅用于需登录的信源取证（私有仓库的文件、Issue、PR），取数用本机已登录的 `gh`，用法与边界见 [references/01-source-extraction.md](references/01-source-extraction.md)「需登录的信源」节 |

表中版本为**最低地板**：所有依赖（含分集工程内的 Remotion 家族）一律优先最新稳定版——建集装依赖前先 `npm view remotion version` 对照，追新与跨 major 升级规则见 [references/PIPELINE.md](references/PIPELINE.md) §九。

### Claude Code（推荐）

```bash
git clone https://github.com/ThreeFish-AI/vibe-video ~/projects/vibe-video
ln -s ~/projects/vibe-video ~/.claude/skills/vibe-video
```

装完开一个新会话使 Skill 被发现（Claude Code 监视技能目录，已开的会话通常也能即时生效）。

### 其他宿主与 skills CLI

vibe-tts 的多宿主挂载同理：同一 clone 再链 `~/.agents/skills/vibe-tts`，或设 `VIBE_TTS_HOME` 指向 clone 根。

```bash
npx skills add ThreeFish-AI/vibe-video   # 交互选择宿主；--copy 可选固化副本
```

- **多宿主共享**：把同一 clone 再链到 `~/.agents/skills/vibe-video`，或设 `VIBE_VIDEO_HOME=<clone 根>` 指到任意安装位置——包装器按 `VIBE_VIDEO_HOME` → `~/.claude/skills/vibe-video` → `~/.agents/skills/vibe-video` 顺序解析。
- 其余环境变量（工作区指派、tts-store、IndexTTS 服务等）见 [references/PIPELINE.md](references/PIPELINE.md)「环境变量」节。

### 验证安装

- 宿主内：`/skills`（Claude Code / Codex）或 Skills 面板（Cursor）应列出 vibe-video；
- CLI 冒烟：`uv run --no-project <clone 根>/scripts/scaffold.py --help` 可正常打印；vibe-tts 侧 `python3 ~/.claude/skills/vibe-tts/scripts/vibe_tts.py styles` 应列出风格表。

### 更新与卸载

- 更新：clone 目录内 `git pull`（软链自动生效），或 `npx skills update`。
- 卸载：`rm -r ~/.claude/skills/vibe-video`（软链形态只删软链、clone 保留；--copy 形态删的是副本目录），可选清理 `~/Library/Application Support/vibe-video/tts-store` 缓存。

## 四、快速上手（Quickstart）

变量约定（完整定义见 [references/PIPELINE.md](references/PIPELINE.md) 路径变量一节）：`$T` = Skill 根（安装位置），`$W` = 内容工作区根，`$P` = 分集工程。以下开箱即 edge 草声跑一支两幕三句话的 mini 片（免本地模型与声音样本，需联网）；用自己的声音克隆重配见 [references/VOICE-CLONING.md](references/VOICE-CLONING.md)。

```bash
T=~/.claude/skills/vibe-video
W=~/my-videos
P=$W/episodes/hello-video

# 1) 初始化内容工作区（幂等：哨兵 + series.json + voices/ + 工作区包装器）
uv run --no-project $T/scripts/scaffold.py --init-workspace $W

# 2) 建集脚手架（在 $W 内执行，脚本靠哨兵 .vibe-video-root 定位工作区）
cd $W
uv run --no-project $T/scripts/scaffold.py hello-video --title "你好 vibe-video"

# 3) mini 篇幅调整：把时长预算窗缩到三句话的量级（引擎开箱即 edge 草声）；档位写草集，
#    配音和终渲不用等你点头（正集、大集要，规则见 references/02）
sed -i '' -e 's/^target_minutes = .*/target_minutes = [0.1, 2.0]/' "$P/pipeline.toml"
echo '成本档位: 草集' > "$P/script/planning.md"

# 4) 写 mini 逐字稿（narration.md 是全片单一事实源；`## Pn 幕名` + 一句一行，
#    幕标题还会派生为顶部分段章节进度条的段内文字）
cat > "$P/script/narration.md" <<'EOF'
## P0 开场

- [p0-01] 这是一支画面、配音、字幕全部由代码生成的视频。
- [p0-02] vibe-video 流水线把它自动做了出来。

## P1 收束

- [p1-01] 顶部进度条，就是章节在走的证明。
EOF

# 5) 写 mini 分镜表（check 门要求每个 beat 的句区间覆盖本幕全部句子）
cat > "$P/script/storyboard.md" <<'EOF'
| 镜号 | 句区间 | 画面 | 动效 |
| --- | --- | --- | --- |
| 0-A | p0-01..p0-02 | accent 视觉锚冲击入场 + 错峰词卡 | FadeUp |
| 1-A | p1-01 | 章节进度条放大解剖图（与顶部条逐帧同步） | FadeUp |
EOF

# 6) 放入两幕场景组件，并在 $P/video/src/Main.tsx 注册（加 import {P0} 与 {P1}；
#    给刻意留空的 SCENE_COMPONENTS 表各填一行 `P0: P0,` / `P1: P1,`，键 = 幕名
#    ——每幕必须注册，漏一幕渲染即报错；规格见 references/08）
cp $T/assets/quickstart/P0.tsx $T/assets/quickstart/P1.tsx "$P/video/src/scenes/"

# 7) ③④⑥ 内容流水线：逐字稿派生（narration.json + 章节标签 chapters.json）
#    + 内容门（时长预算 / 分镜覆盖 / 读法陷阱）
uv run --no-project $W/scripts/pipeline.py --project $P build
uv run --no-project $W/scripts/pipeline.py --project $P check

# 8) ⑦ 配音（edge 草声按分集包装器契约直调，三句秒级；克隆升档见 references/07。
#    配音机制住 vibe-tts——首次运行前按「前置依赖」装好 vibe-tts，缺位会大声退出并打印安装命令）
cd "$P" && uv run --no-project --with edge-tts --with mutagen scripts/tts.py

# 9) ⑨ 草渲 + 抽帧体检（先装分集依赖；产物 $P/out/draft.mp4）
cd "$P/video" && pnpm install
cd "$W"
uv run --no-project $W/scripts/pipeline.py --project $P render
uv run --no-project $W/scripts/pipeline.py --project $P qa --video out/draft.mp4 --last-n 2 --check
```

全绿后交付：`captions` 导出 srt/vtt，`render --final` 出 `out/final.mp4`（本文首屏 Demo 即由本流程产出）；`deliver`（`--root` 一次性或 env `VIBE_VIDEO_DELIVER_ROOT` 持久指定归档根）把成片按 `<根>/<系列id>/<标题> vN.mp4` 归档。随时可用 `status`（阶段新鲜度，两处点没点头，以及归档到第几版、之后旁白改了几句）与 `doctor`（环境自检）定位问题。真实制作的完整清单（信源取证、series.json 登记、概念色设计）见 [references/PIPELINE.md](references/PIPELINE.md)。

## 五、文档地图

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | Skill 路由壳：任务分流、工作流、十阶段速查、关键不变量、运行时陷阱、按需加载 |
| [references/PIPELINE.md](references/PIPELINE.md) | 机制 SSOT：脚本清单、pipeline.toml 字段表、路径变量与环境变量、复用边界 |
| [references/](references/) | 阶段规格（`01`–`10` 每阶段一份，文件号 = 阶段序号，可直接作为子代理 prompt）与声音克隆、读音、建模等手册 |
| [RSI.md](RSI.md) | RSI 自改进回路（通用协议已上收 [ThreeFish-AI/rsi](https://github.com/ThreeFish-AI/rsi)）：Skill 缺陷/改进的 ledger 登记、子代理附加纪律、统一 G0–G4 门禁与 PR 回流 |
| [CHANGELOG.md](CHANGELOG.md) | 版本史与迁移记录 |

全量文档索引（含手册、评测集、研究文档与资产目录）见 [docs/.agents/knowledge-map.md](docs/.agents/knowledge-map.md)。

## 六、相邻 Skill

同一作者的配套技能：[guided-learn](https://github.com/ThreeFish-AI/guided-learn)（产出《精读与通俗拆解》；其精读产物是 Stage ① 的 C 型输入信源（见 [references/01](references/01-source-extraction.md)），无产物时是精读上游）、[archify](https://github.com/tt-a1i/archify)（架构图绘制与动效录制，阶段 ⑧ 的图例资产来源、覆盖门的消费对象）、[vibe-tts](https://github.com/ThreeFish-AI/vibe-tts)（单段文本配音与 IndexTTS 服务起停；Stage ⑦ 的配音机制原语 SSOT，安装见「前置依赖」）。

## 七、致谢

本仓自 ThreeFish-AI/negentropy（Apache-2.0）的 `apps/negentropy-influence/pipeline/` 抽取为独立技能，并沿用其 2026-08–2026-09 的流水线演化成果：单文件 Canvas 制作包 → Remotion 工程模式 → 九阶段门禁化 → 双锚点独立技能。反馈欢迎在仓库开 Issue，或按 [RSI.md](RSI.md) 回路直接发起改进 PR。

## 八、许可与合规

- **本仓代码**：[MIT](LICENSE)。
- **Remotion**：个人与不超过 3 人的公司免费，更大团队需购买[商业许可证](https://www.remotion.dev/license)。
- **IndexTTS-2.5**：按 [bilibili 模型使用许可](https://github.com/index-tts/index-tts/blob/main/LICENSE)发布——个人 / 研究用途可用，商用需联系 indexspeech@bilibili.com（详见 [references/VOICE-CLONING.md](references/VOICE-CLONING.md) §八）。
- **edge-tts**：微软在线语音接口；发布前请确认目标平台对合成语音的标注要求。
- **声音权利**：克隆他人声音必须取得本人书面授权。声音样本是生物特征：样本目录整目录 gitignored，仓库只存指纹（refs.toml）。
