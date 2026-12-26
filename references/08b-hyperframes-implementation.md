# Stage ⑧ HyperFrames 场景实现（skill 规格 · 08b）

> Stage ⑧ 的 HyperFrames 分支：把 `script/storyboard.md` 的分镜实现为 `video/compositions/<幕>.html` 子合成，直至草渲抽帧 QA 通过、终渲出片。只适用于 `pipeline.toml` 声明 `[render] engine = "hyperframes"` 的集；Remotion 集读 [08](./08-remotion-implementation.md)。引擎建集时按 [路由协议](./ENGINE-ROUTING.md) 预判、② 策划定案，系列内固定。

**结论先行**：HF 集与 Remotion 集共用 ① 到 ⑦ 的全部产物、⑨ 的抽帧 QA 与 ⑩ 的字幕和交付，分叉只有两处：场景写成 HTML 子合成加 GSAP 补间，渲染走 `hyperframes render`。时间轴仍只有一份算法（[timeline.py](../scripts/timeline.py)，与 Remotion 的 `timing.ts` 同构），根 `index.html` 由 [hf_compile.py](../scripts/hf_compile.py) 从 manifest 生成，场景里不写任何秒数。字幕带、章节进度条与幕间呼吸是 frozen chrome，几何与 Remotion 骨架同值。

## 一、工程结构与数据流

骨架源头是 [assets/hyperframes-skeleton/](../assets/hyperframes-skeleton/)，建集用 `scaffold.py <slug> --title "…" --engine hyperframes`，档位清单见该目录的 [skeleton.toml](../assets/hyperframes-skeleton/skeleton.toml)，[verify_skeleton.py](../scripts/verify_skeleton.py) 按集的引擎选模板比对。

| 路径 | 档位 | 作用 |
|---|---|---|
| `video/compositions/<幕>.html` | 每集新写 | 场景：每幕一个子合成，幕 id 与 narration.md 的 `## P1 幕标题` 一致 |
| `video/src/design/theme.css` | seeded | 本集概念色；底座 token 与 Remotion `theme.ts` 同值 |
| `video/chrome/vv-runtime.js`、`vv-chrome.css` | frozen | 字幕字号拟合与淡入、幕间呼吸、章节进度条、`VV.scene()` 注册入口、字体自声明 |
| `video/vendor/gsap.min.js` 与许可说明 | frozen | 渲染期唯一的动画库，钉死文件 |
| `video/src/timing.json` | overridable | 时序常数，hf_compile 与 qa_frames 经 timeline.py 共读 |
| `video/src/chapters.json` | seeded | build 从幕标题派生，进度条数据面 |
| `video/index.html` | 派生物 | [pipeline.py](../scripts/pipeline.py) `render` 每次重编，分集 `video/.gitignore` 已忽略，手改会被覆盖 |

数据流：narration.md → `build` → `tts`（manifest 每句实测时长）→ hf_compile 调 `timeline.compute()` 得帧号 → 写 `index.html`：音频、字幕与幕宿主的 `data-start` 是「帧 ÷ fps」的 double，句级帧号注入 `window.__VV__` → `hyperframes lint` → `hyperframes render` → `qa --check`。

边界帧的口径：`data-duration` 取满足「start + duration ≤ 末帧 ÷ fps」的最大 double，按秒判可见时相邻两句既不重叠一帧也不空一帧（[tests/test_hf_skeleton.py](../tests/test_hf_skeleton.py) 的 span 用例在四种帧率上钉住）。音频槽例外：`<audio>` 的 `data-duration` 取 mp3 实测时长（毫秒取整、不超句窗），因为句窗含句间停顿，槽比媒体长时 HyperFrames 每句报一条 compile WARN 再自行截短。

## 二、场景写法（契约）

样例见模板里的 [compositions-EXAMPLE.html.txt](../assets/hyperframes-skeleton/compositions-EXAMPLE.html.txt)（scaffold 不复制它，抄一遍骨架本身有价值）。骨架如下：

```html
<template id="P1-template">
  <div data-composition-id="P1" data-width="1920" data-height="1080">
    <div class="headline">上下文窗口</div>
    <style>[data-composition-id="P1"] .headline { font-family: var(--vv-serif); color: var(--text); }</style>
    <script>
      VV.scene("P1", ({ tl, q, w, at }) => {
        const bA = w('p1-01', 'p1-02');
        tl.from(q(".headline"), { y: 40, opacity: 0, duration: 0.6, ease: "power3.out" }, bA.start);
      });
    </script>
  </div>
</template>
```

- **时间只从句 id 取**。`VV.scene(幕 id, build)` 在字体就绪后建一条暂停的 GSAP 时间线交给 `build`，补间挂完才注册（先注册空时间线会被 HyperFrames 当成已就绪）。`build` 收到的上下文：`tl` 时间线；`root`、`q(sel)`、`qa(sel)` 在本幕根下取元素；`w(from, to?)` 返回 `{start, dur}`，是本幕局部秒，语义同 Remotion 的 `beatWindow`（句 id 区间含端点，只能取本幕句子，取不到即抛错）；`at(id)` 是某句起点；`dur(id)` 是该句窗口时长（含句间停顿）；`data` 是全集数据（含 `data.series`，即 build 派生的 series-layers）。
- **`w('id','id')` 的字面形态是解析器契约**：`check_script.py --check-scenes` 的分镜↔代码互比只认单引号句 id、函数名叫 `w`，`at('id')` / `dur('id')` 进句 id 存在性门。改名或抽成别的函数，互比会静默失效。
- **作用域**：样式选择器一律挂 `[data-composition-id="P1"]` 前缀，元素用 `q()` 在本幕根下取；幕与幕之间不共享 DOM。
- **颜色与字体只引变量**：颜色用 `var(--text)`、`var(--concept)` 一类 theme.css token；字体只用 `var(--vv-sans)` / `var(--vv-serif)` / `var(--vv-mono)`。直写 PingFang、Songti、Menlo 等系统族名会被 hf_compile 拦下（原因见第四章）。
- **幕间呼吸与尾幕**：幕间淡入淡出由 vv-runtime 统一做（首幕不淡入、末幕不淡出，同 SceneFade），场景里不要再叠；末幕自己做尾幕渐黑，从末 beat 推导，同 08 的规则。
- **数据本体不过冲**：柱高、数值、点位不用 back/elastic 一类过冲缓动，计数与图形同窗口、同缓动（同 08「数据本体红线」）。

## 三、seek 渲染红线

HyperFrames 逐帧 seek 时间线截图渲染，任意帧都必须只由「时间」决定。下面每条都出过或会出静默错帧：

1. **不靠回调改画面**：`onUpdate`、`onComplete`、`tl.call()` 在 seek 下会被跳过。计数器用 `textContent` 属性补间加 `snap: { textContent: 1 }`。
2. **同一属性多段补间用 fromTo**：第二段起加 `immediateRender: false`，否则构建时就把初值写死，乱序 seek 得到错帧（vv-runtime 的幕宿主淡入淡出即此写法）。
3. **不读墙钟、不随机**：禁 `Date`、`Math.random`、`setTimeout`、`requestAnimationFrame`、CSS `animation` 与 `transition`。需要伪随机时用固定种子的序列写死在场景里。
4. **不碰媒体与显隐**：不 `play` / `pause` / 改 `currentTime`，不按时间在脚本里显示或隐藏元素；时间窗归 hf_compile 写的 `data-*` 属性与 HyperFrames。
5. **不写秒数**：所有时点经 `w` / `at` / `dur` 取；手写 `3.2` 在改稿重配后必然错位。
6. **不拉网络资源**：字体、脚本、图片全部放在 `video/` 内，CDN 链接会让渲染依赖网络且不可复现。
7. **不手改 `index.html`**：它是派生物，下一次 render 就被覆盖；改画面改子合成，改时间改 narration 后重配。

## 四、字体与渲染平台

HyperFrames 渲染时会把常见系统族名（PingFang SC 等）换成 Noto（审计试跑实测，见 [审计报告](../docs/research/video-engine-dual-audit.md) 第三章），字形会与 Remotion 集不一致。骨架的做法是自有族名加逐字重 `local()` 声明，src 写 PostScript 名：

| 族 | 字重 → PostScript 名 |
|---|---|
| VV Sans | 100 Ultralight、200 Thin、300 Light、400 Regular、500 Medium、600 至 900 Semibold（`PingFangSC-*`） |
| VV Serif | 300 Light、400 Regular、700 Bold、900 Black（`STSongti-SC-*`） |
| VV Mono | 400、500、600、700：先 `SFMono-*`，没装时回落 `Menlo-Regular` / `Menlo-Bold`（SF Mono 不是系统级字体，Remotion 栈同样回落 Menlo） |

审计试跑里 600 字重没生效，原因是只声明了一条不分字重的 `@font-face`；逐字重声明后，B 期验证集的抽帧里 PingFang 400 与 600、宋体 400 与 700 都正确区分。

**只在 macOS 成立**：这些字体只有 macOS 自带。Linux 渲染时 `local()` 全部落空、回落通用族，vv-runtime 会在浏览器控制台报「字体未命中」。owner 已决定 HF 集与 Remotion 集一样只在 macOS 渲染；Linux 渲染需求出现时，再评估 vendor Noto 字体（代价是 HF 集与 Remotion 集字形不同）。

`hyperframes lint` 对每集固定报三类 warning，属已知且接受：

| warning | 为什么接受 |
|---|---|
| `font_face_local_only`（三个族各一条） | 就是上面的 `local()` 决策；换成 `url()` 等于 vendor 字体文件 |
| `nested_structure_needs_subcomposition`（每句字幕一条） | 字幕外层 clip 归 HyperFrames 管显隐，内层盒归 vv-runtime 管字号与淡入；合成一层会让两边抢同一个元素的样式 |
| `timeline_track_too_dense` | 根 `index.html` 每句一条字幕与音频，句数就是元素数；场景已拆成子合成 |

lint 的 error 会让 `pipeline.py render` 停在渲染之前。渲染日志里的 `drawElement blank-frame suspect; re-capturing` 出现在开场近乎纯底色的帧上，是 HyperFrames 的自检重拍，不影响产物，不用追。

## 五、渲染、QA 与版本

**命令**（在工作区内执行；路径变量见 [PIPELINE.md](./PIPELINE.md)「路径变量约定」）：

```bash
export VIBE_VIDEO_FFMPEG=/opt/homebrew/bin/ffmpeg   # 完整 ffmpeg，ffprobe 须同目录
uv run --no-project $T/scripts/pipeline.py --project $P render            # 编译 → lint → 草渲
uv run --no-project $T/scripts/pipeline.py --project $P qa --video out/draft.mp4 --scene P1 --check
uv run --no-project $T/scripts/pipeline.py --project $P qa --video out/draft.mp4 --last-n 6 --check
# 过了 ⑨ 门才往下走：正集、大集要用户看过草渲并同意终渲（见 09-render-qa.md）
uv run --no-project $T/scripts/pipeline.py --project $P render --final
```

- **完整 ffmpeg 是机器前置**：Remotion 内置的裁剪版缺 psnr、afade、alimiter，HyperFrames 的音频混流在它上面失败；HF 集的渲染、抽帧与 [tempo_audio.py](../scripts/tempo_audio.py) 都读 `VIBE_VIDEO_FFMPEG`，未设即大声退出。`pipeline.py doctor` 对 HF 集检查这一项。
- **外联开关由编排器关掉**：render 子进程强制注入 `HYPERFRAMES_NO_TELEMETRY`、`HYPERFRAMES_NO_UPDATE_CHECK`、`HYPERFRAMES_NO_AUTO_INSTALL`、`HYPERFRAMES_SKIP_SKILLS` 四个开关，并把 `HYPERFRAMES_FFMPEG_PATH` / `HYPERFRAMES_FFPROBE_PATH` 指向完整构建。HyperFrames 首次渲染会把 chrome-headless-shell 下载到 `~/.cache/hyperframes/chrome/`，之后离线可用。
- **草渲也是 1080p**：HyperFrames 不做降采样渲染，草渲与终渲只差编码档（草渲 `--quality draft`，终渲默认 looks）。`qa --check` 对 HF 集自动按 `--scale 1.0` 体检，不读 `render.draft_scale`。
- **分幕复检走草渲**：HF 集没有接逐帧 still 渲染，`qa_frames.py --stills-plan` 直接拒绝（它打印的是 `remotion still` 命令）；克隆长跑期间的分幕复检改为先 `render` 草渲（1080p，D 期试点单集 13.9 至 16.4 s），再 `qa --video out/draft.mp4 --scene <幕> --check` 按幕抽帧，判读维度同 [09 分幕复检](./09-render-qa.md#-分幕音画复检终声克隆长跑期间做不要等成片)。
- **只出 zh 版**：HF 骨架没有 i18n 层，`render --lang en` 直接拒绝，`pipeline.py` 读到 `narration.langs` 含 zh 以外的语言时开工前即退出（R3）；双语集按路由协议走 Remotion。
- **可复现**：同一输入两次渲染逐字节相同。D 期试点集《同一份配音，两种引擎》（edge 配音 8 句、3 幕、1430 帧）两次草渲 md5 均为 `9886518beae6df5207ed178717ed96e8`；按幕与 `--last-n 6` 的 `qa --check` 均为 FAIL 0、WARN 0；M4 单机草渲 13.9 至 16.4 s，终渲 17.1 s。
- **钉版**：`hyperframes` 精确钉版，GSAP 钉死一份 vendor 文件；追新与升级规则见 [PIPELINE.md](./PIPELINE.md)「依赖与版本策略」节的 HyperFrames 与 GSAP 条。

**已知局限**：HF 骨架没有 archify 回放层，含 archify 回放的集按 R4 走 Remotion；录制工具本身已按引擎取 ffmpeg（`record_archify_all.py --project $P` 对 HF 集读 `VIBE_VIDEO_FFMPEG`），纯 HF 工作区也能录出 mp4 与末帧，但 HF 场景怎么接这些素材还没测过；HF 场景没有 `tsc` 一类的类型门，静态检查只有 `hyperframes lint` 与 hf_compile 的契约门，场景脚本写错要到渲染或 `hyperframes check` 才暴露。
