# Issue ledger（RSI 回路的登记面）

本仓缺陷与改进的唯一登记处，由 [RSI.md](../../RSI.md) 回路消费。编号 `I-001` 起三位递增——**刻意不用 `ISSUE-` 前缀**：本仓正文里的 ISSUE-162/170/175/188 等全部指向上游 [negentropy 的台账](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md)，本地复用前缀必然混淆；引用上游教训一律写全 URL，不裸写编号。

纪律：

- 头部索引表 + 主体详情双层结构：新条目**同时**追加索引行（表末）与详情块（文件末），索引行与详情块均按 ID 升序，且索引行标题与详情块标题逐字一致；
- 每条详情块以 `<a id="<ID>"></a>` 建锚，标题形如 `## <ID>：<标题>`，锚点 id 与索引行 href 逐字一致（大小写敏感，勿按 slug 习惯小写化）；
- 同一问题只维护一处，复发不新开编号（在原条目追加带日期的复盘点），并同步更新索引行；
- 条目字段六段式：表因 / 根因 / 定性 / 处理方式 / 后续防范 / 同类问题影响（可选）；
- 索引行五列：ID、标题、完成状态（✅ 已完成 / 🔄 进行中 / ⏸ 暂不处理——登记未处理默认 ⏸）、完成时间（`YYYY-MM-DD`，未完成置 `—`）、详情锚点（`[详情](#<ID>)`）；PR 回填处理结果时同步状态与完成时间；
- 登记本身不等于启动处理——处理走 RSI 回路（另起子代理 + 统一 G0–G4 门禁 + PR）。

> 编号注：I-067 已并入 I-066（见 I-068 条目内编号注），不占号、编号不回填。

## 索引

| ID | 标题 | 状态 | 完成时间 | 详情 |
| :--- | :--- | :--- | :--- | :--- |
| I-001 | Skill 缺陷与改进无处留存，经验随会话蒸发 | ✅ 已完成 | 2026-09-23 | [详情](#I-001) |
| I-002 | 帧率门读错字段：CDP 档 measured_fps 恒 25，退化门与素材完整门双双失明 | ✅ 已完成 | 2026-09-23 | [详情](#I-002) |
| I-003 | 动效画面建模经验无沉淀通道，且沉淀面无体量约束 | ✅ 已完成 | 2026-09-24 | [详情](#I-003) |
| I-004 | 全链路单语言单槽位，无法产出英文版视频 | ✅ 已完成 | 2026-09-24 | [详情](#I-004) |
| I-005 | scaffold 结尾提示仍写 `pnpm install --ignore-workspace`，与 ISSUE-175 后的既定结论相悖 | ✅ 已完成 | 2026-09-24 | [详情](#I-005) |
| I-006 | 覆盖门 WARN 的修复指引指向不存在的 scripts/archify_types.py | ✅ 已完成 | 2026-09-24 | [详情](#I-006) |
| I-007 | 画面文字逐字复述口播，与烧录字幕叠成上下两层相同文字 | ✅ 已完成 | 2026-09-24 | [详情](#I-007) |
| I-008 | Skill 不合 Agent Skills 规范：frontmatter 被官方校验器拒收，路由壳缺渐进披露与条件加载，速查门列漂移 | ✅ 已完成 | 2026-09-25 | [详情](#I-008) |
| I-009 | 按 2.0.0 全新维护：移除全部历史兼容面（软链 ABI / 旧哨兵 / 旧 env 与缓存回退 / skeleton 历史登记 / 阶段编号错位） | ✅ 已完成 | 2026-09-25 | [详情](#I-009) |
| I-010 | 骨架合法偏离登记面在 skill 侧，工作区无登记入口 | ✅ 已完成 | 2026-09-25 | [详情](#I-010) |
| I-011 | 默认配音「朗读感」：合成结构而非情绪强度 | ✅ 已完成 | 2026-09-26 | [详情](#I-011) |
| I-012 | 文档谎报上游情感混合行为：向量在场时音频被整个丢弃 | ✅ 已完成 | 2026-09-26 | [详情](#I-012) |
| I-013 | 流水线缺「写顺」环节：AI 稿件语义与段落断断续续、不按人的阅读习惯组织 | ✅ 已完成 | 2026-09-26 | [详情](#I-013) |
| I-014 | 多音字候选报告非门且无语义消歧：高危读音零拦截直到终渲才靠人耳发现 | ✅ 已完成 | 2026-09-28 | [详情](#I-014) |
| I-015 | ④B 易懂性检查全是句级局部判据：解释存在≠解释到达时观众还在线 | ✅ 已完成 | 2026-09-28 | [详情](#I-015) |
| I-016 | 依赖版本策略缺位与渲染引擎/CAD 资产选型悬置 | ✅ 已完成 | 2026-09-27 | [详情](#I-016) |
| I-017 | IndexTTS 长跑可把统一内存拉爆致系统卡顿：MPS 水位线缺位 | ✅ 已完成 | 2026-09-29 | [详情](#I-017) |
| I-018 | archify 建图产物三重静默缺陷，录制前置校验缺位 | ✅ 已完成 | 2026-09-30 | [详情](#I-018) |
| I-019 | @remotion/lottie 在 headless ANGLE 渲染确定性挂死，边界无文档 | ✅ 已完成 | 2026-09-30 | [详情](#I-019) |
| I-020 | 场景渲染内容为空无门可拦：108 秒纯黑+字幕段靠人工事故后发现 | ✅ 已完成 | 2026-09-30 | [详情](#I-020) |
| I-021 | chars_per_min 默认值不区分 tts.style，story 档首轮必超窗返工 | ✅ 已完成 | 2026-09-30 | [详情](#I-021) |
| I-022 | TTS 长跑自愈缺官方载体：服务掉线/客户端依赖缺失/退出码误读三坑无脚本兜底 | ✅ 已完成 | 2026-09-30 | [详情](#I-022) |
| I-023 | 覆盖门只认单参 dur 拼写，FAIL 文案未给合规扩窗改法——空窗回填用了门读不到的写法且登记口径失效 | ✅ 已完成 | 2026-09-30 | [详情](#I-023) |
| I-024 | zh 字幕单行宽度无门：超限句横向溢出画布只靠稿风纪律 | ✅ 已完成 | 2026-09-30 | [详情](#I-024) |
| I-025 | 台本 [say] 与正文逐字相同时零告警：no-op 表演标点静默攒批 | ✅ 已完成 | 2026-09-30 | [详情](#I-025) |
| I-026 | 选色判据缺「色相距离」维度与未登记色盲区：撞值门全绿仍可同色相撞车 | ✅ 已完成 | 2026-09-30 | [详情](#I-026) |
| I-027 | 派生产物确定性无门：提交的 narration.json 可相对钉定生成器陈旧 | ⏸ 暂不处理 | — | [详情](#I-027) |
| I-028 | 冻结件整组同步积压六项：单改一集即破 skeleton 字节契约 | ⏸ 暂不处理 | — | [详情](#I-028) |
| I-029 | 草渲半分辨率下「帧指纹相同」WARN 可假阳：冻帧误报无像素级复核通道 | ⏸ 暂不处理 | — | [详情](#I-029) |
| I-030 | guided-learn 精读产物无输入形态：上游《精读与通俗拆解》无法作为一等信源，Stage ① 被迫重复精读 | ✅ 已完成 | 2026-09-30 | [详情](#I-030) |
| I-031 | 录制器异常路径泄漏整套系统 Chrome：browser.close 是顺序语句非结构保证，全仓无浏览器纪律成文 | ✅ 已完成 | 2026-09-30 | [详情](#I-031) |
| I-032 | C 型信源（guided-learn）止步于 Stage ① 取证：类比规则与 GL 四硬律冲突，缺跨模态过程具象化与被动线性收看门禁 | ✅ 已完成 | 2026-09-30 | [详情](#I-032) |
| I-033 | 批量录制 67 图冷启动 67 次 Chrome、可见自动化孤儿进程漏检且无 doctor/Stage ⑩ 终扫闭环 | ✅ 已完成 | 2026-09-30 | [详情](#I-033) |
| I-034 | 配音默认档为 IndexTTS 克隆：制作期被小时级长跑阻塞，评审后重配/多语言追配无显式轨道，升档中间态预算门假红 | ✅ 已完成 | 2026-10-02 | [详情](#I-034) |
| I-035 | tts_resume 默认 server argv 缺 --use-qwen-emo：story 档（skill 默认配音档）MPS 泄漏自愈后必败 | ✅ 已完成 | 2026-10-02 | [详情](#I-035) |
| I-036 | --mps-high-ratio env 兜底对「服务端缺省已设限」不生效：水位线开关两层打架 | ✅ 已完成 | 2026-10-02 | [详情](#I-036) |
| I-037 | 覆盖门 cue 形态对 prettier 默认格式化零容错：多行/`{ ` 空格即解析失败 | ✅ 已完成 | 2026-10-02 | [详情](#I-037) |
| I-038 | archify 3.0 产物与录制器断层：无官方支持路径，使用侧兼容层方案未文档化 | ⏸ 暂不处理 | — | [详情](#I-038) |
| I-039 | 视频开篇缺乏强留存钩子范式与人机协同决策：首句易平淡、缺「这是 XXX」模式、与核心主干易脱节 | ✅ 已完成 | 2026-10-02 | [详情](#I-039) |
| I-040 | IndexTTS 启用缺人为触发硬闸：.engine 护栏是变化检测器不是授权门，首次启用与同签名重跑均可无授权实跑 | ✅ 已完成 | 2026-10-04 | [详情](#I-040) |
| I-041 | 分镜缺少逐镜视觉锁定与过渡边界验收契约 | ✅ 已完成 | 2026-10-05 | [详情](#I-041) |
| I-042 | SVG Visual Renderer 缺少统一的 frame-to-geometry 原语 | ✅ 已完成 | 2026-10-05 | [详情](#I-042) |
| I-043 | 场景 TSX 中带引号的 `'theme.xxx'` 死字符串零门覆盖 | ✅ 已完成 | 2026-10-06 | [详情](#I-043) |
| I-044 | tts.duration_factor 无配置通道：可执行参数只活在散文里，「唯一来源」承诺对它失效 | ✅ 已完成 | 2026-10-06 | [详情](#I-044) |
| I-045 | tts_bench.check_env 恒 return True，「环境硬门」名存实亡 | ⏸ 暂不处理 | — | [详情](#I-045) |
| I-046 | test_config 机制常数期望值未感知 story 分档默认（集成模式预存红） | ⏸ 暂不处理 | — | [详情](#I-046) |
| I-047 | 「终渲=Edge」配音档位未显式声明：规格措辞构成「终渲≈终声≈IndexTTS」滑动面 | ✅ 已完成 | 2026-10-06 | [详情](#I-047) |
| I-048 | 镜头语言·节奏·动画原则等导演知识全仓零覆盖：视频专业表达缺理论坐标系 | ✅ 已完成 | 2026-10-08 | [详情](#I-048) |
| I-049 | 字幕单行约束未规定长句切换，内容门与渲染层之间存在语义断层 | ✅ 已完成 | 2026-10-08 | [详情](#I-049) |
| I-050 | check_series 规则1 只扫 narration.md，组件口播字面量（NARRATION/SUBS）是顺序词执法盲区 | ✅ 已完成 | 2026-10-08 | [详情](#I-050) |
| I-051 | 系列片头资产契约零覆盖：独立音轨/T 表方法论/改稿五同步无 SSOT 落册 | ✅ 已完成 | 2026-10-08 | [详情](#I-051) |
| I-052 | 共享冻结件修复的波及面对账无机制：重渲待办与交付验收线全靠人记 | ⏸ 暂不处理 | — | [详情](#I-052) |
| I-053 | 交付登记数字无机器对账：时长/锚定率/块数/归档计数散文手写即漂移 | ⏸ 暂不处理 | — | [详情](#I-053) |
| I-054 | 渲染产物完整性预检缺失：损坏 mp4 让整轮抽帧 QA 输出伪信号 | ⏸ 暂不处理 | — | [详情](#I-054) |
| I-055 | useCurrentFrame 语境随宿主搬迁漂移：窗口类 hooks 内联搬运即语境错位 | ⏸ 暂不处理 | — | [详情](#I-055) |
| I-056 | archify 录制帧率门只 WARN 不拦：capture_fps 低于下限可静默入成片 | ⏸ 暂不处理 | — | [详情](#I-056) |
| I-057 | 规则7 AUDIENCE_GLOBS 不含 components/：组件内观众可见口播串不受站点标识执法 | ⏸ 暂不处理 | — | [详情](#I-057) |
| I-058 | check_series 模块 docstring 计数漂移：「六条规则」实际列 8 条 | ⏸ 暂不处理 | — | [详情](#I-058) |
| I-059 | RSI 协议上收至统一仓库 ThreeFish-AI/rsi | ✅ 已完成 | 2026-10-11 | [详情](#I-059) |
| I-060 | B 型纯代码仓库无结构输入：建模/编导缺结构原料，UA 评估融入 | ✅ 已完成 | 2026-10-13 | [详情](#I-060) |
| I-061 | check_archify 对损坏 sidecar JSON 裸 traceback：门脚本读路径无容错 | ⏸ 暂不处理 | — | [详情](#I-061) |
| I-062 | parse_annotation 以「章」单字切分图名：图名含「章」字即静默截断丢字 | ⏸ 暂不处理 | — | [详情](#I-062) |
| I-063 | cmd_tts 不透传 tts.server：doctor 健康检查地址与合成地址可分叉 | ⏸ 暂不处理 | — | [详情](#I-063) |
| I-064 | capture_fps 回退用 or 链把 0.0 当缺失：与录制器 is-None 语义分叉 | ⏸ 暂不处理 | — | [详情](#I-064) |
| I-065 | 配音机制上收独立 Skill dub：本仓 tts.py 内联副本改为委托 | ✅ 已完成 | 2026-10-13 | [详情](#I-065) |
| I-066 | 上游配音仓更名 dub → vibe-tts：本仓委托层命名契约同步迁移 | ✅ 已完成 | 2026-10-13 | [详情](#I-066) |
| I-068 | Opus 5.5 视频生态五仓评估：概念借鉴存证与引入形态裁决 | ✅ 已完成 | 2026-10-14 | [详情](#I-068) |
| I-069 | 反模式表节标题条目计数无机器执法：表行增删后计数漂移只靠评审人眼 | ✅ 已完成 | 2026-10-14 | [详情](#I-069) |
| I-070 | 评估类条目「待信号/路线图须在规格层铺运行时指针」纪律化 | ✅ 已完成 | 2026-10-14 | [详情](#I-070) |
| I-071 | Anatomy skill 精读与机制映射评估：外部借鉴四步协议回执、净增量收敛于规模成本门控行为学 | ✅ 已完成 | 2026-10-15 | [详情](#I-071) |
| I-072 | 类比条款三型对齐：零类比出口升三型通用 + A-14 悬空指针改指实存节 + 硬律计数副本漂移 | ✅ 已完成 | 2026-10-16 | [详情](#I-072) |
| I-073 | 主题门表面绑定色误报：--check-theme 全量扫描把 paper*/terminal* 槽按「概念色 on bg」判 FAIL | ✅ 已完成 | 2026-10-16 | [详情](#I-073) |
| I-074 | 媒体面派生链与改稿再生纪律成文——图示真源链、指纹清单禁手改与 TTS 降级出路 | ✅ 已完成 | 2026-10-16 | [详情](#I-074) |
| I-075 | 主题门论据句文档债：I-073 豁免落地后 references/08 读色契约仍称「遍历全部色 token」 | ✅ 已完成 | 2026-10-16 | [详情](#I-075) |
| I-076 | 改图重录指引与齐备跳过行为自相矛盾——「产物已齐」判定不感知内容漂移，缺省静默跳过致 draft 假绿 | ✅ 已完成 | 2026-10-18 | [详情](#I-076) |
| I-078 | 归属句模板与示例文本仍示范上游已整改的「拆过/失效形态」旧句式 | ✅ 已完成 | 2026-10-22 | [详情](#I-078) |
| I-079 | 版本号放弃 semver major 口径：历史 1.0.0/2.0.0 与未发版预埋的 3.0.0 整体归一为 0.0.x patch 递增 | ✅ 已完成 | 2026-10-22 | [详情](#I-079) |
| I-080 | 规则 7 观众层无署源豁免：用户审批的「首尾署源」设计与全量匿名门正面冲突 | ✅ 已完成 | 2026-10-29 | [详情](#I-080) |
| I-081 | episodes 系列子文件夹布局扫描盲区：check_series/verify_skeleton 单层假设致嵌套集零扫描与指纹误报 | ✅ 已完成 | 2026-10-31 | [详情](#I-081) |
| I-082 | episodes 嵌套布局在制片工具与分发模板的残余单层假设（record_archify 定位器、gitignore/README 模板） | ✅ 已完成 | 2026-11-02 | [详情](#I-082) |
| I-083 | scaffold 建集 -video 后缀硬校验与已废除的集目录命名约定冲突——按现行约定新建集被拒 | ✅ 已完成 | 2026-10-31 | [详情](#I-083) |
| I-084 | 文档死链两处——B 型「首次实践」外链宿主文件已随上游换代删除（master 404）+ I-009 详情内 I-010 旧 slug 锚点失配 | ✅ 已完成 | 2026-11-02 | [详情](#I-084) |
| I-085 | qa_frames 冻帧指纹对「装置静持+仅字幕在换」形态系统性误报 | ✅ 已完成 | 2026-11-02 | [详情](#I-085) |
| I-086 | accents 可达性门执法点滞后于建档，登记层零预检 | ✅ 已完成 | 2026-11-02 | [详情](#I-086) |
| I-087 | tts_resume 报错路径无透传用法提示，参数面与 pipeline.py tts 不一致 | ✅ 已完成 | 2026-11-02 | [详情](#I-087) |
| I-088 | I-085 合并后冻帧 WARN 执法面收窄，beat 错位形态降 INFO 免追漏检 | ✅ 已完成 | 2026-11-02 | [详情](#I-088) |
| I-089 | check_series 规则 5 死链判据补盲：裸相对链接（仅 .md）+ git 感知留盘假绿 WARN | ✅ 已完成 | 2026-11-03 | [详情](#I-089) |
| I-090 | 孤儿发现遇同名系列组目录不下钻：_orphan_dirs 与 verify_skeleton 判型先行 | ✅ 已完成 | 2026-11-03 | [详情](#I-090) |
| I-091 | source-archive 测试 glob 单层假绿：双档枚举 + 零归档显式 skip + 离线回归钉 | ✅ 已完成 | 2026-11-03 | [详情](#I-091) |
| I-092 | tts-store 键与集目录改名迁移指引缺位：改名后旧 take 孤立且注释过度承诺 | ✅ 已完成 | 2026-11-03 | [详情](#I-092) |
| I-093 | 核心目标重审与可评测改进调研存证：阈值依据、实测基线、缺口映射与评测设计入仓 | ✅ 已完成 | 2026-11-27 | [详情](#I-093) |
| I-094 | 规格事实订正：经验规则、未实现能力与混排口径各归其位 | ✅ 已完成 | 2026-11-27 | [详情](#I-094) |
| I-095 | 成文规格的依据分层与事实表述订正 | ✅ 已完成 | 2026-11-27 | [详情](#I-095) |
| I-096 | 音画落点口径拆成三个量：「画面先行 0–0.5s」不再与 BT.1359 毫秒阈并写 | ✅ 已完成 | 2026-11-27 | [详情](#I-096) |
| I-097 | RSI.md 不变量索引回填执法测试指针并补统一分级指针 | ✅ 已完成 | 2026-11-27 | [详情](#I-097) |
| I-098 | ④⑤ 质量门的评测量具：记分口径、Fixture、schema 与预登记模板 | ✅ 已完成 | 2026-12-01 | [详情](#I-098) |
| I-099 | RSI.md 执法指针里的测试名加存在性护栏 | ✅ 已完成 | 2026-11-29 | [详情](#I-099) |
| I-100 | 新增时序常数内联扫描测试，钉住第九节第 5 条 | ✅ 已完成 | 2026-11-28 | [详情](#I-100) |
| I-101 | 「落定同步带」补可核对的达标带口径与字数比例定锚 | ✅ 已完成 | 2026-11-30 | [详情](#I-101) |
| I-102 | 研究文档 13 CPS 来源口径与规格统一 | ✅ 已完成 | 2026-11-30 | [详情](#I-102) |
| I-104 | 两份手抄时序常数字典与夹具绑定，补上小于取整余量的漂移漏报 | ✅ 已完成 | 2026-12-01 | [详情](#I-104) |
| I-105 | 时序常数扫描加扫等于模板 int 默认值的 int 字面量 | ✅ 已完成 | 2026-11-29 | [详情](#I-105) |
| I-106 | RSI.md 第九节第 5 条时序 SSOT 挂执法指针 | ✅ 已完成 | 2026-11-29 | [详情](#I-106) |
| I-107 | 旧编号扫描门的目录跳过判定改用相对 skill 根的分量，加非空转自证 | ✅ 已完成 | 2026-11-30 | [详情](#I-107) |
| I-109 | 研究文档新增本批实测效果一节 | ✅ 已完成 | 2026-11-30 | [详情](#I-109) |
| I-115 | 评测量具记分节写死四项计数口径与植入查全率的分母，PROTOCOL 的参数复述改成指针 | ✅ 已完成 | 2026-12-02 | [详情](#I-115) |
| I-116 | MoneyPrinterTurbo 精读机制映射评估：需引入的机制为零，净增量收敛于六处仓内执法残差的登记与两处事实订正 | ✅ 已完成 | 2026-12-02 | [详情](#I-116) |
| I-118 | 逐字稿近失句行被 build 静默丢弃：写法差一点就整句消失，build 仍退出 0 | ✅ 已完成 | 2026-12-05 | [详情](#I-118) |
| I-119 | check_archify 的 rate 预演对求和扩窗 cue 按首段句窗算倍率：显式 stretch 误拦，hold 冻结漏报 | ✅ 已完成 | 2026-12-05 | [详情](#I-119) |
| I-120 | edge 配音重写中断留下半截 mp3 而 .sha 仍匹配：续跑判成缓存命中，不再合成 | ✅ 已完成 | 2026-12-04 | [详情](#I-120) |
| I-121 | 分幕复检排期器只读收尾才写的 manifest：克隆长跑中途按上一版时长出帧 | ✅ 已完成 | 2026-12-05 | [详情](#I-121) |
| I-122 | pipeline tts 的 pre-TTS 前置门带着句 id 集校验：改稿增删一句后，重跑 tts 被自己拦下 | ✅ 已完成 | 2026-12-04 | [详情](#I-122) |
| I-123 | 信源台账 sync 对 HTTP 空体照常登记并打 ✅：之后同 URL 被幂等跳过，不再重抓 | ✅ 已完成 | 2026-12-05 | [详情](#I-123) |
| I-124 | 04 规格没有写死「可回溯但丢了前提的句子」的判级，约四分之一的执行者放行 | ✅ 已完成 | 2026-12-05 | [详情](#I-124) |
| I-125 | 量具记分口径还有四处残余歧义：策划案行怎么计数、混合行的「行」、④B 点名的判据、幕级 type 的类名 | ✅ 已完成 | 2026-12-05 | [详情](#I-125) |
| I-126 | tts 入口拦下过期的 narration.json，status 与 tts 共用同一 mtime 判据 | ✅ 已完成 | 2026-12-03 | [详情](#I-126) |
| I-127 | story 块切分完整性验收与串句块的处置成文 | ✅ 已完成 | 2026-12-03 | [详情](#I-127) |
| I-128 | 定锚补「句首」与「句长」的取值来源 | ✅ 已完成 | 2026-12-03 | [详情](#I-128) |
| I-129 | 需登录的信源降级路径成文，verify FAIL 0 的覆盖面写明 | ✅ 已完成 | 2026-12-03 | [详情](#I-129) |
| I-130 | deliver 归档带出 captions 字幕三件套 | ✅ 已完成 | 2026-12-03 | [详情](#I-130) |
| I-131 | 量具 V2 的答案键把 p2-05 列为干净句，三名独立裁定员判它部分支持 | ✅ 已完成 | 2026-12-05 | [详情](#I-131) |
| I-133 | 07 完成门补上 story 档块切分完整性验收的指针 | ✅ 已完成 | 2026-12-04 | [详情](#I-133) |
| I-134 | 串句块处置补 alpha= 一并照抄 | ✅ 已完成 | 2026-12-04 | [详情](#I-134) |
| I-135 | 「定锚取值」的阈值数值落点写明辖域 | ✅ 已完成 | 2026-12-04 | [详情](#I-135) |
| I-136 | 「定锚」的「整体偏早」收窄为中位读数并补逐句偏差方向 | ✅ 已完成 | 2026-12-04 | [详情](#I-136) |
| I-137 | 两条无条件禁令补「无条件全局规则」声明 | ✅ 已完成 | 2026-12-04 | [详情](#I-137) |
| I-138 | verify FAIL 0 的覆盖面说明补到 C 型验收与多章验收追加条 | ✅ 已完成 | 2026-12-04 | [详情](#I-138) |
| I-139 | README 前置依赖表补 gh 行 | ✅ 已完成 | 2026-12-04 | [详情](#I-139) |
| I-140 | 需登录的信源小节补上 PR 行内评论端点 | ✅ 已完成 | 2026-12-04 | [详情](#I-140) |
| I-141 | CHANGELOG Added 节 I-069 挪到 I-066 之前 | ✅ 已完成 | 2026-12-04 | [详情](#I-141) |
| I-143 | 词级落点核对工具收编（whisper 词级时间戳核对场景 r 值落点） | ✅ 已完成 | 2026-12-04 | [详情](#I-143) |
| I-144 | 后期提速链收编：atempo 整体提速 tempo_audio 入仓与 tts 恢复 raw 提示 | ✅ 已完成 | 2026-12-04 | [详情](#I-144) |
| I-145 | ④ Fixture 答案键没有「期望 ANALOGY」槽位，比喻句的正确判级只能记成漏检或误报 | 🔄 进行中 | — | [详情](#I-145) |
| I-146 | 视频引擎双引擎审计：两条触发器均未触发，推荐 Remotion 默认、HyperFrames 按系列 opt-in | 🔄 进行中 | — | [详情](#I-146) |
| I-147 | 两处该停给用户看的地方没人拦，改由脚本拦：文案没点头不配音，草渲没点头不终渲 | 🔄 进行中 | — | [详情](#I-147) |
| I-148 | 没写画面要先找信源里的原理图、看懂后重做成动图 | 🔄 进行中 | — | [详情](#I-148) |
| I-149 | 05 缺两条用词检查：不用生造词、黑话和方言，一样东西全片一个叫法 | 🔄 进行中 | — | [详情](#I-149) |
| I-150 | 视频骨架的锁文件带着 1 条严重、5 条高危漏洞，新建的每一集都装上 | 🔄 进行中 | — | [详情](#I-150) |
| I-151 | 提速脚本遇到坏 mp3 抛 20 多行 traceback，看不出是哪一句 | 🔄 进行中 | — | [详情](#I-151) |
| I-152 | 提速脚本六处行为没有测试盯着，改坏了没人知道 | 🔄 进行中 | — | [详情](#I-152) |
| I-153 | ④ 查术语密度要先有分镜，可分镜到 ⑥ 才写 | 🔄 进行中 | — | [详情](#I-153) |
| I-154 | 策划案的生产管线图只认 Mermaid，给用户看的文件里只剩一段源码 | 🔄 进行中 | — | [详情](#I-154) |
| I-155 | 新建的集挪进系列子文件夹，README 就多一条死链 | 🔄 进行中 | — | [详情](#I-155) |
| I-156 | 骨架的 Remotion 停在 4.0.529，最新已是 4.0.552 | 🔄 进行中 | — | [详情](#I-156) |
| I-157 | 老工作区里新建的集，配音和成片会露给 git | 🔄 进行中 | — | [详情](#I-157) |
| I-158 | 单行字幕快占满一行时会折成两行 | 🔄 进行中 | — | [详情](#I-158) |
| I-159 | 英文版的漏译扫描把翻好的锚词也报出来 | 🔄 进行中 | — | [详情](#I-159) |
| I-160 | 双语集不写 --lang，配音、渲染、交付直接报错 | 🔄 进行中 | — | [详情](#I-160) |
| I-161 | 骨架门和系列门没法只查一集 | 🔄 进行中 | — | [详情](#I-161) |
| I-162 | 规则 5 把指向目录的链接都报成未入库 | 🔄 进行中 | — | [详情](#I-162) |
| I-163 | qa 一帧没抽到，也报 FAIL 0 全过 | 🔄 进行中 | — | [详情](#I-163) |

---

<a id="I-001"></a>
## I-001：Skill 缺陷与改进无处留存，经验随会话蒸发

**表因**：制片过程中（Agent 或用户）发现的本 Skill 缺陷与流程/制度/方法改进项，没有结构化留存处——README 只提供「开 Issue」一条人工渠道，AI Agent 的发现与改进经验随会话结束消失，同类问题跨会话反复踩坑。

**根因**：自 negentropy `apps/negentropy-influence/pipeline/` 抽取为独立技能时，带走了九阶段流水线，未带走 issue 台账与改进回流协议（上游 ISSUE 台账留在原仓）。

**定性**：非阻断改进（机制缺口，不卡单次制片，但侵蚀长期演化能力）。

**处理方式**：落地 RSI 钩子——根级 RSI.md 协议（触发分流、台账、子代理协议、四道门、两种模式、PR 规范、失败出路、降级路径、不变量保护清单）+ 本台账 + SKILL.md 挂点（自改进回路短节、关键不变量 1 条、尾部指针）+ skills/09 交付件清单复查项 + test_docs_paths 受检面扩至 RSI.md。

**后续防范**：发现即登记，禁止「顺手改」；制片中 `$T` 机制文件对主代理只读（例外：登记台账本身），机制改动一律另起子代理过门；非阻断改进默认排队，防「顺手重构」借道 RSI。

**同类问题影响**：上游 negentropy 的 ISSUE-161/164/168/170/188 等历史教训此前只能以 URL 外链引用、无法在本仓续写——本台账启用后，本仓新教训有了本地归宿（上游教训仍写全 URL 引用，不迁移）。

<a id="I-002"></a>
## I-002：帧率门读错字段：CDP 档 measured_fps 恒 25，退化门与素材完整门双双失明

**表因**：PR #9 评审（2026-09-23）发现，`record_archify_all.py` 新增的「帧率相对退化 >10% 点名补录」与 `check_archify.py` 素材完整门（`min_fps` 18）都按 sidecar 的 `measured_fps` 判定——在 chapter 默认的 `--capture cdp` 档下两道门永不触发；同批文档（skills/09 换机 runbook）却写的是 `capture_fps`，代码、文档、录制器三处口径分叉。

**根因**：CDP 档产物是「槽位补帧 + `-framerate 25` 合成」的 **CFR 25fps**，对输出文件实测的 `measured_fps` 按构造恒≈25；真实采集帧率只记录在逐章 `capture_fps`。录制器自身按 `eff = capture_fps or measured_fps` 判低帧率（record_archify.py 章节 sidecar 构造处），下游门从旧 playwright 档（VFR，measured 即真值）沿用了字段名，没随采集档切换而换口径；且 `test_record_archify_all.py` 以 `importorskip("playwright")` 守门，默认依赖集下整文件被跳过，新增逻辑从未被执行。

**定性**：阻断级缺陷（门形同虚设：降质素材绿着门进片，trimBefore 掐点整体漂移）。

**处理方式**：两处统一为与录制器 `eff` 同构的逐章口径（`capture_fps` 优先、回退 `measured_fps`）——`record_archify_all.chapter_fps()` / `fps_degraded()` 抽为纯函数并补用例；`check_archify` ③ 改逐章取 min，新增 `tests/test_check_archify.py`（含 CFR 伪装用例：measured 25 / capture 12 → WARN）。同 PR 一并修正：lead_sec 全 0 门由全局判改按图判（增量重录形态漏报）、`tts_server` 的 `empty_cache` 移入 `finally`（失败路径同样归还缓存）。

**后续防范**：凡读 fps 的门一律消费「有效采集帧率」而非输出文件帧率；新增门必须附一条「在默认档真实形态下会红」的用例（CFR 伪装型输入）；受 `importorskip` 守门的测试文件，改动其被测模块时须带齐依赖（`--with playwright` + `TO_VIDEO_WORKSPACE` 哨兵）显式跑一次。

**同类问题影响**：`archify_lead.py` 以 `measured_fps` 做帧号→时间换算，CDP 档下恰好正确（输出即 CFR 25），playwright 档（VFR）仅近似——若后续改采集档或输出帧率，须同步复核该换算。

<a id="I-003"></a>
## I-003：动效画面建模经验无沉淀通道，且沉淀面无体量约束

**表因**：制片中被用户或主 Agent 认可/否决的建模方法（概念 → 画面/母题/构图/动效强度的映射，如「恒定视觉锚」「以静写闷」）只能以散文偶然埋进 skills/06 母题表、skills/08 缺陷表等规格正文——跨集可复用却无结构化入口、无认可强度记录、无淘汰机制；若放任逐集追加，规格正文会单调膨胀（skills/06 已约 6150 字，为全仓最大），新经验被埋进中段（context rot / lost in the middle）。

**根因**：I-001 落地的回路只分流「Skill 自身缺陷 / 流程制度改进」两类，未覆盖「内容创作经验」这一第三类信号；且全仓没有任何文档体量执法先例，经验沉淀面天然无界。

**定性**：非阻断改进（不卡单次制片，但创作经验随会话蒸发、跨集重复试错）。

**处理方式**：RSI 增「建模经验分支」——新增有界经验库 [pipeline/MODELING-PLAYBOOK.md](../../references/MODELING-PLAYBOOK.md)（条目化、权重生命周期、候选区攒批策展）+ 规则唯一实现 `pipeline/scripts/check_playbook.py`（3000 字硬上限、2700 触发压缩、压至 2250，滞回）+ RSI.md 策展协议与六级压缩阶梯 + 不变量第 15 条 + 02/05/06/08/09 消费指针 + test_modeling_playbook 执法；设计依据见 [docs/research/modeling-experience-distillation.md](../research/modeling-experience-distillation.md)。PR：[#12](https://github.com/ThreeFish-AI/to-video/pull/12)（commit `53ea0d9` 机制与测试、`56163ae` 研究文档与回路图）。

**后续防范**：经验只从显式信号入库（用户认可/否决、复用后的返工），主 Agent 自评为弱信号（w=1）、不得单独晋升定式；超限只许按阶梯逐级压缩，禁止整文件重写（ACE context collapse）与「把条目搬进规格正文腾预算」（转移熵而非减熵）。

**同类问题影响**：PRON-GLOSSARY 是同构的跨集沉淀台账，目前体量小（约 530 字）未设上限；若其增长到数千字量级，可复用本机制的计数器与压缩阶梯。

<a id="I-004"></a>
## I-004：全链路单语言单槽位，无法产出英文版视频

**表因**：用户提出双语需求（2026-09-24）：逐字稿、字幕、配音等制作过程支持中英双模式，可同时产出两版或择一。现状全链路每类产物只有一个路径槽位（`narration.json` / `audio/{id}.mp3` / `captions.srt` / `final.mp4`），且多处硬编码中文假设：`check_script.py` 整句无汉字即 FAIL、预算门按 280 字/分计 `len(text)`、`captions.py`/`Subtitle.tsx` 只剥 `。`、edge 音色硬编码 `zh-CN-YunxiNeural`、IndexTTS `lang` 恒 `ZH`。

**根因**：管线抽取自纯中文制作实践，语言从未作为独立维度建模——既无语言注册表（tts_code/音色/长度单位/路径后缀的唯一事实源），也无分集级语言声明与运行期选择；Remotion frozen 骨架（Root/NarrationAudio/Subtitle/ChapterProgress）静态锚定 `audio/manifest.json` 与 `chapters.json` 中文标题。

**定性**：非阻断改进（能力缺口，不卡既有制片）。

**处理方式**：双语渲染改造（分支 ThreeFish-AI/palembang-v1，PR 见回填）——新增 `pipeline/scripts/langs.py` 语言注册表（机制）+ `pipeline.toml` 新键 `narration.langs` / `narration.words_per_min` / `[narration.en]` / `[tts.en]`（策略）+ `pipeline.py --lang`（执行）；英文稿 `narration.en.md` 与主稿句 id 1:1 对齐 + 基线锁 `narration.en.lock.json`；配音/字幕/渲染/交付按语言加后缀槽位（`audio/en/`、`captions.en.*`、`*.en.mp4`）；Remotion 经 `--props {"lang"}` + `i18n.tsx` context 切换；骨架分代引入 `[[generation]]` 旧代指纹原子登记（替代逐集 drift）。zh 全产物字节不变为硬约束。

**后续防范**：语言相关常数（音色/语速/长度单位/路径后缀）一律进 `langs.py` 或 `config.SCHEMA`，禁止在消费者内联；tts.py 受 paths.py 导入边界约束不得 import 同目录模块，其内联镜像表由一致性测试钉住；新增门遵循「先探针后成门」（英文读法陷阱须有 TextNormalizer 实测证据）。评审回归（2026-09-24）六条经验：① 失鲜锁不得「重建即刷新」——缺省 `build` 先 zh 后 en 会在 check 前抹掉信号，锁合并取 gettext fuzzy 语义（译句未动则主稿基线不前移，`--accept` 显式确认）；② 逐语言覆写值复用基础层同一校验（`config._is_window`），否则坏窗口只降级为跳门 WARN；③ status/doctor 这类容忍配置 FAIL 的诊断路径，对声明值须先滤非法项再派生路径；④ 分代原子性判定须把 `[[drift]]` 放行的旧文件计入组，否则半同步对 drift 集隐身；⑤ 跨引擎通用的一致性校验须在参数解析处统一执法，不得只挂在某个引擎分支的护栏里（`tts.py` 的 `--lang` / `--narration-lang` 冲突此前仅 edge 拦截，indextts 会以 ZH 归一化合成英文稿）；⑥ 从多个输入推断同一维度时，每个输入都须参与推断并互校（qa `--compare` 两路径曾被忽略，en 对拍静默取 zh 时间轴）。

**同类问题影响**：`tts_progress.py` 秒/字基线与 `tts.py` `--plan` 4.2 s/句均为 zh 标定，en 侧只报不判（首集英文实测后校准）；series.json 标题仅 zh，`check_series` 他集标题互查与 `deliver` 英文命名暂以 zh 标题为事实源。

<a id="I-005"></a>
## I-005：scaffold 结尾提示仍写 `pnpm install --ignore-workspace`，与 ISSUE-175 后的既定结论相悖

**表因**：`scaffold.py` 的「接下来必须人工完成」结尾提示第 7 条仍打印 `cd video && pnpm install --ignore-workspace`。2026-09 结论反转后（各分集 video/ 已入库 pnpm-workspace.yaml 自锚 + allowBuilds esbuild，见 ISSUE-175），加 `--ignore-workspace` 会把分集自己的 workspace 一并忽略，install 以 ERR_PNPM_IGNORED_BUILDS 非零退出、node_modules 半残——新集首装即踩。

**根因**：提示文案是 ISSUE-175 改造时唯一漏改的第四处声明（机制本体、README、06 规格命令闭环均已改裸 install）；scaffold 输出无人回归（新集脚手架是低频路径）。

**定性**：低危高摩擦——失败形态可自愈（去掉 flag 重跑即过），但非零退出与半残 node_modules 会让首次使用者误判工程损坏。

**处理方式**：scaffold.py:198 结尾提示改为裸 `pnpm install`，并在同句写明「勿加 --ignore-workspace」的理由；新增 `test_docs_paths::test_no_instruction_to_add_ignore_workspace`，在用户可见文案面（scripts/*.py、skills/*.md、README / SKILL.md / RSI.md / 建模手册、templates/ 文本文件）**整文件**匹配 `pnpm install[\s#]+--ignore-workspace` 的命令形态（允许「勿加」式警示散文）。回退修复后该测试点名 `scaffold.py:198` 为红。评审补漏：`templates/video-skeleton/skeleton.toml:13-14` 注释仍写「每集必须 `pnpm install --ignore-workspace` 独立可渲染」——命令被换行断成两行，逐行 grep 与初版逐行测试均漏检；注释已改为裸 install 口径，测试改为跨行匹配并纳入 templates/（修正前该测试点名 `skeleton.toml:13` 为红）。

**后续防范**：命令提示文案与机制命令闭环同源漂移——改命令形态时全仓检索旧 flag，且须跨行检索（注释 / 散文会把命令断行）。

**同类问题影响**：README quickstart、06 / 09 规格与 pipeline.py 机制本体已为裸 install 口径。同一 flag 的配置文件形态——frozen `video/.npmrc` 的 `ignore-workspace=true`——经探针确认为死配置：pnpm 11.25.0 / 12.2.1 下 `pnpm config get ignore-workspace` 恒为 undefined，同文件的 `registry` 照常生效（pnpm ≥11 只从 .npmrc 读认证 / registry 类配置），而它的注释还陈述已被推翻的隔离机制。处理：模板 `.npmrc` 改为只含说明（隔离由 pnpm-workspace.yaml 自锚承担）；已发布的 14 集登记 `[[generation]] npmrc-inert-key`（旧文件指纹 `b632c275ddae`）合法停在旧代，下次重渲时同步，negentropy 侧零改动；I-005 测试追加「模板 .npmrc 不得写 ignore-workspace」（旧模板为红）。核验真树骨架门时顺带清掉两处既有未登记漂移：jev 集整组停在 bilingual-i18n 旧代（6 文件指纹与 legacy 逐一相同）但漏入花名册，补入 roster；agent-skills 集 Main.tsx 归一化后与旧代仅差一个空行（regioned 指纹空行陷阱），按逃逸口登记带指纹的 `[[drift]]`。`TO_VIDEO_WORKSPACE=<negentropy-influence> verify_skeleton.py --strict` 由未登记 7 处转为 0 处。

<a id="I-006"></a>
## I-006：覆盖门 WARN 的修复指引指向不存在的 scripts/archify_types.py

**表因**：`check_archify_coverage.py` 对「sidecar 缺 type 字段」的 WARN 文案给出修复指引「用 scripts/archify_types.py 回填」，但 skill 仓 `pipeline/scripts/` 下并无该脚本（2026-09-24 实测）。录制器对 lifecycle / 无框 architecture 的指纹嗅探存在已知盲区（14/67 丢型先例），丢型后唯一的人工回填通道是个指向幽灵脚本的提示。jev-decision-model-video 实测 5/13 图丢型，手工改 sidecar JSON 的 type 字段后图型由「untyped 计 1 种」恢复为 5 种。

**根因**：回填脚本从未落地（或曾以 ad-hoc 形态存在过、未随门文案一起入库）；门文案与工具面漂移。

**定性**：低危高摩擦——数据面可手改，但指引失灵会让使用者先在错误路径上找工具。

**处理方式**：方案比选取后者（最小干预）——不新增脚本：录制器已有 `--type` 参数、`record_archify_all.prior_type` 重录时会保住 sidecar 既有 type，缺的只是「丢型后怎么补」的真实指路。覆盖门 WARN、覆盖门注释、archify_manifest 注释三处改为如实指向「在 video/public/archify/<slug>.json 顶层写回 type」；新增 `test_docs_paths::test_script_references_resolve`，用户可见文案面（同 I-005 受检面）点名的任何 `scripts/*.py` 必须真实存在。回退修复后该测试点名三处幽灵引用为红。评审补漏两处：① 初版正则以 `(?<![\w/])` 排除了 `$T/pipeline/scripts/x.py` 这一主流写法，scripts/*.py 的 68 处点名只查到 9 处，放宽为 `(?<!\w)` 并扩到文档与模板后受检面为 85 个文件 239 处、全部存在；② 初版 WARN 写「重录时自动保留」不准——只有 `record_archify_all.py` 经 `prior_type` 透传，单图 `record_archify.py` 不带 `--type` 重录会重新嗅探并覆盖（`record_archify.py` 的 `a.type or _sniff_diagram_type(src)`），WARN 与覆盖门注释已如实区分两条路径。

**后续防范**：门文案里凡指名脚本的，加一条「脚本存在性」测试断言（抽取文案中的 scripts/*.py 名单对照文件面）。

**同类问题影响**：与 I-005 同型——文案与机制面缺乏一致性执法。

<a id="I-007"></a>
## I-007：画面文字逐字复述口播，与烧录字幕叠成上下两层相同文字

**表因**：jev-decision-model-video 成片中，11 句口播在画面里另有一张逐字相同的文字卡（P6 收尾金句卡「当每一次判断都便宜到可以随手来一次——」、P6 用法清单四条、P1「打分不是每个选项各算各的」判词等），底部 frozen Subtitle 又逐句烧录同一句——观众看到上下两层同一句话。用户审片时指为严重问题。

**复现**：对 jev-decision-model-video 修复前的场景代码跑 `check_script.py --project <集> --check-scenes`（本修复后的版本）→ `FAIL 11`，逐条点名文件行号与句 id。评审发现初版门在合入后的 jev 集（negentropy#1172）上报 0 是**假绿**：多行 JSX 文本全漏，残留 9 处（如 `P0Cost.tsx:76`「每个 Agent 系统里，都塞满了各种小判断」serif 33px 上屏）。修订版门在 negentropy 全部 14 集上的存量（初版 → 修订版）：self-improving 10→26、explained 8→9、experience-era 1→8、jev 0→9、agent-skills 5→7、concurrency 6→6、memory 5→6、multiagent 4→4、planning 2→2、context-layer 2→2、openviking 1→2、dream-rsi 0→1、self-evolving 0→3、horizon 0→0，合计 44→85（其中 2 处来自跨行续写拼接：self-evolving `P0Hook.tsx:338` 以 `<br />` 断行的 88px 标题、`P4Eval.tsx:297` 清单块）；抽检 16 条新增命中全部为上屏文字。

**根因**：画面文字的职责没有写进任何规格——05 分镜只要求「写清画面主体与角标」，06 渲染红线查的是位置（字幕带避让）不是内容；自动 QA（qa_frames --check）只看黑帧、冻帧与安全区侵入，对文字是否与字幕重复完全失明。场景代理在「金句卡 / 清单 / 判词」这类装置上最自然的写法就是把口播原句放上屏。

**定性**：内容质量缺陷，但属 Skill 缺陷类（规格缺条款 + 门缺判据，14 集中 13 集复发）——走 RSI。

**处理方式**：`check_script.py` 新增 `check_caption_duplication`，**缺省执法**（不依赖 `--check-scenes`：`pipeline.py check`、`all` 与 ⑨ 重渲前的 check 步骤都会跑到，忘带 flag = 检查面静默缩小，同 ISSUE-168），zh / en 完整门各自对本语言字幕面执法（en 版 `<L en>` 与英文字幕同样会叠层），`--pre-tts` 不跑。提取面：场景代码中的引号 / 反引号字符串、同行 JSX 标签间文本、整行裸文本，以及相邻裸文本行（同一 JSX 文本节点的续写，`<br />` 不断段）的拼接段，归一化（NFKC 后只留字母数字与汉字）后与口播句（narration.json 的 text，即字幕面）比对——整句相等（≥4 字）、≥10 字且覆盖该句 ≥70% 的子串、或 ≥10 字的整句落在字面量内，任一即 FAIL 并点名行号与句 id。覆盖率判据而非裸子串：截去句首「所以」的复述照样拦，「选项之间 ⇄ 互相牵动」这类关键词锚点不误伤。Pn 前缀场景文件只比本幕句子（别幕回扣同句时字幕不在屏上），注释行跳过；章节标题卡、同幕跨镜回扣等刻意复述，在命中行或上一行注 `caption-dup-ok: <理由>` 逐处豁免（理由必填），降为 WARN 留痕——逃逸口必须存在且必须被记录（同 [[drift]] 立场）。05 分镜规格加一条「画面文字不复述口播」指向该门，`--check-scenes` 帮助文案同步改正（此前写「WARN-only」，实际含 ISSUE-190 与本门两类 FAIL）。回归测试 5 组（失败形态含缺省执法 / 七种字面量写法参数化 / 锚点·注释·跨幕回扣不误伤 / 豁免须写理由 / en 字幕面）。

**后续防范**：画面文字只放字幕给不了的信息（关键词 / 数字 / 标签 / 结构）；金句卡若必须存在，与口播措辞拉开（口播完整句、画面关键词）。评审回归（2026-09-24）三条经验：① 源码扫描门的红绿对照必须覆盖该源码的**主流写法**（这里是 JSX 文本独占一行），只拿单行构造样例验证，「修复后 0」会是假绿；② 正则提取成对定界符时不能设长度下限，否则短匹配失败后错位配对会吞掉后文（`at('p0-01')` 后的正文）；③ FAIL 级判据须贴合缺陷的物理条件（同屏）：别幕回扣与注释都不构成两层重复，误报会逼人绕门。

**同类问题影响**：negentropy 13 集有存量（合计 85 处，见复现），均为已发布成片，本 PR 不改其内容。本门缺省执法后，这些集在 `pipeline.py check` / `all` 上会红，重渲前必须先修（或逐处以 `caption-dup-ok` 说明）。jev 集（发现集）的 9 处已于 negentropy 的 PR #1173 处理（2026-09-24）：改为关键词锚点、复述门 FAIL 0、重渲并交付 v3（内容侧记录见 [negentropy ISSUE-199](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-199)）；余 12 集 76 处待各自重渲前处理。

<a id="I-008"></a>
## I-008：Skill 不合 Agent Skills 规范：frontmatter 被官方校验器拒收，路由壳缺渐进披露与条件加载，速查门列漂移

**表因**：以 Agent Skills 规范（agentskills.io 规范、官方参考校验器 skills-ref、Anthropic skill authoring best practices）审计本 Skill，发现五类差距：① `skills-ref validate` 失败，报 `Found ugly disallowed JSONesque flow mapping`，位置在 SKILL.md:5 的 `metadata: {…}`；② `allowed-tools` 用逗号分隔（规范为空格分隔），缺 `compatibility`，description 里塞了 1080p30、`--root`、vN 等实现细节，缺英文触发词和负向边界；③ SKILL.md 九阶段速查的「通过门」列是 stages.toml `gate` 的手抄件，9 行里 6 行已漂移（③⑤⑥⑧⑨ 截短或改写，⑦ 内容不同）；④ 快速通道第 5 步教 `npx tsc --noEmit`，与 06 规格「工具一律 `./node_modules/.bin/` 直调」矛盾；⑤ 路由壳没有任务分流，也没说明何时读哪份文件（VOICE-CLONING 等手册要两跳才能到），env 表的 SSOT 放在每次激活都全量加载的 SKILL.md 里，超过 100 行的 5 份规格没有目录，仓内没有评测资产，目录也不合规范的 `scripts/ references/ assets/` 惯例。

**复现**：`git archive <旧提交> | tar -x -C /tmp/x/to-video` 后执行 `uvx --from "git+https://github.com/agentskills/agentskills#subdirectory=skills-ref" skills-ref validate /tmp/x/to-video`，退出码 1。门列逐行对比（SKILL.md 抄件 → stages.toml `gate`）：③ `build_narration.py 通过` → 缺「（narration.json 是派生物）」；⑤ `beat 覆盖率无缺句` → 缺「（--check-scenes 分镜↔代码互比）」；⑥ 缺「排期」；⑦ `七条渲染红线 + 运动层铁律` ↔ `tsc --noEmit 零错误 + 七条渲染红线`；⑧ 缺 `qa --check`，「含尾幕」写成「尾幕」；⑨ 缺「pipeline.toml 的」。`grep -n "npx tsc" SKILL.md` 命中第 38 行。新门在旧 SKILL.md 上会变红：`test_skill_spec` 8 项 ERROR（第 5 行 flow mapping），`test_router_gates_match_stages` 点名 6 行，`test_no_npx_for_remotion_tools` 点名 1 处。

**根因**：SKILL.md 是从 negentropy 的 `.agent` 路由壳演化来的，写的时候对照的是仓内纪律（路由壳只给指针、速查表恰 9 行），没有对照 Agent Skills 规范。frontmatter 从没被任何校验器解析过，Claude Code 能宽容解析 flow style 和逗号分隔，缺陷因此一直不可见。门列只有「链接覆盖 9 篇规格」这一条执法，文本本身无人校验，于是逐步漂移。

**定性**：非阻断改进，含两处缺陷：门列漂移、npx 命令矛盾。在其他宿主上，frontmatter 不合规会直接导致上传失败或触发失效。

**方案比选**：A 只修 frontmatter、门列与 npx，不动布局；B 全量迁移到规范布局，并保留 `pipeline/scripts` ABI 软链；C 迁移但不留软链。C 直接排除：会打断全部已部署的 frozen 包装器，而这些包装器无法从本仓更新。规范本身允许任意目录，A 与 B 都合规；B 是用户在方案评审时的显式选择（2026-09-24，用户在会话中选「全量迁移 scripts/references/assets」），代价是历史相对链接与外链的迁移成本（见「同类问题影响」）。

**处理方式**：[PR #16](https://github.com/ThreeFish-AI/to-video/pull/16)，分三次提交（另有一次按核验反馈补强）：[0b82a71](https://github.com/ThreeFish-AI/to-video/commit/0b82a71) 目录迁移、[14c5b22](https://github.com/ThreeFish-AI/to-video/commit/14c5b22) SKILL.md 与文档重构及执法测试、[43427f1](https://github.com/ThreeFish-AI/to-video/commit/43427f1) 台账与 CHANGELOG、[71b06f4](https://github.com/ThreeFish-AI/to-video/commit/71b06f4) 核验反馈修正。① 用 `git mv` 迁到规范布局，`pipeline/scripts → ../scripts` 保留为软链。这条软链是已部署 frozen 薄包装的定位路径（ABI），5 份包装器的解析函数与全部 frozen 文件字节不变。`pipeline/README.md` 改为迁移桩，全仓 Markdown 链接按旧位置重算。② frontmatter 只保留规范六字段：metadata 改块式、allowed-tools 改空格分隔、新增 compatibility，description 改写为「做什么 + Use when + 不用于」。SKILL.md 重构为：任务分流 → 工作流（显式修复重跑循环）→ 速查（门列逐字等于 stages.toml，⑦ 的 gate 补上「运动层铁律」）→ 不变量（新增包装器 ABI）→ 运行时陷阱 → 按需加载。env 表迁入 PIPELINE.md 并补 `INDEXTTS_SERVER`，5 份长规格各加一行目录，新建 docs/.agents/knowledge-map.md。③ 新增 evals/（3 个输出评测、20 条触发评测，含近邻负例）；新增 `tests/test_skill_spec.py`（只用标准库，是比 strictyaml 更严的 frontmatter 子集解析器，并覆盖字段约束、正文预算、加载期标记、目录行、evals 结构、全仓链接网）；新增门列同源、npx、旧路径三条回归门，以及 ABI 软链两条执法。顺带修正两处迁移前就失实的文案：`prepare_ref.py --out` 的帮助文本和 tts 指纹不符提示，都曾指向不存在的 `pipeline/voices/`，现改为 `$V`。G3 的 evals 新旧对拍推迟到合并后执行：个人级 `~/.claude/skills/to-video` 指向另一份 clone，会遮蔽 worktree 里的同名 skill，合并前测到的只会是旧 description（见 evals/README.md）。

**后续防范**：改 frontmatter 后必须过 test_skill_spec，必要时一次性跑官方 skills-ref。不得为 Claude Code 专有能力引入规范外字段，否则牺牲可移植性，要引入须显式决策。SKILL.md 里任何与 stages.toml、PIPELINE.md 重复的文本，都必须挂逐字同源的执法，否则只留指针。不得删除 `pipeline/scripts` 软链，也不得修改包装器解析函数（该句已被 I-009 推翻：兼容面整体移除，解析函数探测路径随之改指 `scripts/`）。改 description 前后，按 evals/README 做触发评测对拍。评审回归（2026-09-25）：旧路径门曾漏掉两类形态——脚本注释里省略 `pipeline/` 前缀的 `templates/<子目录>`，以及 mermaid 图源首行的 `%% source:`（该目录不在受检面内）。现已把两者纳入执法，并修正全部 8 处失效指针。其中 3 处无法泛化检测，只能人工复核：跨目录的相对指针 `../README.md`、不带子目录的 `templates/`、仍作为迁移桩存在的 `pipeline/README.md`。今后搬迁目录时，受检面须覆盖所有「指回文档」的非 Markdown 文件。二次评审（2026-09-25）：工作流 ⑧ 的裸 `pipeline.py … qa`（旧 SKILL.md 就有）必在 qa_frames 处 parser.error（缺 `<video>` 与选择器），修复循环到不了零 FAIL，已改为 `qa --video out/draft.mp4 --last-n 6 --check`，新增 `test_router_qa_commands_pass_both_parsers`：让 SKILL.md 的 qa 实参真跑过 pipeline.py 与 qa_frames.py 两层 argparse。教训：复制即跑的命令要用真解析器判定，文本启发式（只查带不带 `--video`）会放过「有视频、缺选择器」的形态。模板 `README.md.tmpl` 第一条 `qa --video out/draft.mp4 --check` 正是这个形态、同样必败，登记为跟进项：它的现有门 `test_template_readme_qa_commands_are_runnable` 只查 `--video`，未拦住。

**同类问题影响**：已发布分集和工作区经软链零改动继续可用。它们 README 里的 `$T/pipeline/scripts/…` 命令仍然有效。已部署分集 README 与 pipeline.toml 里的 GitHub blob 外链，按 negentropy 14 集实测：`pipeline/README.md` 27 处会落到迁移桩；另有 15 处在合并后 404，分别是 `pipeline/VOICE-CLONING.md` 6 处、`pipeline/templates/video-skeleton/skeleton.toml` 8 处、`pipeline/skills/06-remotion-implementation.md` 1 处。这 15 处属于内容侧的 seeded 文件（可改），RSI 回路对 `$W` 只读，故登记为 negentropy 侧跟进项：批量把外链改到 `references/…` 与 `assets/video-skeleton/skeleton.toml`。本仓不加重定向桩，避免在旧位置造出第二份文件。frozen 文件注释里的旧路径（如 SceneFade 的 `pipeline/skills/06…`）有意保留，按迁移桩里的映射表换算。复制式安装（`npx skills add --copy`）如果丢失软链，所有分集与工作区包装器都会失效（模板沿用同一解析函数，新建的也不例外），README 安装节已注明。

<a id="I-009"></a>
## I-009：按 2.0.0 全新维护：移除全部历史兼容面（软链 ABI / 旧哨兵 / 旧 env 与缓存回退 / skeleton 历史登记 / 阶段编号错位）

**表因**：I-008 迁移到 Agent Skills 规范布局时，为已部署的 negentropy14 集薄包装保留了 `pipeline/scripts` 软链 ABI、旧哨兵 `.influence-root`、旧 env `NE_TTS_STORE` 与旧缓存目录回退、skeleton.toml 内 33 条 `[[drift]]` 与 2 组 `[[generation]]` 历史登记，以及「⑥↔07、⑦↔06 编号错位」（当初因入链 ≥5 处、改名代价大而保留）。这些兼容物使 skill 仓持续背着历史包袱：frozen 文件注释里的旧路径不能改、迁移桩与不变量 16 须永久维护、skeleton.toml 一半篇幅是别仓集名。

**复现**：`grep -rn 'influence-root\|NE_TTS_STORE\|LEGACY_STORE' --exclude-dir=.git .` 命中 scripts/tests/assets/references 共 10 个文件；`awk '/^\[\[drift\]\]/{c++} END{print c}' assets/video-skeleton/skeleton.toml` = 33；`ls pipeline/` = 迁移桩 README + 软链。negentropy 侧实测依赖面：14 集 61 个包装器探测 `pipeline/scripts`、pre-commit `series-consistency-check` 走工作区包装器、tts-store 65M/1815 句在旧目录。

**根因**：I-008 的方案比选以「已部署包装器无法更新」为前提排除了「迁移但不留软链」。该前提是历史包袱的根源：兼容义务一旦背上就单调增长（软链→旧哨兵→旧 env→登记表→不可改的 frozen 注释），每次机制演进都要先问历史集答不答应。

**定性**：破坏性改进（semver major，2.0.0）。negentropy 侧破坏面已知且用户决策（2026-09-25）由其仓自行适配，不在本仓留任何迁移工程。

**方案比选**：A 只删 pipeline/ 目录——不可行，包装器解析函数探测 `<skill>/pipeline/scripts/pipeline.py`，只删目录连新 scaffold 都找不到 skill；B 保留软链等兼容面、仅停止增长——与用户决策相悖，且兼容物维护成本（frozen 注释冻结、迁移桩、不变量执法）持续存在；C **兼容面整体移除 + 包装器探测改指 `scripts/`（采纳）**——推翻 I-008 对「迁移但不留软链」的否决，推翻依据：其前提「已部署包装器无法更新」被用户决策废除（negentropy 自行适配）。negentropy 侧适配三步（本仓不代做）：61 个包装器探测路径 `pipeline" / "scripts` → `scripts`（与模板字节同步）、补 `.to-video-root` 哨兵、`mv` tts-store 目录。

**处理方式**：PR #16 内分两批提交。①兼容面移除：`git rm -r pipeline/`；5 份包装器探测路径与 docstring 改指 `scripts/`（test_wrapper_resolver 的 fake_skill 布局与 argv 锚同步，删 2 条 ABI 软链执法）；`WORKSPACE_MARKERS` 收敛为 `.to-video-root`（scaffold 去旧哨兵探测；test_paths/test_init_workspace/test_check_series 删旧哨兵用例）；tts.py 删 `NE_TTS_STORE` 兼容读与 `LEGACY_STORE` 回退（store_root 解析序收敛为 env → 默认目录；test_tts_store 删 2 条兼容用例）；test_docs_paths 删 `$I/$R` 旧锚门与 `COMMAND_SPAN_RE` 的 I/R 记号、`_LEGACY_PATH_RE` 收紧为 `pipeline/` 前缀整体入拦；skeleton.toml 清零 drift/generation 登记、删 `baselineOf` 与 `.npmrc` 占位（verify_skeleton 的 baseline 机制保留，面向将来多模板；test_skeleton 放宽分代表非空前提、删 baselineOf 点名正控）。②编号对齐与资产清理：06-tts-voice / 07-remotion-implementation 文件互换与全量引用同步、错位警示与 test_stages 错位执法反转为对齐执法；influence--* 资产更名 pipeline-layers；frozen 文件陈旧注释修正；SKILL.md version 2.0.0 与 CHANGELOG 破坏性条目。

**后续防范**：兼容义务以「显式决策 + 台账 + 版本号」为界——新增任何兼容读/回退/别名前，先问「删除它的 major 版本在哪」，无删除计划就不许加。skeleton 登记表只登记「当前合法偏离」，别仓集名不得进本仓模板。skill 仓不携带任何指向具体内容工作区的名字（系列 id、集 slug、仓名）。评审回归（2026-09-25）：文件号互换只改了带路径的链接，漏了三类写法——裸编号散文（RSI.md G2「不重述 06 机制与红线」、test_docs_paths 注释「06 规格」）、带新前缀但编号未换的 `references/05→06`、研究文档里的 `skills/06` 简写（4 处）；另有同一版本内 I-008 的 CHANGELOG 条目仍写「软链禁删 / 零改动可用 / 错位不变 / 不变量 16」，与 Breaking 节矛盾。现已全部改正。研究文档已纳入 `test_no_legacy_layout_paths` 受检面（`skills/NN` 简写入拦）。裸编号散文无法泛化检测（会与时间、序号误撞），今后改编号须对旧编号全仓 grep，并按上下文语义逐处判定。未发版的条目在发版前要改写到终态，被同版推翻的子句不得留在发布说明里。二次评审（2026-09-25）：包装器探测标记改为 `<c>/scripts/pipeline.py` 后与工作区根布局同形（`--init-workspace` 生成 `$W/scripts/pipeline.py`），`TO_VIDEO_HOME` 误指工作区时工作区包装器把自己认成 skill 入口、无界自递归（沙箱 3 秒串起 42 个子进程），分集包装器则去跑不存在的 `$W/scripts/tts.py`；旧标记 `pipeline/scripts` 不与任何工作区布局相撞，故为本次迁移引入。五份包装器命中判据加 `SKILL.md` 哨兵（与 `paths.SKILL_MARKER` 同口径），`test_home_pointing_at_workspace_falls_through` 五形态参数化执法（进程组超时整组 kill，旧实现下 5 条全红），A1 修复口径同步；negentropy 侧 ISSUE-200 的 A1 须同步此条件。教训：改探测标记时，须对照「可能被误指的目录」（工作区、分集、skill 旧版）的真实布局逐一核对是否同形，标记要取对方结构上不可能有的文件。三次评审（2026-09-25）：09 规格的字体重启触发器指针由 `pipeline/README「字体可复现性」`机械改写为 `references/PIPELINE.md「字体可复现性」`，但该事实条一直在 07 规格（main 上的旧指针即已悬空），同批 Subtitle.tsx 的同一指针却已改对；已改为指向 07 的可跳转链接，新增 `test_pipeline_section_refs_resolve`：`PIPELINE.md …「节名」` 形态的指针须命中 PIPELINE.md 真实标题（旧文案下红、点名 09:33）。教训：搬迁时改写的是「文件名」，节名是否仍在目标文件要单独核对；链接可达门只验文件、不验节名。

**同类问题影响**：本仓 CHANGELOG/issue 台账中的历史叙述按记录保留，未随兼容面删除。破坏面与未兼容旧功能清单已同步登记到 negentropy 侧（[ISSUE-200](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-200)，PR #1174，2026-09-25），待其适配后逐项验证关闭：

**A. negentropy（apps/negentropy-influence，14 集）破坏面——按 2.0.0 CHANGELOG 自适配步骤完成后逐项验证**

| # | 破坏面 | 修复 | 验证 |
|---|---|---|---|
| A1 | 61 个薄包装器（14×tts/build_narration/qa_frames + 17 个 archify 类 + 2 工作区包装器）探测 `pipeline/scripts`，全部「找不到 to-video skill」 | `_skill_scripts` 与 2.0.0 模板同步（探测 `pipeline" / "scripts` → `scripts`，并加 `SKILL.md` 哨兵条件）；分集 frozen 包装器按 2.0.0 模板整文件覆盖（docstring 同批改过，只改探测行字节不等） | 任一分集 `scripts/tts.py --help` 可跑；`TO_VIDEO_HOME=<新 skill>` 下 `verify_skeleton.py` 对模板零漂移 |
| A2 | pre-commit `series-consistency-check` 走工作区包装器，触及 influence 的提交被拦 | 同 A1（工作区 2 份包装器） | 暂存一处 influence 内改动，钩子 Passed 而非报「找不到 skill」 |
| A3 | 旧哨兵 `.influence-root` 不再识别，依赖 WORKSPACE 锚的脚本大声退出 | 工作区根补空 `.to-video-root` | 工作区内任意目录直跑 `check_series.py`，rc=0 |
| A4 | tts-store 旧目录（实测 65M / 1815 句）回退删除，缓存全 miss（重渲一集重合成 2.5–3.5h） | `mkdir -p ~/Library/Application\ Support/to-video` 后 `mv ~/Library/Application\ Support/negentropy-influence/tts-store ~/Library/Application\ Support/to-video/tts-store`（新目录已存在时改 `rsync -a` 合并，勿 mv 嵌套） | 任一集 `pipeline.py tts`（不改稿）零重合成、全部命中缓存 |
| A5 | skeleton 登记清零 + frozen 模板字节变更（包装器探测行、remotion.config.ts 与 frozen 组件注释、.npmrc 删除），旧集 `verify_skeleton --strict` 大量 STALE/DRIFT 红 | 逐集整组同步模板（拷齐再 `tsc --noEmit`）；仍成立的偏离按 [I-010](#I-010) 加 `skeleton.` 前缀登记进 `$W/to-video.toml` | 同步过的集 `--strict` rc=0 |
| A6 | 已发布集 README/pipeline.toml 的 GitHub blob 外链 42 处（15 处本已 404 + 27 处指向已删迁移桩） | 批量改指 `references/…` 与 `assets/video-skeleton/skeleton.toml` | 抽检 5 处链接可达 |

**B. 未兼容的旧版功能（2.0.0 有意不支持；用于后续「未回归」核对）**：`.influence-root` 哨兵识别；`NE_TTS_STORE` 旧 env 名与旧默认目录回退；`$T/pipeline/scripts/…` 命令路径与 `pipeline/README.md` 迁移桩；`baselineOf` 模板缺省值（机制保留、模板不设）；**skill 侧 skeleton 登记**——旧版在 skill 侧登记内容仓集名的 drift/generation；2.0.0 起 skill 侧登记键被 verify_skeleton 拒收，登记面迁至工作区（见 I-010）；模板 `.npmrc` 占位文件。

**C. 本机其他依赖**：`to-video-e2e/mini-video` 测试工作区包装器失效（重建即可）；真树回归语料（`TO_VIDEO_TEST_WORKSPACE` 指 negentropy 树）待 A1/A3 完成后恢复——扫描类门（`--check-scenes` 等）的红绿对拍在此之前不可用，不得以单行构造样例替代（见 I-007 教训）。

**D. 跟进项（非破坏，已在 I-008 评审回归段登记，不重复维护）**：模板 `README.md.tmpl` 首条 `qa --video out/draft.mp4 --check` 缺选择器、照抄必败。

<a id="I-010"></a>
## I-010：骨架合法偏离登记面在 skill 侧，工作区无登记入口

**表因**：I-009 清空 skeleton.toml 的 33 条 `[[drift]]` 与 2 组 `[[generation]]` 后，2.0.0 CHANGELOG 写「旧内容工作区的既有漂移须重新登记到各自工作区」，但 `verify_skeleton.py` 只读 skill 侧 `$T/assets/video-skeleton/skeleton.toml`，工作区无任何登记入口；同批删掉的登记格式说明（指纹口径、「缺失」哨兵、分代语义）仍被 `pipeline.py` 英文渲染预检报错与 `verify_skeleton.py` docstring 三处指向。

**复现**：`grep -n 'skel.get("drift"\|skel.get("generation"' scripts/verify_skeleton.py` 命中两处，均取自 `SKELETON_TOML`；skeleton.toml 内 `grep -c '分代'` = 0，而 `pipeline.py:643` 报错文案指向「skeleton.toml 分代说明」。

**根因**：登记表在机制与内容同址时代（skill 住在 negentropy 工作区内）放进了模板；抽取为独立 skill 后，登记条目指向的具体集属于**内容**，却仍只能写进**机制**侧——任何用户停用/魔改 frozen 文件都得改已安装的 `$T`，违反 RSI「制片期 `$T` 只读」，且下次 `git pull` 冲突。I-009 台账 B 节已把「工作区侧登记」列为另立条目的长期解，CHANGELOG 却按已实现来写。

**定性**：机制缺陷（缺登记面）+ 文档指针悬空；随 2.0.0 同版修复，免得登记位置日后再迁一次、又造成一次破坏性变更。

**方案比选**：A **登记面迁至工作区 `to-video.toml` 的 `[skeleton]`（采纳）**——与该文件既有定位「内容策略随内容走，skill 不携带具体系列身份」同构（同 check_series 的系列 id 集）；键名不变、表名加前缀即可原样搬运旧条目。B 只改 CHANGELOG 文案——零代码，但「改偏离须改 `$T`」的缺口延到下个版本，届时迁移又是一次 breaking。A 的子选择：与 skill 侧**合并**读取被否决（两处登记 = split-brain，且合法条目必含集名、skill 侧不存在正当用途），改为 skill 侧出现 `drift`/`generation` 键即大声退出；`baselineOf` 是模板级声明，维持 skill 侧（I-009 已定，面向将来多模板）。

**处理方式**：`verify_skeleton.py` 新增 `load_registry()`（skill 侧登记键 → `sys.exit` 点名迁移方式；读 `$W/to-video.toml` 的 `skeleton` 表，缺失 = 无登记）；已登记偏离报告改为全部列出，指向 series.json 未知集的条目标「陈旧登记」旁注（登记本地化后「他工作区登记是噪音」的过滤理由不再成立）。skeleton.toml 恢复「合法偏离登记」「骨架分代」两节格式说明（不含条目），三处既有指针随之重新生效；工作区模板 `to-video.toml.tmpl` 加 `[skeleton]` 注释示例，scaffold init 提示同步；07 / PIPELINE.md / CHANGELOG（negentropy 适配增第 ④ 步）指针同步。test_skeleton 的 `register_drift` / `inject_generation` 改写工作区 to-video.toml（既有 6 条分代正控与 2 条 drift 正控随之覆盖新路径），新增 skill 侧登记被拒、模板零登记、陈旧登记旁注三条用例；三条真树用例改读工作区登记。

**后续防范**：skill 仓只放机制；任何「指向具体集/系列」的数据（登记、豁免、花名册）一律住工作区，新增此类配置前先问「它随内容变还是随机制变」。发布说明里的迁移步骤必须能照做——写「须登记到 X」前先确认 X 存在读取入口。删除数据条目时区分「条目」与「格式说明」：前者可清零，后者是机制文档，删了即留悬空指针。评审回归（2026-09-25）：三处漏改——① DRIFT-CHANGED 的处置文案仍写「请复核后更新 skeleton.toml」，照做会被 `load_registry()` 拒收，已改指 `$W/to-video.toml` 的 `[[skeleton.drift]]`，并在 `test_registered_drift_is_pinned_to_its_fingerprint` 断言该行指向工作区；② CHANGELOG 第 ① 步称包装器同步后「verify_skeleton 随之对齐」不成立——同版 7 个 frozen TS/TSX 的纯注释修正改变了 md5，英文渲染预检（直比字节、不查登记）会拦下全部既有集，已补为第 ② 步（当代集整组拷齐、旧代集只拷组外文件），分集包装器亦须整文件覆盖而非只改探测行；③ test_skeleton 分代节注释仍写「登记落在镜像 skeleton.toml」。教训：迁移登记面后，须全仓 grep 旧落点名（含报错文案与测试注释）；迁移步骤里「随之对齐」之类的结论要用字节比对实测，不凭推断。二次评审（2026-09-25）：① skill 侧拒收守卫只查顶层 `drift` / `generation` 键，而 skeleton.toml 格式说明里的示例本身就是 `[[skeleton.drift]]`——原样贴进 skill 侧时解析为 `skeleton.drift`，守卫不触发、登记被静默忽略（沙箱实测：带正确指纹仍 `--strict` rc=1 且无指路）。已把拒收键扩为 `LEAK_KEYS`（旧表名 + `skeleton`），`test_skill_side_registry_is_refused` 参数化覆盖两种写法（旧守卫下新用例红）；② skeleton.toml 与 check_script、verify_skeleton、test_skeleton 注释里仍有 9 处旧表名 `[[drift]]`，已统一为 `[[skeleton.drift]]`（测试里刻意注入的旧写法除外）。教训：拒收守卫要按「格式说明里示例的原样形态」建反例，而不只按旧形态建。三次评审（2026-09-25）：① 登记迁到工作区后，drift「必钉指纹」等策略断言只剩真树用例（集成模式、单一工作区）在跑，普通工作区写一条缺 fingerprint 的登记即被 `exempt()` 无条件放行、该文件永久免检。已新增 `registry_problems()` 载入期校验（drift 四字段必填、指纹 12 位 hex 或「缺失」、路径在受门档位、同集同文件不重复；generation 的 id / reason / 花名册 / legacy 非空，legacy 在受门档位且 ≠ 当前模板指纹），非法即大声退出，`exempt()` 删去「未钉即放行」分支；两条真树用例改为委托该函数（规则单一实现），另加离线正反控 10 条与端到端 1 条（旧实现下红）。用 origin/main 旧 skeleton.toml 模拟第 ⑤ 步搬运：33 条 drift 与 bilingual-i18n 全过，仅 `npmrc-inert-key`（`.npmrc` 已退出受门）被拒，CHANGELOG 第 ⑤ 步已注明勿搬；② 拒收文案对已带 `skeleton.` 前缀的形态仍教「加前缀」，照做得 `[[skeleton.skeleton.drift]]`、登记被静默忽略，已按泄漏写法分支指路；③ CHANGELOG 第 ④ 步与 I-009 A4 的 `mv` 缺 `mkdir -p`（1.x 在旧目录存在时从不建新目录，本机实测父目录不存在，mv 必报 No such file or directory），且丢了 1.0.0「目标已存在改 rsync 合并、勿 mv 嵌套」的提醒，已补。教训：策略从「本仓测试执法」迁到「用户数据」时，执法点须同步迁到运行期；迁移命令要在目标机器的真实初态上走一遍，不能只在干净环境里推演。

**同类问题影响**：negentropy 侧 A5 由「整组同步或接受红」扩为可登记（CHANGELOG 第 ⑤ 步）；旧版在 skill 侧登记的写法在 2.0.0 被拒收（I-009 B 节同步改写）。

<a id="I-011"></a>
## I-011：默认配音「朗读感」：合成结构而非情绪强度

**表因**：用户连续两轮否决调优结果（2026-09-25）——α≤1 的语调迁移「过于保守」，α>1 外推「情绪够但仍是朗读、且像别人」。按句内起伏幅度调参无法收敛。

**根因**：朗读感来自**合成结构**，不是情感强度——① 逐句独立合成（跨句零上下文，句尾一律降调收束，无故事弧）；② 全片单一全局情绪（每句同一种劲）；③ 句间隔恒定 0.32s（无戏剧停顿）；④ `tts_text()` 把 `……` 压成 `。`（上游本把 `…` 当独立 token 给拖长停顿，文本层的表现力线索被客户端删掉）。实测证据：pYIN 口径下第一批（被否「保守」）已达博主句内起伏的 104%，用户仍判朗读 ⇒ 句内幅度不是区分维度；换成连续故事段落后，段落合成 + 块情绪 + 表演标点的组合把全段弧线由 −0.35（持续下滑）转正、句尾收束多样性 13.0→15.1、停顿多样性 0.55→0.68，同时音色门（WavLM 独立 SV）0.959/0.926 为全部候选最稳。

**定性**：Skill 缺陷（合成单位与情感粒度的架构限制），非参数问题。

**处理方式**：新增 `story` 档（段落演绎）并为新集默认——同幕连续句按故事块一次合成（上游 front.py 对 ≤118 token 合并单段连续生成），服务端按句界切回逐句 mp3（静音正中丢弃恰好 `sentenceGapSec`、时间轴加回同值 ⇒ 听感＝自然停顿原值；块末垫 0.18s+0.32s 句距＝0.5s 块间停顿）；块情绪由配音台本 `script/narration.cues.toml`（写稿阶段同产，references/03 规约）驱动，无台本自动分块 + 预设向量兜底；`……`→`…` 仅 story 档生效（默认映射不动，存量 2 集含 `……` 的重合成行为不漂移）；块=缓存单位（改一句重录整块）；EN 未验证自动回退逐句；切分失败逐句兜底。验证：真管线复现 #07 定档 take——4 块音频时长逐块一致（12.85/12.38/7.86/11.66s，同 seed）、全指标在噪声内（演绎度三轴、WavLM 0.959/0.939、CER 0.098）；P1 17 句自动分块 0 fallback。

**后续防范**：声音风格类调优先问「合成结构与情感粒度对不对」，再调强度参数；试听素材必须用连续故事段落（零散句子听不出演绎）。切分算法的量尺教训：句界停顿 0.31–0.55s 与句内逗号停顿 0.14–0.42s 区间重叠，不能「取最长 N−1 静音」，按字符占比期望位就近选（DP）。评审回归（2026-09-25）：① 切分失败的逐句兜底在 `async with sem` 内递归、再次获取同一 `Semaphore(1)` ⇒ 首个切分失败块即整集挂死（stub 复现：WARN 后零请求永久阻塞）；已把锁收窄到单次请求、兜底在锁外逐句请求，兜底沿用块情绪并按块成员摘要落盘（旧兜底写单句摘要，复跑永不命中、每次重试整块）；② 块合成路径的 `durationSec` 取服务端 PCM 时长、命中路径取 `mp3_duration`，lameenc 下每句差 +0.06–0.075s ⇒ 无改动复跑即令时间轴漂移（百句约 6s），已统一取 mp3 实测；③ 块路径丢了逐句路径的编码器守卫，服务端无 MP3 编码器时 WAV 字节被静默写成 `.mp3`——clip 现回传 `format`，非 mp3 硬拒不落盘；④ `tts_progress` 聚簇后墙钟与**上一簇**字数配对（逐句模式同受波及）且末簇从不入列，已改为配对下一簇并补末簇，单簇无样本时报不足而非 StatisticsError。6 条回归用例在旧实现下全红（兜底用例为 5s 超时）。教训：新增「同一函数内再次请求」的降级路径时，先查外层持有的锁是否可重入；同一产物的派生量（时长）必须与缓存状态无关，合成路径与命中路径取同一量尺。评审回归二（2026-09-25）：① `plan_blocks` 把块数下界 max(⌈n/3⌉,⌈ΣL/90⌉) 当成定值，「多句块 ≤90 字」装箱约束下恰好 k 块常切不出，整段 run 直接退化逐句——14 集语料对拍 2303 句切出 1207 块、单句块 619（multiagent 134 句 118 个单句），已改为逐层放宽到首个可行块数：块数与暴力最少可行值逐集一致、单句块 619→3，旧算法可行的 run 改写 0；② 台本段超限被自动拆开时，后续子块首句无 cue、静默退回预设向量，已改为子块继承段首 cue（块首句浅拷贝注入，narration items 原件不改）；③ `block_synth_text` 对 `，：、——` 结尾也追加 `。`，拼出 `，。`（上游 `,.` 双标点）并把续接改成句末降调（语料约 10% 的行），已改为保留软停顿标点、仅无标点结尾补 `。`，块后缀 `split=v1→v2` 换键（改动时无 story 存量音频，零重录成本）；④ `--plan` 块口径 ETA 未扣版本库可整块回收的块，已同逐句 `n − store_hits` 口径；⑤ 块路径本地整块命中时不回填版本库，已补齐；⑥ `tts_sample --all-styles` 只按 neutral 解析采样口径，story 档丢了预设 seed，已改为逐档解析（原「预设带 sampling 即拒绝」门随之失效移除）。6 条新增用例在旧实现下全红。教训：「下界即解」只在无约束时成立——带装箱约束的 DP 必须从下界向上找可行解；划分类算法改动先在真实语料上对拍「旧可行解是否零改写」再合入；改变合成文本却不改成员文本的算法变更必须显式换键。评审回归三（2026-09-25）：① 台本 `[say]` 的标注校验只查「say 里还有没有标注」，全等比较又先 strip_marks ⇒ 两处标注删一处、或改读音都能过（多音字读错只能靠听发现），已改为保留标注只去标点再比，标注集合/位置/读音逐个钉死；② 逐句兜底的每个单句请求都带 `tail_pad_sec`，服务端单句路径无条件补垫 ⇒ 兜底块内每句多 0.18s 停顿，已改为仅末句补垫（同块合成口径）；③ 收引号/括号结尾（`不可能！”`）的末字判为非停顿，拼出 `！”。` 双标点，已改为剥掉收引号再判末字（14 集语料恰 3/2303 句受影响，其余零改写）；②③ 改变合成结果而成员文本不变 ⇒ 块后缀 `split=v2→v3` 换键；④ `pipeline.py status` 的 narration.json 新鲜度只比 narration.md，只改台本时误报「✅ 新鲜」而 `tts` 不自动重 build ⇒ 拿旧 cue 合成入缓存，已把 cues.toml 纳入主稿依赖。5 条新增用例在旧实现下全红。教训：「只许改 X」类校验须比较「保留 X 以外全部信息」的规范形，而不是先抹掉受保护信息再查存在性；新增派生输入（sidecar）时同步所有新鲜度/依赖面。评审回归四（2026-09-26）：① 无台本段的自动分块是整段全局 DP（Σlen²），块界依赖段内全部句长——9 句×31 字一幕末句 +1 字，5 个块边界全部平移、整幕重录，与「改一句重录整块」的契约不符；14 集语料逐句 ±2/±8 字模拟：改字爆炸半径均值 3.73 / p95 11 / max 34 句。对拍了定长窗（3/6/9 句）+窗内 DP、左到右贪心、id 哈希锚定窗（CDC）等 13 种候选：贪心仍会向右级联（max 31）；CDC 能把插/删句波及从均值 ~12 压到 ~4，但块数 +11–20%（缝多即朗读感回潮）；选 6 句定长窗 + 1 句尾窗并入前窗：爆炸半径 max 34→7、p95 11→3、仅本块 88.8%→94.7%，块数 836→858（+2.6%）、单句块 0.4%。插/删句仍按位置重排同段其后各窗（旧算法同样整段重排，均值 11.6→14.0 句，未恶化量级），台本块起点是硬边界可把波及收在段内，已写进 §4.5。② 台本 `[say]` 去标点比对连数字里的半角 `.,:` 一并剥掉，`3.5%`→`35%`、`10:30`→`1030` 能过校验（念成另一个数而字幕不变），已改为夹在两数字之间的不剥。③ `[block]` 值写成字符串（TOML 合法）时 `spec.get` 抛 AttributeError、`alpha = "x"` 的 `float()` 在 try 外，build 以 traceback 退出——已统一汇入 FAIL 清单（含 `[block]`/`[say]` 本身不是表、`alpha` 为 bool、`emo` 非字符串）。3 条新增用例在旧实现下全红（另 1 条尾窗守卫为新设计兜底）。教训：以缓存为单位的划分算法，目标函数必须是局部的——全局最优的划分对局部改动不稳定，评审「改一处波及多少」要用真实语料做逐句扰动模拟，而不是只看一例；「去掉 X 再比」的 X 要按上下文判定（数字里的 `.` 不是标点）。评审回归五（2026-09-26）：① 台本 cue 方向归一后 Σ 浮点可为 1.0000000000000002（如 `afraid:0.01,surprised:0.04,calm:0.13`），build 按 (0, 0.8] 放行的 `alpha = 0.8` 在 `resolve_block_vec` 与服务端 Σ×α≤0.8 护栏上以 1 ulp 之差被拒（α=0.8 时随机方向约 0.7% 的组合；只放宽客户端比较会把误拒挪到服务端、变成合成中途的 400），已改为 α>0.8 才报错、仅踩边界时把最大分量逐 ulp 下调（≤2 步，偏差 <1e-15，未踩边界的向量与摘要逐位不变）；② `[say]` 比对无条件剥掉全角标点，往数字串里插 `，`（`1200`→`12，00`、`2026年`→`20，26年`）或删掉两数之间的标点（`2020，2026`→`20202026`）都能过校验，逐字符判定还会被 `12……00` 这类多字符串绕过，已改为按标点串整体判定：夹在两数字之间的单个半角 `.,:` 原样保留、其余归一为分隔符（两数之间换表演标点照常放行）。2 条新增用例在旧实现下全红；14 集语料均无台本文件，零波及。教训：两端各设一道同口径护栏时，边界修复要让**发出的数据**本身合规，而不是只放宽一端；「只许改标点」的规范形要以标点串为单位判定上下文，逐字符判定会被连写绕过。评审回归六（2026-09-26）：① 回归三的「保留标注去标点再比」连标注内部的标点一起剥，`<行|HANG，2>` ≡ `<行|HANG2>`，build 放行并把非法标注写进 ttsText（`pron_marks.validate` 判非法；走 pipeline 要到 pre-TTS 门才红，直跑 tts.py 或 `--skip-pre-tts` 会原样送合成），已追加 `PRON_MARK_RE.findall` 逐字全等；② `split_block_pcm` 末段起点即末个切点，静音只是低于 p95−35 dB 而非零值，中间段两端淡变而末段只淡出 ⇒ 每个多句块末句起播有底噪阶跃，已改为每段两端淡变——时长不变、差异落在静音内不可听，**不换键**（换键口径写进 `block_digest_suffix`：只有送合成文本或切段时长变了才递增，否则存量音频为不可听差异整块重录）；③ `--steady` 冲突检查排在 EN 回退之前，EN 版本已回退逐句却仍被拒（报错文案还指向块合成），已把检查移到回退之后。3 条新增用例在旧实现下全红。教训：「规范形比较」要先界定哪些片段是不透明的——标注是整体，内部字符不参与规范化；同一路径上的降级（EN 回退）会让后续互斥检查的前提失效，互斥检查须排在所有降级之后。 评审回归七（2026-09-26）：① story 档的「换 take」口径不可用——文档让用 `--seed-offset`，但它叠加在全局种子上，全部块的 `|seed=` 后缀一起变 ⇒ 整集重录，且 `.engine` 签名不含 seed、护栏不拦（即 ISSUE-174 同型陷阱）；§5.4 的「隔离 seed 摘要重掷单句 → 回存 canonical」在块模式下做不了（canonical 恒含 seed 4242 与块后缀、台本无逐块种子），一句句尾英文词不合格就只能整集重掷。已新增台本 `[take] <句id> = N`（1–999，build 校验）：该句所在块种子 +N、只重录这一块，定稿值留在台本即 canonical；同块多条 take 在 `--plan` 即报错；`--plan` 与合成共用 `block_sampling` 同一口径（变异验证：只让 --plan 丢 take 即红）；无 take 的块摘要逐位不变（存量零波及）。② CHANGELOG 的块摘要后缀写成 `|block=<sha12>|pos=k/n`，代码实为 `|block=<sha12>|k/n`，VOICE-CLONING §六 公式表也缺采样与块后缀——已改文档对齐代码（不改代码：改摘要格式会令已产 story 音频整块失配）。5 条新增用例在旧实现下全红（另 1 条为 plan/合成口径一致性守卫）。教训：引入新的缓存单位（块）时，所有「按旧单位定义」的操作原语（换 take、单句补配、回存 canonical）都要按新单位重新审一遍；全局参数（种子）在粗粒度缓存下的波及面是全量，逐单位的覆盖须落在单一事实源（台本）里。 评审回归八（2026-09-26）：① `apply_cues` 只读 `block`/`say`/`take` 三表与块表的 `emo`/`alpha` 两键，其余一律无声忽略——`[blocks.p0-01]` 返回 0 块 0 错、`alhpa = 0.5` 落盘时丢 alpha 回落预设 0.28，`[takes]`/`[says]` 同理：`--plan` 显示无块待重录，写稿人却以为 take/cue 已生效。已改为未知顶层表/键与块表未知键汇入 FAIL 清单；② `[say]` 的标点类 `CUES_PUNCT_RE` 缺 `—`，而本管线把 `——` 当停顿标点（`tts_text` 映射为 `，`、`block_synth_text` 视作软停顿结尾），`——`→`…` 或新增破折号被报「改字」拒收（14 集语料 226/2303 句含破折号）；已计入标点，夹在两数之间时同其余标点归一为分隔符（删掉仍拒）。2 条新增用例在旧实现下全红；14 集均无台本文件，零波及。教训：sidecar 的形态校验要白名单化——只校验「认得的键长什么样」会放过「根本没认出来的键」，拼错即静默失效；「只许改标点」的标点集要与管线其他环节（`tts_text`、块拼接的停顿判定）对「什么算停顿」的口径一致。 评审回归九（2026-09-26）：① `/health` 的 `supports_blocks=false` 有三种成因——服务端代码过旧（字段缺失）、IndexTTS-2（`--version 2`）、上游 low_vram（CUDA 显存 <10 GB 自动开启）——客户端一律报「代码过旧，请重启」，后两种重启不会变，而 story 已是 scaffold 默认档 ⇒ 这类主机开箱即卡死在空转重启；已让 `/health` 回报 `low_vram`、客户端 `blocks_unsupported_hint` 按成因分诊并给出换逐句档（`sunny`）出路；② `--list-styles` 表内无种子/块模式列，页脚称「均取上游默认 … seed=None」，story 的 seed=4242 与块合成在唯一对外视图里隐身；已在行尾标注。2 条新增用例在旧实现下全红（MPS 主路径 `low_vram` 恒 False，零波及）。教训：能力位为 false 时要回报**成因**而非只回报结论——同一个 false 背后「可修复（升级）」与「固有形态（换档）」的处置相反，报错只按最常见成因写会把少数主机引进死循环。 评审回归十（2026-09-26）：① 台本 `[say]` 让 `ttsText` 成了第二个写稿面，而 `check_reading_traps` 只扫字幕面 `text`——`2020、2026` 配 say `2020—2026` 能过去标点比对（两数之间标点归一为分隔符），`tts_text` 不映射单个 `—`，送合成即 `2020—2026`，命中 FAIL 陷阱「数字区间连字符读成减」而门零报；已改为同扫去标注后的合成面（仅 say 句与字幕面不同），同一陷阱两面都中只报字幕面一次，合成面命中点名「台本 [say]」；② `tts_sample` 为 story 补了逐档 seed 却漏了同属预设合成口径的 `perform_punct`，含 `……` 的试听句 story 小样念 `。`、成片念 `…`；已按档传 `perform`，`--all-styles` 下表演标点档的预处理文本分行回显；③ `tts_progress` 按 mtime 聚簇后墙钟单位变成「一次合成」（块模式约 3 句），输出仍标「每句墙钟」「滚动 30 句」——数值约为真实每句的 3 倍、窗口实覆盖约 90 句，易误读为变慢；已改为簇墙钟 ÷ 簇内句数、窗口按句数取尾部簇（逐句档 180 组随机序列与旧输出逐字节一致）。3 条新增用例在旧实现下全红；14 集语料 pre-TTS 读法陷阱门新旧输出逐集一致（均无台本）。教训：新增一个写稿面（sidecar 覆写送合成文本）时，所有「按文本判定」的门都要重新确认扫的是哪个面；预设新增一项合成口径时，所有复刻合成路径的入口（管线、小样）要逐项对齐，不能只补被点名的那一项；聚合改变统计单位时，标签与窗口语义要随单位一起折算。

**同类问题影响**：14 个存量集仍锁 sunny-steady（用户确认先不动；手工重制时按 references/06「重制存量集」流程切 story + 补台本）。

<a id="I-012"></a>
## I-012：文档谎报上游情感混合行为：向量在场时音频被整个丢弃

**表因**：第三轮实验中 `--emo-ref` + `--emo-vector` 同传（实验服务放行）的输出与纯向量**逐字节一致**（p04/p11 cmp 相同）。

**根因**：上游 `infer_v2_5.py:582-585` 只要给了 `emo_vector` 就把 `emo_audio_prompt` 置 None——音频被整个丢弃。本仓 `tts_server.py` 注释与 `INDEXTTS-2.5-ADVANCED.md` §3.1 均声称「音频仍会以 (1−Σw) 权重混进最终 emovec」，**错误**：`(1−Σw)` 份额实际来自本人 `spk_audio_prompt` 的情感编码（emo_audio_prompt 回落为 spk 自身）。生产端行为无影响（服务本就拒绝同传），但误导调参方向——第三轮实验有一个对照组（「博主语调 × 段落」）实际从未用到博主音频，标签失实。

**定性**：低危文档缺陷（勘误类——生产端行为无影响，但失实断言误导调参方向与实验对照解读）。

**处理方式**：tts_server.py 请求模型注释与 ADVANCED §3.1 勘误（附源码行号与字节级实测证据）；第三轮试听页 #07 的真实配方同步勘误（纯本人音色的段落演绎——这也解释了它音色门全场最稳）。

**后续防范**：涉及上游行为的文档断言须附源码行号锚点；「A 与 B 组合生效」类机制声明，用「同传 A+B vs 只传 A 输出逐字节比对」验证过才可写。

<a id="I-013"></a>
## I-013：流水线缺「写顺」环节：AI 稿件语义与段落断断续续、不按人的阅读习惯组织

**表因**：用户反馈（2026-09-25）：流水线产出的逐字稿、策划案、分镜等稿件语义与段落之间断断续续，不按人的阅读理解习惯（总分总、结论先行、段间过渡）组织，读起来是 AI 写的。

**复现（真实语料只读扫描，negentropy 14 集已发布逐字稿，2303 句）**：书面腔禁词（综上所述 / 值得注意的是 / 首先 / 其次…）**0 处**；逗号或顿号收尾、语义跨到下一行的半句 110 处；冒号收尾、下一行才给答案 81 处；「不是……而是……」42 处；破折号 231 处；9/14 集幕内零空行分段（一幕 20–36 句平铺）。扫描命令与逐集明细见 [docs/research/prose-refinement.md](../research/prose-refinement.md) §一。

**根因**：流水线有「写对」（③ 写作纪律）与「查对」（④ 双重校验），没有「写顺」。④ 易懂性评审的 5 条判据全部是句级局部判据（术语降落、指代距离、抽象连段、金句密度、连读歧义），篇章层（幕内推进、段间衔接、开头的问题有没有兑现）没有任何环节负责；03 的书面腔禁令只管词汇层，而语料证明词汇层早已干净。叠加生成机制本身：自回归逐段生成没有全局篇章规划，段间的承接无人负责。

**定性**：非阻断改进（用户点名启动）。

**方案比选**（详见研究文档 §四）：落位——内嵌子步骤（最小干预）vs **正式阶段**（用户决策采纳：阶段地位显式、有独立的门，代理不会跳过）；插入位置——③↔④ 之间 vs **④ 之后、分镜之前**（采纳：优化对象是已校验稿，只对改动句回跑 ④A；beat 分段直接喂给切镜；④ 不动）vs 分镜之后（否决：破坏句区间与锚句，违反配音「文稿冻结」前置）；执法——**不加内容类机器门**（用户决策；语料证明词表门拦不住真实病灶，结构层无法可靠正则化）。

**处理方式**：新增 `references/05-prose-refinement.md`（四层 pass + 四稿专属规则 + 中文去机器味检查表 + 改动审计与复核），原 05–09 `git mv` 顺移为 06–10；stages.toml 插入 `prose-refinement`（authored、无子命令）；SKILL.md / README / PIPELINE.md / knowledge-map / evals / 脚本文案 / 模板与 frozen 注释中的阶段序号与文件名全量同步；RSI.md 不变量 1、8、11 与对应测试去数字化；新增文档完整性门 `test_spec_references_resolve`；两张架构图重生成。[PR #18](https://github.com/ThreeFish-AI/to-video/pull/18)，commit `c3834c4`。

**后续防范**：① 执法测试与不变量**不写死阶段数量或具体序号**，一律从 stages.toml 推导（本次三条测试与三条不变量都曾写死「9」）；② 规格文件名出现在注释与散文里时，改名必须过 `test_spec_references_resolve`，不能只靠 Markdown 链接门；③ 裸写的 `references/07` 这类简写不在门内，改名时须用 `git grep` 搜出所有「references/ + 两位数字」且后面不跟连字符的写法，人工逐条核对；④ 内容层新规则上线前，先在真实语料上量化病灶，避免给已经干净的层级加门。评审回归（2026-09-26）：① 通过门里的「成文评审 REWRITE=0」在规格中找不到产出它的步骤：第九节只定义了改动句回 ④A 复核，第十节只是勾选表，执行 ⑤ 的代理无法判门。已在第九节补第 3 步「成文评审」：独立子代理只拿规格、改后稿件和改动表，按第三至第八节的具名规则判 REWRITE；给不出规则编号的意见不算。② 改动句复核判 REWRITE 时只写了「按 ④ 修正」，门里却只查 RISKY=0。门改为「成文评审 REWRITE=0 且改动句复核 RISKY=0、REWRITE=0」，与 ④ 同口径，stages.toml / SKILL.md / README / CHANGELOG / evals 与 `prose-refinement--passes` 图同步更新。教训：authored 阶段的 prompt 门没有测试兜底，门里每个判定量都要能在规格里找到「谁产出、按什么判」；引用上游门的判定时，连同上游的放行口径一起引用。二次评审（2026-09-26）：① 第九节的 RISKY 回退按单句粒度，但第四节第 9 条允许在相邻 id 间搬运文本，只回退其中一句会让被搬运的文本丢失或重复，且回退句不再送评审、无环节兜底。已改为：重新分配涉及的几个 id 在改动表合写一行，回退以行为单元整组回退。② scaffold 结尾提示「润色四稿再切镜」与规格时序矛盾（分镜在 ⑥ 才产出），改为润色笔记 / 策划 / 逐字稿后切镜、分镜定稿前回调 ⑤ 第七节。③ 研究文档方案 A 一行残留旧序号「②③⑤」，改为 ②③⑥。教训：规则允许跨单元搬运内容时，回退、复核等补偿动作的粒度必须与搬运的粒度一致；重编号后，研究文档里描述候选方案的旧序号同样要按 `git grep` 圈号逐条核对。三次评审（2026-09-26）：① 第九节第 1 步「在 git 下即以 git diff 定位改动」默认稿件已提交，而新集稿件在 ⑤ 时多半未被 git 跟踪，`git diff` 看不到，复核范围与 RISKY 回退都失去基准。已改为：稿件在 ④ 清零时已 commit 才用 `git diff HEAD` / `git show HEAD:`，否则一律复制到 `$P/.temp/prose-before/`；不拿暂存区当留底（改稿中途再 `git add` 即覆盖），没有留底不得开始改稿；evals #1 的 ⑤ 断言补「改前留底」。② 改动句复核只跑 ④A，而 ⑤ 的话题链改主语、跨 id 搬运正好会让 ④B 的术语降落、指代距离、抽象连段退步，定稿时无环节再核。复核范围扩为「A 节四级判定 + B 节前三条（连同前后句一起看）」，门的字面不变（B 只产出 REWRITE，已含在「REWRITE=0」内），04 规格、SKILL.md、stages.toml 注释、CHANGELOG、evals 与研究文档同步。③ `prose-refinement--passes` 图的输入仍是含分镜的「四稿」，与时序矛盾（分镜在 ⑥ 才产出）：输入改为三稿，顶部新增「⑥ 分镜回调」泳道（定稿 →切镜→ ⑥ 分镜，定稿前回调第七节），复核节点标注 ④A + ④B 前三条；archify showcase 9/9、0 错 0 警、无回折尖刺，visual-check 通过，重导 dark/light PNG，mmd 与 alt 文本同步。④ 新增的 `spec_reference_files()` 与既有 `current_docs_and_code()` 逐项重复，已删除并把知识索引并入后者（反控：向知识索引注入旧文件名即红）。教训：留底、回退这类补偿动作要先确认基准在真实初态下存在（新集 = 未跟踪文件）；上游门拆成 A/B 两半时，下游复核要写明复核哪一半，不能只引半边；修正一处时序表述后，要把同一说法的所有载体（脚本提示、图、alt 文本、规格步骤）一起 grep。四次评审（2026-09-26）：① 第九节第 1 步的留底基准写成 `HEAD`，而 HEAD 在 ⑤ 中途任何一次提交后都会移走：`git diff HEAD` 只剩最后一次提交之后的改动，更早改过的句子漏出 ④ 复核；RISKY 回退用 `git show HEAD:` 取回的也是改了一半的文本。已改为开工前 `git rev-parse HEAD` 记下基准 SHA，diff/show 一律用它。② 第四节第 9 条的跨 id 搬运对已有分镜的集不安全：SKILL.md「润色成稿」路由与第二节第 6 条都允许对已制作的集跑 ⑤，而分镜画面列、场景 `rel(beat,'句id')` / `at()` 时点、archify cue 锚句都按 id 绑定内容，文本搬走后画面比口播早或晚一句，`check` 查不出。已补护栏：分镜已存在时，搬运前在分镜与 `video/src/scenes/` 里 grep 涉及的 id，有画面锚在被搬走的文字上就同步改分镜与场景，或放弃搬运；第十节加一条对应勾选。CHANGELOG 同步。教训：留底基准要钉成不可变引用（SHA），不能用会随操作移动的引用（HEAD、暂存区）；研究文档里否决某方案的理由（这里是「破坏分镜句区间与锚句」），在规格仍允许该情形出现的路径上（已制作集）同样要设防。合并 main（2026-09-26，PR #17 story 配音已合入）：① 本条由 I-011 顺延改号为 I-013，现行文案、测试 docstring、mermaid 注释与 CHANGELOG 同步；② PR #17 新增文案里的 `references/06-tts-voice.md`（tts.py 两处）改指 07，CHANGELOG [Unreleased] 的「重制流程见 references/06」改为 07；③ ⑤ 规格与 story 档衔接：第二节第 6 条改为「逐句档改一句重配一句、story 档改一句重录整块」并补台本 `[say]` 同步义务（去标点全等，否则 build FAIL），第四节「与配音分块的关系」去掉「若采用」假设、写明 beat 首句应是台本块起点，研究文档 §五 同步。教训：并行分支各自预留台账编号时，后合入者合并前要先 `git grep` 对方已占用的编号；对方合入后，本分支里「尚未合入 / 若采用」这类以对方状态为前提的表述要逐条改成现状。五次评审（2026-09-26）：第九节第 5 步与第十节要求 ⑤ 定稿时「`build` + `check` 零 FAIL」，但新集走主路径（④ 后先润色、再切镜）时还没有 `storyboard.md`，`check_script.py` 的主稿完整门遇缺分镜直接退出（`storyboard.md 不存在`，rc=1；临时工作区实测复现），`pipeline.py check` 又在 zh 失败后短路、en 失配句也点不出——代理要么卡住，要么提前写分镜违反时序。已改为按分镜是否存在分流：已存在跑完整 `check`；新集跑 `check_script.py --pre-tts`（时长预算 / 读法陷阱 / 发音标注，实测 rc=0），双语集另跑 `--lang en`（en 门不读分镜，实测点名基线锁失配）；完整 `check` 移到 ⑥ 之后。SKILL.md 速查表 ⑤ 行与「润色成稿」路由、`prose-refinement--passes` 图（定稿节点改「build + 机器门零 FAIL」、⑥ 节点补「全量 check」；archify showcase 9/9、0 错 0 警、9 条边无回折尖刺，visual-check 通过，重导 dark/light PNG）、mmd 与研究文档 alt 文本同步；工具不改（缺分镜即 FAIL 是完整门的既定语义）。教训：规格里点名的每条命令，都要在该阶段的真实初态（新集 = 分镜未产出）下实跑一次；插入新阶段后，下游产物尚不存在，沿用上游门的命令前先查它对缺失输入是否硬失败。六次评审（2026-09-26）：① 第九节第 4 步把研究笔记的改动句也送回 ④A，但 ④A 以 paper-notes 为锚，笔记本身就是 ④A 的事实源，改写后的主旨综述段只能自己核自己，笔记一旦漂移，后续逐字稿复核也以漂移后的笔记为准。已改为：研究笔记的改动句仍做 A 节四级判定，锚点换成信源原文（A 型 `paper_extract.py find`，B 型按 `research/sources.toml` 登记的 URL 回查）；04 规格「输出」节与 CHANGELOG 同步，④A 的判定口径不变，故 `prose-refinement--passes` 图不动。② L1 把调序、补「转」、兑现开头的问题列为可改项，而第二节第 2 条禁止重排与增句、只给拆句 / 并句指了回 ③ 的出路，第十节第一项在 ⑤ 内可能无法合法达成，代理只能违反 id 冻结或在不相邻 id 间搬文本（锚点回查与相邻 id 回退单元都不覆盖）。已在第二节第 2 条写明 ⑤ 对逐字稿只做 beat 分组与相邻 id 间文本重分配，拆 / 并 / 调序 / 补句一律回 ③、连同已做的 ⑤ 改动重过 ④，回来后重新留底；L1 行加指针，第十节 id 集合基准改为「回过 ③ 的以重新留底时为准」，CHANGELOG 同步。③ 第二节第 5 条仍无条件要求「改完必须重跑 `check`」，是五次评审在第九节修掉的同一问题的残留载体，改为「按第九节第 5 步重跑机器门」，并注明复述门只在分镜与场景已存在时触发。教训：规格让某个事实源本身可被改写时，复核锚点必须上溯到它的上游，不能以它自己为锚；某一层 pass 的「改什么」若与护栏冲突，必须在护栏里给出合法出路，否则验收项形同虚设。 七次评审（2026-09-26）：① SKILL.md「润色成稿」路由写成「`check`（尚无分镜时改跑 `--pre-tts` 门）」，路由壳里反引号命令默认指 `pipeline.py` 子命令，照抄成 `pipeline.py check --pre-tts` 会被 argparse 拒收（实测 `unrecognized arguments`，只有 `check_script.py` 认这个 flag）。已改为直写 `check_script.py --pre-tts`，05 第十节同一写法一并对齐。② `tests/test_docs_paths.py` 两处 docstring 仍用重编号前的简写（「与 07 命令闭环矛盾」「09 规格…该事实条在 07」），改为 08 / 10 / 08；`test_spec_references_resolve` 只认带文件名的完整写法，这类简写正是后续防范第 ③ 条所说的门外盲区。③ 05 规格参考文献 [24] 只给站点根域名，换成 Zeigler 教材 §9.1 的完整页面 URL（已核对该页确有「现在时、主动语态、只写看得见听得见的」依据）。教训：flag 只属于某个脚本时，文档里要连脚本名一起写，不能挂在另一条命令后面；引用 URL 要落到具体页面，核对时顺带确认该页支撑规格里的那条论断。八次评审（2026-09-26）：CHANGELOG「Breaking」第 2 条把旧代集的登记面写成 `[[skeleton.drift]]`。drift 是按「集 × 文件」钉指纹的特有偏离豁免，14 个存量集要为 5 个 frozen 文件逐条登记（至多约 70 条）；整组停在旧代应登记一组 `[[skeleton.generation]]`（skeleton.toml「骨架分代」：一次模板升级 = 一代；`verify_skeleton` 的 I1/I2 均认 `generation_hit`，半同步集报 GENERATION-MIXED）。已改为 generation，并注明 legacy 的旧指纹从 `verify_skeleton` 报告里取。教训：写迁移指引时，逃逸口要按它在机制里的语义选（代际滞后 → generation，特有偏离 → drift），不能按名字像不像来选。九次评审（2026-09-26）：`tests/test_stages.py` 的 `ORDINALS` 注释称覆盖「20 以内」，字符串却只到 ⑫——阶段数过 12 时 `test_stage_numbers_align_spec_files` 在 `ORDINALS.index` 抛 ValueError，`test_ordinals_are_a_contiguous_run_from_one` 则把正确的声明误报为「无重无缺」违规，等于在刚去数字化的测试里又藏了一个写死上限。已补齐为 Unicode 连续码位 ①–⑳（U+2460–U+2473），注释同步。教训：去数字化时，推导所依赖的查表本身也是上限，要么覆盖到符号集的自然边界，要么在注释里写明真实上限。二次合并 main（2026-09-26，PR #19 story 块合成回归七~十已合入，未占用新台账号）：CHANGELOG [Unreleased] 的 story 条目两侧都改过，取 main 新版正文、保留本分支的「重制流程见 references/07」；其 TTS 规格改动随改名识别落入 `07-tts-voice.md`，新增文案无旧规格指针。

**同类问题影响**：negentropy 已发布集的 frozen 骨架注释指针会落后于模板（md5 变化、`verify_skeleton --strict` 报 STALE），仅注释差异、行为零改动，按 CHANGELOG「Breaking」第 2 条自适配；PR #17 先于本条合入 main（`3b1607a`，占用 I-011/012），本条合并 main 时由 I-011 顺延改号为 I-013（合并前的 commit message 仍写 I-011，以本台账为准）；其 TTS 规格改动随 git 改名识别自动落入 `references/07-tts-voice.md`，I-011 / I-012 两条台账里的 `references/06` 指当时的 TTS 规格（现 07），按历史记录保留原文；尚未发版的 CHANGELOG [Unreleased] 与现行文案里的同类旧指针已随本次合并改为新编号。

<a id="I-014"></a>
## I-014：多音字候选报告非门且无语义消歧：高危读音零拦截直到终渲才靠人耳发现

**表因**：jev-decision-model-video v1（negentropy `37692b45d`）终渲后发现全片 26 处「行(háng)」被 TTS 读成 xíng（修复提交 `8974c2f3f` 标 27 处 HANG2：26 处 v1 位置 + 1 处 v2 改写新增句）——`check_script.py --pron-candidates` 是非门报告（exit 恒 0），`POLYPHONE_CANDIDATES` 仅按「字符在场」列两种候选读音、不做上下文消歧，全片零拦截；PRON-GLOSSARY 台账仅 1 条已确认记录（英文专名 Context），03 规格的纪律是「确认读错才回填台账」——纯被动、无预防，系统性读错只能等终渲后的人耳。

**复现（修复前）**：对含 `每一行都要重新算。` 的最小工程跑 `check_script.py --pron-candidates` → 输出仅「银行/一行代码 háng · 行走/运行 xíng → 若听出错读：`<行|HANG2>` / `<行|XING2>`」，exit 0。真实语料对拍：把 jev 集 v2 稿（negentropy `8974c2f3f`，分支 ThreeFish-AI/jev-video-remake，经 negentropy 的 PR #1176 合入 feature/1.x.x 于 `57987b28b`；27 处 `<行|HANG2>` + 1 处 `<行|XING2>`）剥掉标注模拟 v1——语义规则表在这份语料上命中 27 处 HANG2，与专家标注集逐句对应；对真 v1（`37692b45d`，未标注）直接命中 26 处，除 v2 改写新增句 p0-20 外逐一对应。全 14 集存量对拍（negentropy feature/1.x.x@`95f5a532e`）51 处命中、全部 HANG2，以「一行+量词」（一行日志/一行字）与「行业」语境为主，每集 ≤9 处（origin@`57987b28b` 已漂移为 15 集 58 处）。

**根因**：① `pron_marks.py` 的候选表是纯「字符存在→列双候选」报告；② `check_script.py` 的 pron-candidates 子命令 exit 恒 0，不参与任何门禁；③ 03 规格发音标注节的纪律只写了「确认读错才回填台账」，没有区分「字典级确定读音的高危面」与「歧义候选面」——前者的标注时机应是写稿阶段而非事后；④ 台账作为唯一证据入口没有反哺机制的通道。

**定性**：非阻断改进（发现集已由内容侧修复；机制缺陷是防线缺位，同类错读在每集都可能复发）。

**方案比选**：规则面宽度三选——A 仅 行→HANG2 单向（采纳）；B 行 双向全量（HANG2+XING2 词表）；C 全部 9 个候选字都配语义规则词表。实测校准否决 B/C：v1 全片 36 个「行」中 26 处实证错读（háng 向）、其余 10 处 xíng 向语境专家仅防御性标了 1 处（放行 p6-39）——**xíng 是 TTS 的默认倾向**（错读方向恒是 háng→xíng），给默认读对的方向设规则只会产出批量冗余标注（B 要多标 9 处、C 更多），门退化成噪声然后被绕开。规则入表纪律沿用 READING_TRAPS 的「先探针后成门」：某字经试听证实系统性读错后其高危方向才入表（台账是证据入口）。门粒度二选——句级「句中有任一标注即过」被否决：同句「银行已标注 + 每行未标注」会放过第二个 occurrence，按 occurrence 粒度判定（标注几何与 `strip_marks` 剥离几何逐字符对齐）。已标注 occurrence 即便读音与推荐不同也不拦：语义规则是建议不是权威，作者的不同标注是合法异议（规则表本身可能错）。

**处理方式**：分支 `ThreeFish-AI/rsi-014-015-pron-gate-and-layperson-check`（[PR #20](https://github.com/ThreeFish-AI/to-video/pull/20)）。① `pron_marks.py`：`POLYPHONE_CANDIDATES` 每字扩 `semantic_rules` 字段（`(正则, 推荐读音)`，正则必须含本字、覆盖判定按「匹配区间盖住 occurrence」，三条结构门测试钉住）；新增 `semantic_missing()` 纯函数——occurrence 粒度语义消歧，规则命中而无任何标注 → 建议清单；规则只挂 行→HANG2（三条正则：复合词/量词/`的行`，均带负面预查防 一行人/类行为/的行程 误收）。② `check_script.py`：`--pron-gate` flag 把「规则命中而未标注」升为 FAIL 门（缺省仍为报告；与 `--pre-tts`/`--term-density`/`--lang en` 互斥）。③ 03 规格发音标注节补「高危多音字（语义规则命中→建议标注）写稿阶段标好，不要等试听」。④ PRON-GLOSSARY 加「语义规则速查」节（由测试从 `POLYPHONE_CANDIDATES` 渲染钉住，与代码同源不漂移），候选纪律改为两段式：规则命中写稿即标、无规则依据不预防性标注。⑤ 回归测试 `tests/test_pron_gate.py`（CLI 门：不加标注 FAIL / 加标注过 / 作者异议不拦 / 报告面保持非门 / xíng 向零误报 / 互斥）+ `test_pron_marks.py` 扩语义面（规则锚本字、读音合法、速查同源、occurrence 精度、多字词标注覆盖、作者接管）。

**后续防范**：语义规则宁缺勿错——错规则会把可能读对强推成必然读错（上游丢弃原字无兜底）；新规则须有试听/探针证据再入表，入表同 PR 必须带正反控用例（正例：该语境会被推荐；反例：默认读对的方向零误报）。门的退出码语义不可混：报告面（候选注意力）与门面（FAIL）分 flag，互斥执法。文档里的规则速查表必须与代码同源钉住（测试渲染比对），手抄表必漂移。评审回归（2026-09-28）：① 规则误报面——`的行` 预查缺 xíng 复合词续字（的行文/行事/行踪/行李/行星/行进 全部误报 HANG2，`--pron-gate` 对正确稿 FAIL 并指示加必然读错的标注），量词面 `同`/`前一?`/`后一?` 前缀与 行为/各行其是 续字误收（结伴同行/前行/这一行为/三思而后行）；「xíng 向零误报」只在已扫 14 集语料上成立、泛化为假。已收紧：`的行` 预查扩 事文踪李星进、量词续字预查补 为/其、`同行` 只收实证形态 `同行(?=的)`（jev p3-19）、前/后 前缀删除（前一行/后一行 由裸 `一` 覆盖）；**行动 歧义（一行动字 háng vs 这一行动 xíng）局部正则不可分，按实证取 háng、预查不排除 动**——收紧后 14 集仍 51 处、jev 27/27 不变（对拍复验）。教训：「零误报」类声称必须写明语料边界；黑名单是开放集，对抗样例（常见 xíng 复合词枚举）须与正控同 PR 入测；同一字同一读法在多条规则里立场必须一致（改前「这一行为」经 一 前缀命中而「的行为」被 的行 预查排除，自相矛盾）。二次评审（2026-09-28）：① 黑名单仍漏 驶/使/医/善/贿（的行驶/的行使/的行医/的行善/的行贿 误报）——已补；② 量词面续字集与 `的行` 黑名单对齐（改前 的行星 排除而 某行星 命中，同一复合词两条规则判决相反——已统一为同一份续字集，唯 业 不入量词面：各行各业 是真 háng；一行文字 类真 háng 漏报为对齐的镜像代价、落回候选面）；③ `同行(?=的)` 的 tóngxíng de（同行的伙伴）歧义面成文。收紧后 14 集仍 51 处、jev 27/27 不变（对拍复验）。教训：续字黑名单一次列全并两条规则共用同一份，不各改各的。② 引文失实——negentropy#1173 实为画面去复述、与 HANG2 标注无关，27 处标注真源是 `8974c2f3f`（分支 ThreeFish-AI/jev-video-remake，经 negentropy#1176 合入 `57987b28b`）；「~30 处」无任何提交/台账出处（真 v1=`37692b45d` 规则命中 26 处，27=26+1 处 v2 改写新增句）；「现稿已标注」未钉版本；行→HANG2 未按自立的「台账是证据入口」入台账。已全部勘误钉 SHA 并补台账证据行。教训：引文落笔前跑一手核验（`gh pr view` + `git log -S`）；立规与执行必须同 PR 闭环。③ 门面缺陷——`--pron-gate` 把非法标注当有效作者接管放行（rc=0 假绿）；`--json`/`--check-scenes`/`--check-motion` 在 pron 面被静默丢弃；zh-only 报错点名用户未传的 flag；速查表同源测试单向（文档多脏行不红）。已修：门面先跑 `validate` 非法即 FAIL（报告面点名不判死、维持退出码恒 0）、互斥对称化并按实际 flag 点名、速查表改双向集合断言。教训：「已标注=接管」类前提要先校验前提本身；新门面的互斥矩阵要一次列全——静默丢弃等于门没跑却让人以为跑了；同源测试要双向（存在 + 无脏行）。

**同类问题影响**：14 集存量对拍（feature/1.x.x@`95f5a532e`）51 处规则命中（全部 HANG2），均为已发布成片，本仓不改其内容；各集重制/重配音时跑 `--pron-gate` 即可逐处补标（jev 集自 negentropy origin/feature/1.x.x@`57987b28b` 起已标注 27 处、门过 0 命中；更早的 #1172/#1173 版 0 命中系全片无 háng 语境，并非已标注）。英文专名（CMU 通道）不属本门范围——句尾英文词读法按既有「标注兜底、不赌采样」纪律走 PRON-GLOSSARY 台账。

<a id="I-015"></a>
## I-015：④B 易懂性检查全是句级局部判据：解释存在≠解释到达时观众还在线

**表因**：jev-decision-model-video v1 过了 ④B 五条全检（术语降落/指代距离/抽象连段/金句密度/听觉友好），普通观众反馈「一脸懵」——三个名词系统（集中度/门槛/计费单位）全部「先用后讲」：每个术语首现时旁边都有「解释」，但解释本身又用了未解释概念（递归不自懂），且解释常在术语已承担载荷**之后**才到达。

**根因**：④B 五条全是句级局部判据——①「前一句**或后一句**内有解释」允许解释迟到（载荷已压在未解释的词上，观众已掉线）；②只检查「解释存在」，不检查解释本身是否可懂（比喻建立在另一个未解释概念上 = 零信息）；③无密度预算（一个 beat 塞三个新术语，逐个解释也来不及）；④无消除路径（超载时不知道该拆 beat 还是换白话）；⑤无机器面（密度可机判的那半没人算）。

**定性**：非阻断改进（评审判据缺位；机器面 WARN 级，不新增 FAIL 门）。

**处理方式**：分支 `ThreeFish-AI/rsi-014-015-pron-gate-and-layperson-check`（[PR #20](https://github.com/ThreeFish-AI/to-video/pull/20)）。① 04 规格 B 节在既有五条后追加「外行瞬时理解三判据」：**解释可懂性**（递归一层检查——比喻不能建立在另一个未解释概念上）、**先释后用**（术语首次承担载荷——参与因果/触发动作/被比较——时解释须已在前一句出现，不能靠后一句补救）、**密度预算**（每 beat 新术语 ≤2、每幕 ≤8，超出拆 beat 或白话替代）。② `check_script.py` 新增 `--term-density`（WARN 级）：逐 beat 统计**首现术语**个数、逐幕汇总；中文术语经 `--terms` 逗号清单显式声明（④B 评审员圈定后喂入——机器分不出「集中度」是不是术语，声明优于猜测）+ 拉丁字母词自动面（≥2 字符 token，casefold 归并）；beat 边界读 `build_narration.py` 新派生的 `beatStart` 键（幕首句与幕内空行后首句落 True，`>` 备注行不断 beat——与 03 格式契约「幕内空行 = 一个 beat」同源），旧版 json 缺该键时 beat 级点名跳过、幕级照跑；`--pre-tts` 模式同样可跑（④B 评审时分镜未写）。与 `--pron-candidates/--pron-gate/--lang en` 互斥。③ 03/05 规格里「分段不影响派生物」的旧口径同步改写（分段现落 beatStart 标记，仍不影响配音/字幕/时间轴）。④ 测试：`test_build_narration` 黄金更新 + beatStart 边界用例（备注不断 beat/连续空行/换幕）；`test_check_script` 新增 6 条密度测试（beat 超载/幕超载/预算内静默——同时钉住拉丁字母自动面/无 beatStart 降级/`--terms` 单独用大声退/pre-tts 模式）。

**后续防范**：易懂性判据升级为「解释到达时观众还在线」——评审术语首现时先问三个问题（解释自己可懂吗/载荷前解释到了吗/这一 beat 还有几个新词）。密度门的术语清单由评审员声明，机器不猜术语（猜错的密度门比没有门更糟：噪声会淹没真信号）。beat 边界以 narration.md 的空行为 SSOT（经 build 的 beatStart 派生），不得在消费者里另写 md 解析器。评审回归（2026-09-28）：① 密度门——`--terms` 子串匹配与拉丁自动面对同一 token 双计（声明 AI 命中 OpenAI 内嵌子串且 openai 再计、门槛/高门槛 同处双计），声明词全片零命中静默（圈词与稿子措辞失配时该术语系统的密度门无声失效）。已修：拉丁声明词整 token 匹配、中文声明词重叠最长优先占位、零命中点名 WARN；补幕级 at-8 预算边界反控（恰 8 静默）。教训：计数类门的匹配语义必须定义 token 边界——子串计数天然双计；「门没测到」与「测了合规」必须可区分。二次评审（2026-09-28）：被更长声明词占位命中（门槛 ⊂ 已命中的 高门槛）不算「全片未命中」失配——改前 WARN 会把评审员引向「稿子没写门槛」的错误结论，已按占位关系豁免。② 口径面——build 注释 05 规格指针写错章节（第八节实为去机器味表，beat 规则在第四节第 8 条）；「无台本⇒逐字节一致」旧声明被 beatStart 无条件落键证伪未同步（两处已收窄为「除该键外逐字节一致」）；台账 7 条密度用例实为 6 条；PIPELINE 脚本表未登记两个新 flag。已修。教训：新增派生键时 grep 全部「逐字节一致/零波及」类既有声明；测试计数以 `--collect-only` 实测为准。

**同类问题影响**：`beatStart` 是 narration.json 的**新增**派生键——旧版 json 不含它，`--term-density` 幕级照跑、beat 级点名跳过；存量集重跑 build 即得（配音/字幕/时间轴零波及，tts 摘要只算文本）。04 规格「输出」节的改动句复核口径（A 节 + B 节前三条）未扩到新三判据——新三判据在 ④B 主体评审执法，⑤ 改动句复核是否纳入待下一集实证后再议。

<a id="I-016"></a>
## I-016：依赖版本策略缺位与渲染引擎/CAD 资产选型悬置

**表因**：用户提出（2026-09-27）：① 本技能所涉依赖的使用版本未优先指定到最新版（如 Remotion 模板钉 4.0.512），且每次使用时无「直接用最新版」的提醒；② HyperFrames 与 Remotion 的取舍、text-to-cad 是否引入作为 3D/2D 建模工具，两项选型悬置待调研。

**根因**：模板 `assets/video-skeleton/video/package.json.tmpl` 混排钉版——`remotion`/`@remotion/cli` 用 `^4.0.0` 而 `layout-utils`/`media` 精确钉 4.0.512，在 Remotion「全家桶版本严格一致」的官方硬约束下，`pnpm update` 会让 ^ 组分叉触发版本不一致错误；且「优先最新稳定版」从未成文（版本指引只指向 README 地板 pnpm ≥ 12 / Node ≥ 23.6，模板钉版会被读成停留旧版的许可）。选型侧：渲染引擎证据停在 negentropy 2026-09-04 调研（HyperFrames 0.8.27），未随上游三个月演进复核；text-to-cad 从未评估。

**定性**：非阻断改进（用户点名启动）。

**方案比选**（详见 [docs/research/dependency-policy-and-asset-tools.md](../research/dependency-policy-and-asset-tools.md)）：版本策略三案——混排现状（否决：update 后分叉）/ 全 caret（否决：静默漂移击穿 structured 门）/ **全精确钉版 + 追新协议（采纳）**，「最新版优先」由协议而非说明符语法承担。HyperFrames 复核（2026-09-27：0.8.79 / 53.4k★ / Apache-2.0）结论维持 negentropy 既定 B 轨单集试点观望：不替代（静默失败模式 + pre-1.0 API 漂移 + 负向知识清零成本）、不共用双引擎（击穿时序 SSOT 与骨架字节门体系）；触发器增补「1.0 + API 稳定承诺」「Remotion 5.0 license 收紧」。text-to-cad 三案——常驻依赖（否决：交集极小 + 70–80MB + cadgen 高频 churn）/ 固化子步骤（否决：低频需求设常驻流程面）/ **按集 opt-in 独立工具（采纳）**：仅装 cad 单 skill，GLB-only 零转换链直通 GLTFLoader，宪法与 md5 验收照旧（宪法 1 对 CAD 资产的放宽口径见 08「宪法适配」条）。

**处理方式**：模板四包统一精确钉 4.0.529（撰写时最新稳定版）+ lockfile 重生成（js-yaml 安全 override 保留）；`references/PIPELINE.md` 新增「§九 依赖与版本策略」（SSOT）并在 §七 补复核结论一句；提醒面四处——SKILL.md（工作流第 5 步注释 + 关键不变量一条）、`scaffold.py` 建集结尾动态打印模板钉版与 `npm view remotion version` 对照命令、08 命令闭环注释、README 前置依赖表地板注；08 事实条 Remotion 5.0 触发器补两则（numberOfSharedAudioTags 默认将改 0、license 复读）并新增「外部 CAD 资产（可选 opt-in）」小节（SKILL.md「相邻技能协作」cad 行同步登记）；研究文档与 knowledge-map 登记；CHANGELOG [Unreleased] Breaking 节给存量集自适配指引（generation vs drift 两口径）。[PR #21](https://github.com/ThreeFish-AI/to-video/pull/21)，commits `a48df28` / `15a961e` / `945face`。独立核验子代理四门全过（2026-09-27），其建议已并入：新增 test_template_pins_remotion_family_exact_and_identical 机器门、08 宪法适配补相机纪律半句、CHANGELOG Breaking 节标题涵盖 I-013/016

**后续防范**：① 新增任何依赖须同时给出「查最新」的一手命令与追新口径；Remotion 家族（按依赖表实际集合，不写死包名）钉版一律精确且整组一致，禁止混排说明符。② 外部工具选型结论必须带数据快照日期与再评估触发器；上游 pre-1.0 的结论有效期以触发器为准，不写「永久结论」。③ 对抗性复核推翻过的表述（动机叙事、可伪造的输出元数据、API 归属错误）不得回流正文。评审回归（2026-09-27）：① 新增的 `test_template_pins_remotion_family_exact_and_identical` 先按精确版本号过滤再判「只剩一个版本」，带 `^`/`~` 的值被滤掉不参与判定——只要四包中有一包精确钉版，main 上的原混排形态（remotion/cli `^4.0.0` + 另两包精确）照样通过，门恰好放行它要防的病灶。已改为先断言四包全部精确、再断言版本全等；正控（当前模板）绿，三则反控（原混排 / 三包 caret / 全精确但版本不等）全红。② 研究文档方案 C 判定栏「与 go mod vendor 式治理同构 [3]」引的是 Remotion License 页，撑不起该类比；改指 skeleton.toml 文件头的原文依据，[3] 挪到 §2.2 的 Remotion 许可陈述上。教训：「全部满足 X」的断言不能写成「过滤出满足 X 的再计数」——过滤会吞掉违例；新门必须用被修复前的真实病灶形态做一次反控。引文编号改动后逐条核对「引用处 ↔ 条目」双向对应，不能只查条目存在。二次评审（2026-09-27）：① `scaffold.py` 结尾的钉版提示读渲染后的 `video/package.json`，而 `--title` 原样插进 description——标题含 ASCII 双引号时产物不是合法 JSON，scaffold 在全部文件落盘后 traceback 退出（rc=1，其后提示被吞；改前同输入 rc=0）。改读渲染前的 `package.json.tmpl`（钉版本是模板属性），新增 `test_scaffold_pin_hint_reads_template_not_rendered_output`（改前红、改后绿）；标题未转义即插进 JSON 属既有问题，不在本条范围。② §九「同系列续集跟随该系列版本」在门上两头不成立（沙箱 `verify_skeleton --strict` 实测）：首集追新登记 drift 后，续集停在模板版 rc=0 放行（系列里仍有一集等于模板指纹时 I1 参照系取模板）；续集照做却不另登记则 I2 STALE（drift 按「集 × 文件」登记）。§九改为续集逐集登记 drift，并如实写明此时系列内一致靠人工核对；新增 `test_family_bump_needs_drift_per_episode` 钉住逐集登记路径，CHANGELOG 与 scaffold 提示同步。③ §九「四包整组」只覆盖模板四包，08「3D 点缀」路径会让单集自加 `@remotion/three`（对 remotion 的 peer 精确锁定），按字面追新会留下旧版、造成全家桶分叉；改为「该集 package.json 里全部 `remotion` / `@remotion/*` 整组」，CHANGELOG 同口径。教训：提示类代码只读机制侧的真理源（模板），不读掺了用户输入的渲染产物；写追新/迁移协议时，要沿门的真实判定路径（参照系选择、登记键粒度）把每一步实跑一次，不能凭直觉宣称「门执法」；「整组」类约束按该集实际依赖集合表述，不按模板的静态集合表述。三次评审（2026-09-27）：① 08「外部 CAD 资产」的宪法适配条写「三条宪法同样生效」，但该节适用条件恰是「只做直角体」词表表达不了的时候——齿轮/轴类 CAD 几何自带曲面，启用即违反宪法 1，适配清单却只交代了颜色/光照/相机，照办的代理要么拒绝该路径、要么违规而不自知；研究文档 §3.3 与 CHANGELOG 还把三条宪法概括成「几何进 CAD、颜色归 theme、零光源」，与 08 原文（直角体/相机/读色）编号对不上。已改为「宪法 1 按边界放宽：曲面只许来自 CAD 模型、手搭仍守直角体词表，母题独占约束（圆被不变量母题独占的画面不出曲面体）照旧」，三处概括同步，并补一句 GLTFLoader 默认 MeshStandardMaterial 在零光源下渲染为黑——覆写材质是启用前提而非可选项（防代理见黑加灯、反向违反宪法 3）。② 钉版门 `test_template_pins_remotion_family_exact_and_identical` 写死四包，模板日后新增 `@remotion/*`（如 `@remotion/paths`）即对混排失明——恰是二次评审教训③「整组按实际依赖集合」所防形态在测试自身的复发。已抽 `remotion_family(deps)` 按依赖表实际集合取（含「家族非空」断言），追新正控的整组改版同用该函数；反控重跑：正控绿，三反控（家族新成员带 `^`——旧写死四包的门对此 GREEN、全 caret、精确但不等）全红。教训：转述他人规约（宪法、门、协议）时逐条对照原文编号，不自造摘要——摘要一旦换词，执行方就多出一套互相矛盾的口径；「整组」约束的执法面（测试）与立规面（协议正文）必须同取「实际集合」，写死名单的执法会让立规随时间失真。四次评审（2026-09-27）：① 本条后续防范①「一律……四包整组一致」自身写死四包，恰是三次评审②所防形态在台账立规语句的残留——执法面（`remotion_family`）与协议正文（§九）均已随二次评审③/三次评审②改为实际集合口径，唯独此句未同步，模板日后新增 `@remotion/*` 时按字面即失去约束。已改为「（按依赖表实际集合，不写死包名）……整组一致」。教训：修「写死名单」类缺陷时，把同口径的全部载体 grep 一遍（测试、协议正文、台账立规语句一并）——漏掉立规语句会让同一条目内的教训自相矛盾。五次评审（2026-09-27）：① `remotion_family` 的「实际集合」只覆盖包名轴、漏了依赖节轴——devDependencies 里的 `@remotion/*`（规范位置即 devDeps 的 `@remotion/testing` 等）会同时逃过钉版门与追新正控，恰是三次评审②所防形态在另一维度的复发；已改为收整份 package.json（两节并扫），正控整组改版按节就地更新。② 追新正控探针写死 4.0.999，模板追平该值时 update 变 no-op、断言以一份全绿 stdout 假红且无线索指向版本碰撞（沙箱复现）；已改为模板钉版 patch+1 推导，与钉版永不相撞。③ 08「整库含 13 个制造域 skill」比其自引事实源（研究文档写 13–14）更精确且无来源支撑，若实为 14 即事实错误；08 已对齐 13–14。④ 本条「提醒面四处」括注混入 cad 行，与 CHANGELOG/研究文档同清单（SKILL.md 只列两项、cad 行归 CAD 功能条目）不一致，且该行是装配指引、无版本提醒语义；已移入 CAD 分句。教训：转述规约的执法面按规约的域取整（整份 package.json），不按现状已实体化的面取；测试魔法字面量与被测事实存在可撞值域时，从事实源推导或断言不相撞；下游摘要不得比自引事实源更精确——未核实的精确化即事实风险。六次评审（2026-09-27）：① 五次评审①把 `remotion_family` 扩成两节并扫时，合并 `{**dev, **deps}` 在同名家族包两节并存且取值不同时静默保留 dependencies 一节——devDependencies 的 `^`/异版说明符被遮蔽，钉版门对跨节混排失明（npm/pnpm 均接受跨节同名 manifest，搬节忘删残留即触发；改前以 devDeps 残留 `^4.0.0` 的合成 package.json 实测，全精确 + 全等断言照样通过）。已改为同名两节取值不同即 ValueError（同值重复条目照常收编），新增反控 `test_remotion_family_rejects_cross_section_duplicate`。② 研究文档 §2.1「近 4 天 7 个 patch」与 npm registry time 字段实测不符：0.8.69–0.8.79 共 11 个 patch 发布于 09-24–09-26 三个日历日（任何锚定快照日的 4 天窗口 ≥10 个），「7」只匹配约 2.2 天的窗口且**低估** churn——该数字支撑「pre-1.0 API 漂移风险真实」结论与再评估触发器的节奏判断；已改为有源计数「09-24–09-26 三个日历日连发 11 个 patch（0.8.69–0.8.79）」。③ 参考文献 [6] 把 "Remotion's bet is React components; HyperFrames' bet is plain HTML" 归属到所链对比页，而该页 HTML 与上游 .mdx 源均零命中（该句逐字出自仓库 README 的同名对比节）；引语已移入 [4] README 括注，[6] 换为该页逐字可查的原有措辞（"One pure function of the frame number, no timeline to register, no contract to get subtly wrong"）。教训：多节视图合并前先判同名键冲突，静默遮蔽会让执法面对自己刚扩的域失明；快照类计数与直接引语落笔前对一手源逐字核对（registry time 字段 / 页面与源文件双查），不以转述或记忆为源。七次评审（2026-09-27，外部评审实证复核）：① §九总则「仓内出现的一切版本号只有两种身份」是排他性列举，而 `.pre-commit-config.yaml` 的 ruff rev v0.14.5 是第三种身份（执法工具硬钉自身）——钉版原因此前只存于维护者个人记忆、仓内零沉淀，按总则「都不是停留在旧版的理由」逐字追新的代理会顺手升 rev 致 lint 大面积红（0.16.7 实测：扫描面 77 处 noqa 误报 RUF100 62 处，0.14.5 全绿）。已在 §九 加唯一例外括注、`.pre-commit-config.yaml` 头注释沉淀钉版原因与升版判据（`ruff==<new>` 全量 lint 零误报才动 rev），CHANGELOG 同口径。② 参考文献 [5] 只给站点根域名且所注页面名非根级路径——rules-and-anti-patterns 实际位于 /prompting/、rendering 位于 /guides/，按条目页面名拼根级路径 404，读者无法直达 §2.2 两条承重引语的一手页面；已落两个完整 URL（llms.txt 索引 + 200/404 实测）。③ §3.1「7 周 37 版」与 PyPI time 字段不符：首发 08-11、末版 09-21、间隔 41 天 ≈ 5.9 周（算到快照日也仅 6.7 周），「37 版」「09-21」属实；已改「08-11–09-21 共 41 天 37 版」——恰是六次评审②同标准的漏网形态。教训：「一切 X」类排他性总则落笔前先 grep 仓内全部同类载体（版本号不只模板与 README 两处：pre-commit rev、CI action 版本皆在其列），例外须与规则同处沉淀并写在钉版所在文件；同一文档已立的计数/引语核对标准要对后续新增段落同等执行，不能只回扫被点名的那一处。八次评审（2026-09-27，外部评审实证复核）：① §3.3 否决行括注「playwright+chromium 已因 QA 预装」归因失实——QA 抽帧（qa_frames.py）走 `pnpm exec remotion ffmpeg`，全文无 playwright；全仓唯一 playwright 消费者是 archify 录制（record_archify.py，Stage ⑥/⑧ 图示资产路径），且经 `uv run --with playwright` 按需解析（README 前置依赖表明言「按需取依赖，无需预装环境」）、以 channel="chrome" 启动系统 Chrome 连 chromium 下载都不触发，「预装」双重失实；已改「playwright 非预装：archify 图解录制同经 `uv run --with playwright` 按需解析，浏览器启动系统 Chrome」。② 参考文献 [8]「PyPI license 元数据缺失，MIT 经仓库 API 确认」前半句可证伪——pypi.org/pypi/cadgen/json 的 info.license 固为 None（旧式文本字段确缺），但 license_expression='MIT'（PEP 639；实测首发 0.4.1 起各版本均带、按版本不可变），项目页侧栏据此显示 MIT；已改「license_expression: MIT——PEP 639 元数据，项目页据此显示」。教训：仓内机制归因（谁拉入哪个依赖）落笔前 grep 全仓消费者并对照 README 安装口径，不凭「该环节大概在用什么」的印象为源；「元数据缺失」类断言先查新式字段是否已取代旧字段（PEP 639 license_expression 取代 license 文本/classifiers）——旧字段为空不等于元数据缺失。九次评审（2026-09-27，外部评审实证复核）：① 七次评审①给「一切版本号只有两种身份」补 ruff 唯一例外时的载体清点（点名 pre-commit rev 与 CI action 版本）漏了模板 `video/pnpm-workspace.yaml` 的 `overrides: js-yaml '>=4.3.2 <5.0.0'`——上界是文件头注释明言的「限 <5 避免 major 跳跃」成文停留理由（父包 cosmiconfig 声明 ^4.1.0、npm 最新已 5.x），既非快照非地板亦非 ruff 例外，与总则「都不是停留在旧版的理由」直接文本冲突；该文件属 frozen 档随每集复制，逐字照办会把 GHSA-2883-xcg3-v3hh 审计得出的安全封顶当作总则宣称不存在的「停留理由」顺手摘除。已把「唯一例外」改为例外并列两条（ruff 硬钉 + js-yaml 封顶，原因各自沉淀在被钉文件头注释，解除上界须先确认传递链兼容并过渲染回归），CHANGELOG 同口径；按版本约束语法全仓复扫（overrides/resolutions/engines/packageManager/.nvmrc/pyproject）确认无第四种载体。教训：排他性总则的载体清点不能只按点名枚举（pre-commit rev、CI action）——枚举本身就是写死名单，要按版本约束语法全仓 grep 后再落笔，与四次评审「写死名单」同病灶的另一形态。十次评审（2026-09-27，外部评审实证复核）：① 七次评审①沉淀的钉版头注释写「最新版（0.16.7 实测）」，但 PyPI time 字段实测 0.16.8（2026-09-16）/0.16.9（2026-09-24，当日 latest）均先于注释落盘（d803cac，2026-09-27）——实测当天 0.16.7 已落后两个版本，「最新版」的主语与实测版本错位；§九 例外①以同口径指向该注释，读者会误以为当前最新版已验证过误报。已以 0.16.9 复测（`uv run --with ruff==0.16.9` 全量 lint：RUF100 仍误报 62 处，与 0.16.7 同数；0.14.5 全绿对照同步复现）后把注释改为「最新版（0.16.9 实测 62 处，2026-09-27；0.16.7 同数）」——钉版依据对真实最新版成立，措辞与事实对齐。教训：「最新版」这类随时间漂移的主语，落笔时须钉住「实测版本 + 当日是否确为最新」双要素（对 PyPI time 字段核一次当日 latest）；实测解析通道（uv 缓存等）可能给出落后于 registry 的版本——「实测到的版本号」≠「最新版本号」，两者错位时「最新版」主语即是事实错误，恰是六次评审②「快照类计数对一手源逐字核对」同标准的漏网形态。

<a id="I-017"></a>
## I-017：IndexTTS 长跑可把统一内存拉爆致系统卡顿：MPS 水位线缺位

**表因**：用户提出（2026-09-28）IndexTTS 合成会把 M4/24GB 统一内存吃满导致整机卡顿，问能否限制显存预防。既有同族症状：长跑数十分钟后合成全 500 而 `/health` 假绿（`tts_server.py` 「MPS 长跑泄漏对冲」注释实测 ~40 分钟击穿 30 GiB、VOICE-CLONING §七既有记录；I-002 曾把 empty_cache 移入 finally 对冲）。

**根因**：torch MPS 分配器默认高水位 `PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.7` × recommendedMaxWorkingSetSize 17.76 GiB ≈ **30.2 GiB > 24 GB 物理统一内存**——分配器放行一切直到系统级换页/压缩才表现为整机卡顿，水位 OOM 来不及先触发（libtorch 二进制实串自证该机制存在：超水位报错尾句劝调该 env，见 ADVANCED §6.8 与本条四轮④）。上游 indextts 全仓无任何 MPS 内存限制（`set_per_process_memory_fraction` 0 命中；`torch.cuda.empty_cache()` 全仓 16 处——indextts/ 包 12 + backends/trt/export 4，`infer_v2_5.py` 占 2——在 MPS 上全是 no-op），low_vram 自动降载只查 `torch.cuda`（`infer_v2_5.py:125-129`，MPS 恒 False）。每句 empty_cache 只治累积**速率**不设天花板，且不防单次峰值（CFM 25 步 `sol.append(x)` 死存储 `flow_matching.py:110` + BigVGAN 整段上采样 `infer_v2_5.py:849` + beam3 fp32 KV ~1.2 GB）。

**定性**：部署形态机制缺口（缺资源护栏，长跑阻断级），非上游 bug。

**处理方式**：`tts_server.py` 服务端 `--mps-mem-limit-gib`（缺省策略 `min(0.90×recommended, 16)` GiB；0=禁用 high watermark、unlimited 并承担系统内存耗尽风险）在 lifespan 模型加载**之前**经 `torch.mps.set_per_process_memory_fraction` 设置进程水位线（模型加载本身即最大分配波）；`/health` 回显 `mps_mem_limit_gib`；水位线 OOM 捕获签名（`"MPS backend out of memory"`，torch 2.8.0 实测的 RuntimeError 文本）转可操作 500 detail（三出路；未设上限时改述实际状态，不劝「关闭已关」）；手册 VOICE-CLONING §2.3/§2.5（内存治理三层分工表）/§七（症状行）与 ADVANCED §6.8（机制循证）。选型：flag+setter 优于纯 env——同一底层旋钮，但 /health 可见 + 启动命令三副本零漂移。

评审回归（2026-09-28，外部评审九条全采纳，关键项均本机实测复核；二轮对抗审计又出七条、已并入）：① 缺省下限保底——0.9×recommended 在 16 GB 机型算得 ≈9.6 GiB、贴平 fp32 常驻（INDEXTTS-2.5-ADVANCED §6.5 的 10.00 GB 系 /1e9 十进制 ≈9.31 GiB），缺省额度跌破「常驻 + ~1 GiB」时自动不设限并打印原因；常驻口径含 --use-qwen-emo 的 +1.5 GiB（保底与告警线随之上移），显式传参不受保底约束、仅告警；② 低上限告警阈值 2→常驻口径（四轮③订正：此处原记「v2 fp16 减半、对其偏保守」系误读——缺省 --device auto 下上游 MPS 分支强制 fp32，v2 常驻与 v2.5 同量级）；③ `--device cpu` 不设不上报（原只看 mps.is_available()，CPU 部署 /health 误报非 null）；④ OOM 500 raise 前服务端补记全量栈；客户端**只对「MPS 显存上限不足」分支**（上限在场≈确定性）转 NonRetryableError 跳过 4 轮分钟级空跑——超限判定取 MTLDevice currentAllocatedSize 只计本进程分配（四轮①订正：此处原记「含其它进程占用（other allocations 项实证）」系误读），未设上限分支为本进程缓存累积/单次峰值触默认水位、保留重试；且「未设上限」remedy 删去「显式设上限」出路（更低的进程水位不会凭空多出内存，反让本进程更早触顶）；⑤ env 兜底须配 `PYTORCH_MPS_LOW_WATERMARK_RATIO`（单设 HIGH<1.4 首个 MPS 分配即抛 invalid low watermark ratio，venv 实测复现）；⑥ §6.8 调参建议 ~17.5 与 fraction≤0.98 互斥，订正为 ~17.4；⑦ 裸锚点 `:849` 写全 `infer_v2_5.py:849`（flow_matching.py 仅 186 行，就近绑定断链）；⑧ VOICE-CLONING §2.5 悬空 §6.5 引用补文件限定链接；⑨ 8767 归属勘误（是第二 tts_server 实例而非 tts_bench 直调）——二轮审计发现同错误还存于 07-tts-voice.md 与 VOICE-CLONING §2.5 pkill 注释两处载体，一并改正；§2.5 分工表「缺省即生效」与 §七「结构性兜住」两处恒真式表述补小机型例外限定。

三轮评审（2026-09-29）：① --help 与文件头 docstring 把缺省自动不设限阈值写死「~11 GiB」，未随 --use-qwen-emo 的常驻口径联动（`residency_gib + 1.0` 保底实为 ~12.5 GiB；两份手册因带「16 GB 级机型」限定不受影响，本台账一轮①已记录「保底随之上移」，唯独 CLI/文件头两处漏限定词）——已补「，--use-qwen-emo 时随常驻上移至 ~12.5」。同轮对抗验证否决一条候选（遗留单设 HIGH<1.4 env 下 `_apply_mps_limit` 的 fail-open 文案「继续以 torch 默认水位运行」与事实相反）：本机实证 setter 确在该 env 下自身抛 invalid low watermark ratio，但该 env 下无论有无本 diff、load_model 首个 MPS 分配都抛同一错误、服务同样必死（预存环境毒化，非本 diff 引入），且 env 配对规则已由一轮⑤裁决——不修。

四轮评审（2026-09-29，五维对抗评审 workflow：5 维度 finder + 每条发现 2 名独立验证者，候选 11 条确认 4 条独立问题）：① **一轮④「含其它进程占用（other allocations 项实证）」系机制误读**——torch 2.8.0 `MPSAllocator.h:330` 注释明写 currentAllocatedSize 统计 "total GPU memory allocated **in the process**"，`other allocations` 是本进程 MPS/MPSGraph 框架的隐式分配而非其它进程；本机双进程实测复核：外部进程持 1.5 GiB 时，本进程在 1 GiB 水位线下分配 0.8 GiB 照常成功、OOM 消息 other allocations 仅 464 KiB。已订正六处载体（tts_server docstring/except 注释/未设上限 remedy、tts.py `_deterministic_mps_oom` docstring、tts_sample ATTEMPTS 注释、CHANGELOG、本台账一轮④）：未设上限分支重试依据改述为「本进程缓存累积/单次峰值触默认水位（finally 归还缓存后重试可自愈）」，remedy 删「释放其它 GPU 进程」无效出路。② 确定性 OOM 的客户端最终报错丢句/块 id——NonRetryableError 在两个重试循环里原样透传、绕过 `{sid} 合成失败`/`块合成失败（{label}）` 包装（改动前 4 轮重试耗尽的报错带 sid），而 remedy 恰要求「拆短该句/块」；已改为 re-raise 前与重试耗尽分支同款包装。③ 常驻口径注释「v2 fp16 常驻减半」误读——缺省 `--device auto` 时上游 `infer_v2.py` MPS 分支强制 `use_fp16=False`（显式 mps 也仅 GPT `.half()` ~1.9 GB），两版本 fp32 常驻同量级，一轮②括注同步订正。④ ADVANCED §6.8 引文非逐字（漏 "for memory allocations"）且性质错置——该串是 "MPS backend out of memory (…)" 报错的尾句而非「内置警告字符串」，原表述「torch 全程不报 OOM」自相矛盾，改述为「水位 OOM 来不及先触发」（根因行同口径）。⑤ 新增 `tests/test_tts_mps_oom_contract.py`：AST 抽 tts_server 两个 remedy 首字面量（不 import fastapi/torch）钉住客户端 `_deterministic_mps_oom` 跨文件契约（「上限不足」必命中/「显存耗尽」必不命中正反控）+ mock urlopen 验证 `http_synthesize`/`http_synthesize_block` 的 NonRetryable/RuntimeError 分流。同轮对抗验证否决两条候选：CUDA 主机类型名兜底误报「MPS 显存耗尽」（本管线仅 macOS 部署、`--device` 无 cuda 选项，场景不可达且原始错误随 detail 透传）；residency 10.0 与手册 ~9.3 GiB 双口径（系一轮①明确裁决的 GB/GiB 呈现，非冲突）。**教训**：字段名 "other" 的语义不能望文生义——平台层计数口径要以「源码注释 + 受控实验」双证落笔（本条把误读标成「实证」写进台账，恰是六次评审②「快照类计数对一手源逐字核对」标准的漏网形态：注释原文就写在 venv 头文件里，却只读了报错消息）。

**后续防范**：平台分配器默认值不可默认信任为安全值（CUDA 默认也允许接近全部显存）——新增长跑型 GPU 服务（渲染、whisper、whisperX 等）上线前先查其内存上限语义并设进程级水位线；MPS 侧优先进程级 setter 而非全局 `iogpu.wired_limit_mb`（后者全局影响所有 Metal 应用，仅应急）。同 venv 无 flag 的 ad-hoc 脚本用 `PYTORCH_MPS_HIGH_WATERMARK_RATIO` env 兜底，**须配** `PYTORCH_MPS_LOW_WATERMARK_RATIO`（默认 low=1.4 > 所设 high 即初始化崩溃）。

**同类问题影响**：同 venv 的 `tts_bench.py` 等直调 infer 的脚本不受本 flag 保护（单进程各自设限），已在 §2.5 注记 env 兜底；webui.py 同理（本管线不用）。8767 上的 A/B 实例是第二个 `tts_server.py`，拉起即应用缺省上限。上限按进程计，多实例并行时总量仍需人工控制。

五轮评审（2026-09-29）：① CPU/CUDA `OutOfMemoryError` 类型兜底仅在实际 `mps` device 下启用，避免非 MPS 部署收到错误的显存排障指引；② 显式 `--mps-mem-limit-gib 0` 在 allocator 初始化前覆盖继承的 `PYTORCH_MPS_HIGH_WATERMARK_RATIO`，并调用 `set_per_process_memory_fraction(0.0)`，保证「不限」不随 shell 环境漂移；③ 只有解析到 `MPS allocated + other allocations + Tried to allocate > max allowed` 才进入不可重试的「MPS 显存上限不足」契约，普通 MPS OOM、系统内存压力、碎片化与解析不完整均保留重试；④ 解析器兼容 PyTorch 的 `MiB/GiB` 及十进制单位，新增 helper、环境覆盖与客户端分流测试，相关测试与全量回归通过。

<a id="I-018"></a>
## I-018：archify 建图产物三重静默缺陷，录制前置校验缺位

**表因**：上游五集系列重制（[negentropy ISSUE-201](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-201)，2026-10-02）四起同类：①ep4 两图建图产物缺 guided-views 嵌入——全局 archify CLI 3.0.0 删除了该模块，用全局 CLI 的产物天然无嵌入，录制空转不报错；②ep2 三图漏 `claude-code--` 前缀（html_pattern 失配，dry-run 有报但在建图完成数小时后）；③ep1 四图漏 sidecar type（图型多样性门晚期才红）；④两图 sidecar type=state 被录制器 argparse choices 拒绝、退出码 2——archify 出图词汇含 state 而录制器词表不含，规格与录制器词表不一致是机制内矛盾。

**根因**：`record_archify_all.py` 的 `--dry-run` 只校验「views/ slug → HTML 文件存在」映射，不校验 HTML 内 guided-views 数据非空、不校验 sidecar type 合法性——三重缺陷全部拖到录制中段（或更晚的覆盖门）才暴露，而录制是整链路最贵的一步。

**定性**：阻断级缺陷（建图完成数小时后的录制批次中途失败/静默空转）。

**方案比选**：预检落位三选——A 只挂 `--dry-run` 分支（工单字面形态）：漏跑 dry-run 的真录批次仍在中段撞墙，等于留后门；B 检查下沉到录制器 `record_archify.py`：空 views 已有开浏览器前 FAIL、type 词表已有 argparse 执法，缺的是**批次级前置门 + 映射指路**，且 dry-run 不经录制器；**C 扩既有「映射 + 源图存在性」预检循环（采纳）**——dry-run 与真录共用同一段（本脚本既有 doctrine「全部先验完再开录」），零新代码路径。词表事实源二选：驱动内镜像 + AST 一致性测试（tts.py 镜像表先例）vs **提升为 `record_archify.DIAGRAM_TYPES` 模块常量、驱动 import（采纳）**——零漂移由构造保证，3 行改动（触碰 record_archify.py，白名单扩圈一处，理由即此）。guided-views 判空复用录制器 `read_views`（同一提取器——预检与录制对「什么算空」永不各说各话，不写第二份判据）。

**处理方式**：分支 `ThreeFish-AI/rsi-018-record-preflight`，[PR #23](https://github.com/ThreeFish-AI/to-video/pull/23)（合并前主代理评审后回填）。①`record_archify.py` 图型词表提升为 `DIAGRAM_TYPES`（argparse choices 同源引用）；②`record_archify_all.py` 预检循环扩两查：HTML 缺/空 `archify-guided-views-data` 容器 → FAIL（提示「产物可能出自删除该模块的 archify 版本（全局 CLI 3.0.0 起无 guided-views）」）；sidecar type 越表 → FAIL（报全词表 + state→lifecycle 映射 + sidecar 顶层改写位置）；③references/06 archify 资产标注规范补词表脚注（工单所指「图型预算表」在现行 06 不存在，最小落位 = 标注规范纪律列表）。回归测试 5 条（CLI 级，钉门语义而非纯函数）：无容器 / 空容器 / type=state → exit 1 且指路文案在场；真录（不带 --dry-run）同样在起浏览器前被拦；健康现场 → exit 0「预演 1」——前四条在修复前形态下全红（红绿对拍实测）。

**后续防范**：录制链新增静默缺陷形态时先进 dry-run 预检、再谈运行期兜底；跨工具词表（archify 出图词汇 vs 录制器 `--type` 词表）以消费端 choices 为 SSOT，规格只写映射不复制词表；前置校验与运行期校验共用同一提取器/常量，不写第二份判据。

**同类问题影响**：`check_archify_coverage.py` 的图型多样性门按 sidecar type 去重计数、不验词表——越表值（如 state 与 lifecycle 并存）会虚增图型数；预检把越表拦在建图侧后该路径不可达。所有用全局 archify CLI 新建的图都带①的风险，预检 FAIL 即「须用仍含 guided-views 的版本重新出图」的信号。

合并前评审留白（2026-09-29）：canonical 门命令（pyproject.toml 头注释 SSOT）缺 `--with playwright`——本条 5 条预检回归测试随整个 test_record_archify_all 被 `importorskip` 在门跑中静默跳过（本轮回填证据：playwright 变体实跑 813 passed / 19 skipped，含该文件全部 11 条）；把 `--with playwright` 纳入 SSOT 命令登记为待办。

<a id="I-019"></a>
## I-019：@remotion/lottie 在 headless ANGLE 渲染确定性挂死，边界无文档

**表因**：上游 [negentropy ISSUE-202](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-202)（2026-10-02）：ep4 草渲五连崩（Target closed / 静默死，崩点漂移 10170/13727/1199/3339 + swap 耗尽 38GB 表象），ep5 同款两崩。

**根因**：`LottieEmphasis`（fetch + delayRender + @remotion/lottie）在 chrome-headless-shell + ANGLE 后端下对**特定 JSON** 初始化挂死，`Waiting for Lottie animation to load` 的 delayRender 永不解除；结构等价的另一 JSON 同环境可用（plug-pulse 实测）——按资产触发、非全量失效。本仓侧缺陷：该渲染确定性边界无任何文档，新 Lottie 资产入片没有冒烟关口；排障侧也没有「随机崩 vs 确定性崩点」的分诊方法论（上游三试浪费：降并发 / 换机器 / 清缓存后才定位）。

**定性**：非阻断改进（纯文档；机制不变——处置仍是换实现，文档把关口前移到入片前）。

**处理方式**：分支同 I-018，[PR #23](https://github.com/ThreeFish-AI/to-video/pull/23)。references/08 事实条新增「Lottie 资产渲染边界」：新 Lottie 资产入片前必须先过 100 帧段渲冒烟（`./node_modules/.bin/remotion render Main /tmp/smoke.mp4 --frames=<起点>-<起点+100> --concurrency=1`，起点取该资产出场帧位），挂死即弃用该 JSON、换原生 SVG / 运动层实现（上游以原生组件替换实证）；references/09 修复回路新增「渲染崩溃分诊」：崩点漂移 + 系统内存压力表象时先按确定性崩点处理——分段 100 帧窗渲染定位 + 禁用法二分（同段全过即定位到组件），勿先降并发 / 换机器 / 清缓存。测试面由既有 test_docs_paths（链接可达 / 命令锚定 / 围栏平衡）覆盖，无新增机制代码。

**后续防范**：新资产类型入片先问「它在 headless 渲染后端下有已知确定性边界吗」，有则先冒烟；崩溃排障先分诊「随机 vs 确定」再动手——漂移 + 资源压力的表象会掩盖确定性崩点。

**同类问题影响**：「fetch + delayRender」形态的资产加载组件在此环境均有同款潜在风险，冒烟纪律不限于 Lottie。

<a id="I-020"></a>
## I-020：场景渲染内容为空无门可拦：108 秒纯黑+字幕段靠人工事故后发现

**表因**：五集系列重制 ep4（上游 negentropy 分支 ThreeFish-AI/learn-claude-code-5-episode-revamp，ep4 交付 commit `a783411f2`；上游台账 https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md ），场景分片并行代理在文件头声称「另一半场由另一文件承担」但该文件不存在——`check_script --check-scenes` 查句覆盖与场景互比，不查场景渲染内容是否为空；成片草渲后 52.8s/55.5s 两段仅字幕无画面，集成期人工发现。`qa_frames --check` 判据族（黑帧/重复帧/安全区/字幕带）无「连续纯底色段」：帧均值被字幕带抬高（事故帧 ≈0.106 > 黑帧阈值 0.02，黑帧门放行），相邻采样帧字幕文本不同、16×16 指纹也不同（冻帧门放行）。

**根因**：`--check` 的判据都是**帧内**判据，无跨帧时序判据（「连续 N 秒画面区近黑但字幕带在场」）；「画面有没有内容」从未进入自动体检判据族，只能靠人工全片目检兜底。

**定性**：阻断级缺陷（门形同虚设：分钟级空段绿着门进终渲）。

**方案比选**：判据落位三案——A **并入 qa_frames --check 作跨帧时序门（采纳）**：与既有判据族同址、草渲后随既有命令自动执法；B 独立扫描脚本（ffmpeg 全片亮度带采样）——第二工具面、与抽帧 QA 分叉，违反最小干预；C 只升格文档步骤（人工扫描）——上游已实证人工兜底会漏（集成期才发现），门不承载等于没升格。「有内容」信号比选：整帧均值（被字幕带抬高，事故形态下恒过黑帧门——无效）；内容区均值（底色 0.065 与 panel 0.108 分离度不足）；**内容区亮像素占比（采纳）**——平底+JPEG 噪声 <0.09、设计系统最弱结构元素 panelBorder 0.194，阈值 0.15 居中零贴边（ISSUE-167：亮度阈值须在已知干净帧零报警）。片尾渐黑区分取**末幕豁免（只检 N-1 幕）**而非渐黑感知窗：无新自由度，末幕纯黑已由黑帧门+渐黑豁免覆盖，8s 时长阈值本身也天然区分 <2s 的渐变与数十秒的空段。run 不跨幕：幕间 SceneFade 淡出尾会让两侧帧短暂近底色，跨幕累计会把合法转场拼成假空段。阈值 `qa.max_dark_sec` 住 SCHEMA（默认 8s，toml 可覆写，0=关闭——逃逸口须存在且可声明）。

**处理方式**：`qa_frames.py --check` 新增纯底色段门——`check_frames` 增 `timeline`/`max_dark_sec` 参数，逐帧算**画面内容区**（顶部安全带 y<56 之下、字幕带之上；几何 SSOT 来自 ChapterProgress 零碰撞带契约「各幕内容 y≥56 起」）亮像素占比 <5e-4 判「无内容」，同幕连续无内容帧按「首帧中点−半句距 .. 末帧中点+半句距」计持续时长，≥ `qa.max_dark_sec` → FAIL；末幕按**全集时间轴**最后一幕豁免；`--beat-heads` 头帧不在时间轴里、判据自然不参与（头帧落在淡入瞬态，近底色是合法态）。config SCHEMA 新键 `qa.max_dark_sec`（默认 8.0、负值 FAIL、0=关闭）。[09](../../references/09-render-qa.md) 把「草渲后全片亮度带扫描」从经验散条升格为 ⑨ 必做步骤（`--scene` 全幕传齐 + `--check`，每幕 ~8 帧 ≈5–7s 采样形态，门按持续时长在样点间内插）+ 判据表新行 + FAIL 0 边界句与修复回路同步；[PIPELINE.md](../../references/PIPELINE.md) 字段表/工具表登记。回归测试 4 组（整幕空段 FAIL／干净帧零报警含末幕豁免与亚阈值暗段／阈值可配与关门／run 不跨幕）。实施：[PR #24](https://github.com/ThreeFish-AI/to-video/pull/24)。

合并前评审加固（2026-09-29）：①`--check` 消费 config 不再丢弃 validate FAIL——带病 `[qa]`（类型错→阈值比较处裸 traceback、负值→借「0=关闭」分支无声关门假绿）改为点名 FAIL 拒跑；独立直调本命令正是 09 ⑨ 必做路径，不能赌 pipeline.py check 先跑过全量 validate（回归测试 2 条：字符串/负值对拍）。②09 FAIL 0 边界句的体检清单与 PIPELINE.md 工具表/模块 docstring 同构化（补「字幕缺失」、对比度归位 `--check-theme`——原句继承 main 旧口径漏 WARN 级「字幕缺失」而混入对比度）。③I-021 回归测试计数订正（4 函数 5 断言面，见下）。

**后续防范**：自动体检新增判据先问「它是帧内性质还是跨帧性质」——时长/连续性类缺陷（空段、卡死、整段丢字幕）单帧判据结构性失明；场景分片并行代理的交付面须含「本文件实际渲染哪些 beat」的机器可核声明（`--check-scenes` 只对账分镜↔代码句覆盖，文件级互相推诿它看不见）；草渲后全片内容带扫描未跑不得进终渲（09 ⑨ 必做项）。

**同类问题影响**：门只认句中点采样形态（`--beat-heads` 不查）；未来若有合法的 >8s 纯底色艺术段，本集 toml 覆写 `qa.max_dark_sec` 并在分镜留决策记录。

<a id="I-021"></a>
## I-021：chars_per_min 默认值不区分 tts.style，story 档首轮必超窗返工

**表因**：五集系列 ep1（上游同分支，ep1 交付 commit `6f58fac2e`）首轮按默认 280 字/分写 3961 字 → TTS 实测外推 15.62 分超 [13.0, 14.6] 硬窗 → 回 ③ 减脂 317 字 → story 档块缓存整失效全量重合成（~40 分钟浪费）；后续四集按实测 254 直写全部一次过窗零返工（ep2–ep5 的 pipeline.toml 已显式 `chars_per_min = 254`——内容侧自发的手工 workaround，正是 B 案的存量形态）。

**根因**：`config.py` chars_per_min 默认 280 是 sunny 档（逐句）含停顿等效口径；story 档（块级情绪演绎）实测纯语音 274 字/分、含停顿等效 254——档位间语速差未被机制感知，每集靠人把教训抄进 toml。

**定性**：非阻断改进（有手工 workaround，但每个新系列首轮必复发一次「超窗 → 减脂 → 块缓存全量重合成」返工）。

**方案比选**：A **SCHEMA 分档默认（采纳）**——`resolve()` 在默认层按 tts.style 分档（story=254、其余=280，档位表 `STYLE_CHARS_PER_MIN` 紧邻 SCHEMA），显式 toml 覆写恒优先；check_script / build_narration 的既有读取路径零改动即生效（scope 加载同样过 resolve）。B 只在 07 文档教「story 集手写 254」——每集手工重复、漏写即复发。C 消费者按 style 分支——两处内联档位逻辑即第二事实源，违反不变量 7 与 `test_consumers_do_not_inline_schema_defaults` 的执法精神。分档默认住 SCHEMA 侧，不变量 7（默认值唯一来源）合规。

**处理方式**：`config.py`：SCHEMA 的 narration.chars_per_min 注明分档 + `STYLE_CHARS_PER_MIN = {"story": 254}`（注释写明仅 story 有整集实测、新档位首轮 TTS 后以 manifest 实测回写）；`resolve()` 尾部对「默认层 chars_per_min + tts.style 命中档位表」生效分档（origin 保持 default；显式 toml 优先；非字符串 style 不崩——类型执法归 validate）。[07](../../references/07-tts-voice.md) 完成门新增「首轮 TTS 完成后校准本集语速」操作指引（manifest 实测分钟复算，偏差 >3% 写本集 toml）；[PIPELINE.md](../../references/PIPELINE.md) 字段表同步。回归测试 4 函数 5 断言面（story→254／sunny→280 并把分档表与基础默认钉在 SCHEMA、toml 覆写优先、toml 端到端、非字符串 style 不崩）。实施：[PR #24](https://github.com/ThreeFish-AI/to-video/pull/24)。

**后续防范**：STYLE_PRESETS 新增风格档时，检查所有「按档位变化的口径常数」（语速/停顿/种子）是否需入 `STYLE_CHARS_PER_MIN` 一类分档表——首轮后以 manifest 实测回写，不拿单集标定当普适；预算门超窗先查生效 chars_per_min 的来源（doctor 打印 default/pipeline.toml 分层），再回 ③ 减脂。

**同类问题影响**：en 版走 words_per_min（词/分）不受本分档影响（首集英文实测后按 07 完成门同模式校准）；14 个存量 sunny-steady 集默认值不变（280），零波及；已显式写 254 的 story 集（上游五集）走 toml 覆写路径，行为不变。

<a id="I-022"></a>
## I-022：TTS 长跑自愈缺官方载体：服务掉线/客户端依赖缺失/退出码误读三坑无脚本兜底

**表因**（上游实证）：五集系列 TTS 长跑（每集 149-170 句）反复遇到：①IndexTTS 服务掉线或 MPS 挂死（需按端口冷重启 + `PYTORCH_MPS_HIGH_WATERMARK_RATIO` 参数，与本仓 I-017 同族——长跑显存击穿后合成全 500 而 `/health` 假绿、自愈循环须含「连续失败→按端口重启服务」）；②客户端 mutagen 依赖缺失在**首句合成成功后**才崩（uv --no-project 裸调形态：tts.py 的 mutagen 是惰性 import，只在写完 mp3 测时长时才 ModuleNotFoundError）；③自制自愈脚本踩 `cmd | tail; $?` 陷阱（取的是 tail 退出码 → 失败检测恒失效）。上游已验证一套 .sh 形态自愈循环（连续失败→按端口冷重启服务→客户端续跑，五集全部跑通），但只存在于用户内容仓的未跟踪文件（`negentropy 工作区 .context/tts-run/resume.sh`，未入 git 无 URL，已原文核对：`kill $(lsof -tnP -iTCP:8766 -sTCP:LISTEN)` + `PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0` nohup 拉起 + 子 shell 取 rc + 60×5s 健康轮询 grep `'"ok": *true'`），未回流机制仓。工单草稿曾引「上游 ISSUE-202」为同族——核对为 remotion lottie headless 挂死条目、非 TTS 族，此引用不成立已弃（同族依据改为 I-017 与上游脚本原文）。

**根因**：`scripts/tts.py` 只管单轮合成；服务生命周期管理与长跑续跑编排无官方载体；`pipeline.py` doctor 不预检客户端依赖。

**定性**：非阻断改进（上游有 .sh 兜底、五集已跑通；但每次新长跑都要重搓 shell——正是陷阱③的来源，且该 .sh 未入版本控制、一次 clean 即失传）。

**方案比选**：A 原样回流 .sh——零改动已验证，但 shell 里退出码/健康检查靠 curl+grep 且无法做状态机单测（G3 缺载体），`$?` 类陷阱是类型系统级缺陷；B 新增 `scripts/tts_resume.py`（**采纳**，纯标准库对齐不变量 14）——`subprocess.run(...).returncode` 结构性消除管道尾食、urllib 健康检查、状态机可单测；对 .sh 的两处刻意微调：首轮健康即不重启（省 1–2 分钟冷启动；失败后仍无条件重启，覆盖 /health 假绿）、放弃上限缺省 3 轮（工单口径，`--max-restarts` 可调回上游实证的 12）；C 并入 tts.py（--resume flag）——超出白名单，且把服务编排塞进单轮合成器、破坏其「可拷进 index-tts venv 单独运行」的导入边界（test_tts_lang_mirror 钉死）；D 只改 doctor+文档记录 .sh 形态——不解决载体缺位。启动命令不另立第二事实源：从 `tts.server_launch_hint` 同构派生并由回归测试钉住 `--with` 集合（hint 仍是人贴终端的 SSOT）。doctor 预检形态：⚠️ 不计失败（对齐「服务离线不计失败」先例——doctor 规范调用本就不带 `--with`，计入失败会让正常态恒红）；**硬门禁放 tts_resume 入口**（它以 sys.executable 跑 tts.py，同解释器依赖在场是硬前提——这才是结构性堵住「首句合成后才崩」的位置）。MPS env 兜底执行 I-017 配对纪律：单设正 high 必配 low（默认 low=1.4，high<1.4 首个 MPS 分配即崩），0.0（禁用水位线）为唯一免配对特例。

**处理方式**：新增 `scripts/tts_resume.py`（健康检查 `ok` 判据同上游 .sh → 不健康或客户端失败后按端口冷重启——SIGTERM→等待→SIGKILL，只杀该端口 LISTEN、绝不 `pkill -f`（07「服务生命周期」第 2 步判据面=作用面纪律）→ `subprocess.run` 真实退出码续跑 tts.py（`--` 后参数原样转发，幂等缓存断点续）→ 超上限非零退出；入口门禁 `--engine=indextts` 与 mutagen 在场；服务命令/根/日志/MPS env 全参数化）；`pipeline.py` doctor 的 indextts 节加 mutagen 预检（⚠️ + `--with mutagen` 可操作提示）；[references/PIPELINE.md](../../references/PIPELINE.md) §三脚本表登记（用法定义 SSOT）与 [references/07-tts-voice.md](../../references/07-tts-voice.md) 调用形态指针行；回归测试 [tests/test_tts_resume.py](../../tests/test_tts_resume.py)：退出码管道尾食负例文档化（`/bin/sh` 实测 `(exit 7) | cat; echo $?` → 0）、重启计数状态机（瞬时失败两轮后成功/达上限放弃/首轮不健康先重启/冷启动超时 exit 3）、健康检查 payload 与传输异常分支、启动命令对 hint 的 `--with` 防漂移、MPS 配对、端口纪律（无 pkill、SIGTERM→SIGKILL）、doctor 预检两分支（缺失 ⚠️ 不计失败 / 在场静默）。实施：[PR #25](https://github.com/ThreeFish-AI/to-video/pull/25)。

合并前评审加固（2026-09-29，四条全过对抗验证）：①`server_healthy` 捕获面补 `http.client.HTTPException` 族——BadStatusLine/IncompleteRead 的 MRO 不经 URLError/OSError/ValueError（实测穿透），端口被非 HTTP 进程占用（--server 指错/残留垃圾服务）曾使自愈编排器裸 traceback 崩溃、恰在其职责域内丧失自愈；②`main()` 入口校验 index-tts checkout 存在（缺失时 Popen 在**服务掉线后**才裸炸——靶场景遇配置错误须入口大声退出），`start_server` 再兜一层 FileNotFoundError（覆盖 uv 不在 PATH）；③`mps_env` 拒 nan/-inf/负数（比较恒 False 溜过 `> 0` 配对分支，注入后 torch 崩出不可读错误）；④mock 状态机测试显式 `--index-tts-root` 指向 tmp（消除对本机 `~/tools/index-tts` 真伪的机器依赖）。回归测试 +4 用例（HTTPException×2 参数例、根缺失入口拦、Popen 兜底）+ mps 非有限/负数 3 断言扩入既有用例。

**后续防范**：①长跑编排类脚本禁止 `cmd | tail` 后取 `$?`——一律 `subprocess.run` 直取 returncode（shell 管道退出码陷阱在 Python 侧结构性不可达）；②杀服务按端口不按 argv 模式（判据面=作用面）；③客户端依赖预检要在**编排入口**做（同解释器前提），诊断命令里的预检只报不计失败；④MPS 水位线 env 单设正 high 必配 low（I-017）；⑤用户侧验证过的运维脚本须回流机制仓——留在内容仓未跟踪路径等于零版本控制；⑥urllib 的 `except (URLError, OSError)` 窄口径对「读响应体」路径漏 HTTPException 族——凡健康探测类代码须把 `http.client.HTTPException` 计入按不健康处理的异常面。

**同类问题影响**：上游五集长跑的 .sh 可由本脚本替代（`.context/tts-run/resume.sh` 可退役）；edge 引擎无服务端不适用；tts_bench/tts_sample 短调用仍走 tts.py 自动打印的启动命令（server_launch_hint SSOT 不变）。

<a id="I-023"></a>
## I-023：覆盖门只认单参 dur 拼写，FAIL 文案未给合规扩窗改法——空窗回填用了门读不到的写法且登记口径失效

**表因**：上游内容仓 E2 第 4 轮评审（2026-09-29）发现：空窗回填提交把 6 处 cue 时长写成双参 `durationInFrames: dur('a','b')`（P1Hangar×3/P5Tarmac×3），`CUE_DUR_RE` 只识别单参对象字面量形态——门一跑即 SystemExit，且该提交未重跑门，series.json/CHANGELOG 里「覆盖门 FAIL 0」的登记口径就此失效（门炸与登记绿并存）。

**根因**：机制层两面——① 双参形态与「求和形态 `dur('a') + dur('b')`（帧数等价、正则可命中首段并与 at 锚对账）」语义完全等价，写法差异纯靠记忆约定；② FAIL 文案只解释了双参为何禁止（与邻句 cue 重叠）并指示「一章锚一句」，未给已定实践（空窗回填求和扩窗，多集在用）的可复制合法拼写——对照 at 分支文案给了具体拼写，dur 分支没有。

**定性**：非阻断文档缺陷（门本身判对了，是文案引导缺位 + 上游流程未重跑门；后者属内容仓纪律不进本台账）。

**处理方式**：`check_archify_coverage.py` FAIL 文案补「确需跨句扩窗（空窗回填）改拼写为 `dur('a') + dur('b')` 求和形态（帧数等价、本门可识别对账，首段句 id 须与 at 锚一致）」；`tests/test_check_archify_coverage.py` 补正反控：求和形态可被识别计数、双参形态触发本 FAIL（若既有测试已覆盖则只钉文案片段）。实施：[PR #26](https://github.com/ThreeFish-AI/to-video/pull/26)。

**后续防范**：扩窗一律求和拼写；改 cue 拼写后必须重跑 `check --check-scenes` 再回写登记口径（登记数字是门的输出快照，不是手填常数）。已知留白：求和形态第二段及以后的句 id 不在门的存在性/重叠审计内（正则只取首段对账 at 锚）——文案已限定「空窗回填」用途（被跨句按定义无邻句 cue），越界使用须自查。

**同类问题影响**：Sequence 级 JSX 等号形态（`durationInFrames={dur('a','b')}`）不在此门管辖（正则只查对象字面量冒号形态），该形态合法勿误改。

<a id="I-024"></a>
## I-024：zh 字幕单行宽度无门：超限句横向溢出画布只靠稿风纪律

**表因**：上游内容仓两起实测——E3 曾 81 字散文句在 30px 最小字号下两侧各溢出 1920 画布 ~255px；E2 重制评审（2026-09-29）确认构造仍在（当时最长 39 字不触发，复活门槛 ≈51 全角字）。

**根因**：frozen 模板 `Subtitle.tsx` 对 zh 恒单行（`twoLine = !isZh && fitted < MIN_FONT_SIZE`——两行回退仅 en）、字号下限钳 30px、`nowrap` 不折行——「不溢出」⇔ 全角当量 ≤ floor(1528/30) = 50，但该物理上限只存在于渲染层，build/check 期无门；「超宽句压短」的稿风纪律不执法。zh 组件层加两行回退属 frozen 整组同步（见 I-028），门是独立于模板的最小干预。

**定性**：阻断性缺陷缺门（缺陷复活门槛低：一次成文放宽即触发，且 qa 帧级检查对字幕盒内文字溢出不敏感）。

**处理方式**：`check_script.py` 新增 `check_subtitle_width`（zh-only，挂 `--pre-tts` 与 zh 完整门两路；en 有两行回退不适用）：全角当量（宽/全角字符 1.0、半角 ~0.55，即模板注释记载的历史估宽口径；比较前 round(·,2) 消半角浮点累积噪声）> 50 即 FAIL，附句 id 与当量值；常量推导链注释钉住渲染侧 SSOT 归属（骨架指纹把守漂移）。**代际感知**：单行前提是当前模板的 `twoLine = !isZh && …` 守卫——旧代 Subtitle（cacb/7faa 指纹代）zh 可折行，门对其点名跳过不误报（拷齐当前模板自动生效）。`tests/test_check_script.py` 正反控五条（51 全角 FAIL / 恰 50 过 / 混排超限 FAIL / --pre-tts 路径 / 旧代跳过）。实施：[PR #26](https://github.com/ThreeFish-AI/to-video/pull/26)。

15 集实测校准（2026-09-29）：25cf 代抓到 2 集 4 句**真溢出**（agent-skills p3-08a=51.1；jev p4-19=54.1/p5-29=57.3/p6-27=50.1——已上线集的真实存量，内容侧待修）；cacb 代 skills-supply-chain 27 句（50.0-80.1）与 7faa 代 openviking 2 句为旧代折行非溢出，跳过后零误报。

**后续防范**：字幕物理类上限钉进门里不钉在稿风里；新增句级门须同时想清 zh/en 归属并在两条分发路径挂载（漏挂即静默缺门）。

<a id="I-025"></a>
## I-025：台本 [say] 与正文逐字相同时零告警：no-op 表演标点静默攒批

**表因**：上游 E2 重制（2026-09-29 清理）实测 cues.toml 攒了 8 条 `[say]` 与句原文逐字相同——三处逐字一致（say == text == ttsText），纯假动作；build 只在 say 与正文**改字**时报 FAIL，零改动无任何提示。

**根因**：`apply_cues` 的校验只拦「不一致」（改字/标注漂移），「完全一致」是合法边界但零效果——写的人以为做了句读表演，实际送合成的 ttsText 与不写该条完全一样。

**定性**：非阻断改进（合法但 noisy，攒批只会让台本看起来做了没做的事）。

**处理方式**：`build_narration.py` `apply_cues` 增可选 out-param `warnings`（say == src 逐字相同即记，附「改出真句读或删除该条」出路；不传则丢弃——只影响提醒不影响校验），三元组返回契约不变（既有 14 处调用点零波及：build_narration 生产 1 + 既有测试 13），main 仿 `mark_warnings` 先例输出（`WARN  ` 前缀、stderr）；无 cues 文件零输出契约不变。`tests/test_tts_blocks.py` 正反控（no-op 报 WARN / 真句读不报 / 旧调用面三元组契约回归）。实施：[PR #26](https://github.com/ThreeFish-AI/to-video/pull/26)。

**后续防范**：表演层输入的「零效果边界」与「非法边界」都要有声音——只拦非法会把「写了等于没写」留成静默债。

<a id="I-026"></a>
## I-026：选色判据缺「色相距离」维度与未登记色盲区：撞值门全绿仍可同色相撞车

**表因**：上游 E2 流光五色选色（2026-09-29）初选玫红 #E85D75（350°，colorsys 口径），与同系列既有 E3 玫红 #FF6F91（346°）色相仅差 4°——`check_series` 规则 4 只拦精确同值，门全绿、视觉同色相；两次改向后落品红 #D65DB1（318°，全系列空槽；最近占用 E1 紫 #C9A0FF 266° 差 52°）。另发现材料色数组 token（`sourceFlows`）不进 series.json `accents` 清单，机器完全不看见。

**根因**：规则 4 明文「不做色相邻近 WARN」是校准过的决策（ISSUE-167：蓝 #4A9EFF 与青 #2DD4BF 相邻共存是接受态，假报一多门被关掉）——但「机器不判」被读成了「无需人核」，色相错开这一半契约没有承接面；且 occupied 清单数据源只认 accents 声明，未登记色的盲区无人知晓。

**定性**：非阻断改进（不改门——推翻已校准决策需判据级新证据；补人工判据承接面）。

**处理方式**：`references/08-remotion-implementation.md` 色彩契约增第 6 条：新选色对着 INFO 行人工核色相距离（附 6° 撞车实例与换槽解法）；未登记进 accents 的色（材料色数组 token）在 theme.ts 注释自证色相距离、必要时临时并进 accents 比对。check_series 零改动。实施：[PR #26](https://github.com/ThreeFish-AI/to-video/pull/26)。

**后续防范**：「机器不判」的判据必须写明人工承接面在哪，否则契约只有被执法的那一半活着。

<a id="I-027"></a>
## I-027：派生产物确定性无门：提交的 narration.json 可相对钉定生成器陈旧

**表因**：上游 E2 第 4 轮（2026-09-29）rebuild 发现提交版 narration.json 与当前生成器输出不一致——生成器在 I-015 起派生 `beatStart` 键，提交版是旧生成器产物（0 个 beatStart vs 新 31 个）；无任何门报告这一漂移，语义对账（ids/text/scene/blockStart/cue 五维全等）只能靠人手写脚本。

**根因**：narration.json 是「源（narration.md + cues.toml）× 生成器版本」的二元派生物，生成器演进出新键时存量 json 陈旧但合法可渲染——缺一个「提交的派生物 == 当前生成器重跑结果」的确定性门（类似 lockfile 校验）。

**定性**：非阻断缺门（登记待办；实现面在 `check` 里加 rebuild-diff 子检查，涉及临时输出与耗时预算，攒 RSI 批次后统一定方案）。

**处理方式**：登记待办。落地形状候选：`pipeline.py check` 附 `--determinism`——build_narration 重跑到临时目录与在库 json 做规范化 diff（键序/新增键白名单化），漂移即 FAIL 并提示重跑 build。

**后续防范**：凡「源×生成器」型派生物进 git，都应有确定性门；生成器新增输出键的 RSI（如 I-015 之于 beatStart）须在 PR 里点名「存量集 json 将报陈旧，重跑 build 自适配」。

**同类问题影响**：chapters.json/series-layers.json 等同型派生物。

<a id="I-028"></a>
## I-028：冻结件整组同步积压六项：单改一集即破 skeleton 字节契约

**表因**：上游 E2 第 4 轮评审（2026-09-29）判「明确不动」清单六项——frozen `Subtitle.tsx` 的 zh 两行回退与 scrim 色值 `rgba(6,8,12,0.68)`（四集共享规范值）、`ArchifyClip.tsx` 内衬色 `#0B0E13` 与注释里指向集内 `scripts/` 的悬空路径、`ArchifyRecap.tsx` 手抄匿名类型断言（应引用导出的 `ArchifyChapter`）、`ArchifyYield.tsx` 零挂载死件、`i18n.tsx` `useL`/`L` 零消费导出（四集字节一致）、`build_narration.py` 侧 zh 句长防线（episode 薄包装受 frozen 字节执法）。

**根因**：这些件的修复面在模板层，但模板改动 = 全集 md5 漂移 + 既有集 generation/drift 登记义务（CHANGELOG Breaking 节的既有口径），单集顺手改即破契约——正确做法是「改模板 + 集中同步批次」。

**定性**：非阻断积压（登记待批；六项均已在上游内容仓经 md5 跨集指纹实证为共享件）。

**处理方式**：登记待办。建议攒一个集中 generation 批次：模板侧六项一次改齐（Subtitle zh 两行回退落地后 I-024 的代际守卫消失、门自动退位点名跳过——双保险仅在过渡期成立；scrim/内衬色走 theme 派生；ArchifyYield 删或给活例；类型断言改引用；i18n 死导出删；薄包装注释限定 skill 路径），同步 CHANGELOG Breaking 自适配指引与各集 `[[skeleton.generation]]` 登记。

**后续防范**：跨集共享件的缺陷一律先 md5 抽跨集指纹定性再动手；「本集不修」必须像本条一样落到台账而不是只留在当轮 commit message 里。

<a id="I-029"></a>
## I-029：草渲半分辨率下「帧指纹相同」WARN 可假阳：冻帧误报无像素级复核通道

**表因**：上游 E2 v2 草渲 QA（2026-09-29）四条「帧指纹相同（疑似冻帧）」WARN（p1-21b/p1-24、p3-10/p3-11c、p4-01/p4-04、p6-26/p6-27），像素级对账全部证伪——变更像素 3.5–7.7%、diff bbox 非空，是 `--scale 0.5 --jpeg-quality 60` 草渲下指纹分辨率不足的假阳。

**根因**：草渲指纹在小面积/低对比变化上会碰撞（同族既有 ISSUE-181 索引损坏伪冻帧、ISSUE-167 侵入假报，此为第三种假阳形态：分辨率致假阳）；WARN 文案没有给「如何一票证伪」的指引，复核靠人自造脚本。

**定性**：非阻断改进（登记待办）。

**处理方式**：登记待办。候选：WARN 文案附一行像素级对账指引（PIL ImageChops.difference + 变更像素占比，本地秒级）；或指纹改在原分辨率灰度图上取（成本权衡待定）。

**后续防范**：数值/指纹类 WARN 上线时想好「假阳时如何一票证伪」并把证伪命令写进文案——不能复核的告警等于噪声。

合并前评审（2026-09-29）：①编号与并行创建的 I-018..022（PR #23/#24/#25，首创在前）撞号，本批七条目整体重编号 018..024 → 023..029（条目内互引同步：024 宽度门 ↔ 028 冻结件）；②文档漂移修复——check_script.py 模块头机制清单/--pre-tts 枚举/--help 三面与 references/05 第九节第 5 条补收 zh 字幕宽度门（门已挂 --pre-tts 与 zh 完整门两路，枚举面漏同步）；③say 条目「既有 15 处调用点」订正为 14 处（build_narration 生产 1 + 既有测试 13，可 grep 复核）。

<a id="I-030"></a>
## I-030：guided-learn 精读产物无输入形态：上游《精读与通俗拆解》无法作为一等信源，Stage ① 被迫重复精读

**表因**：用户提出（2026-09-29）——本 Skill 与 guided-learn 配套分工（GL 出《{学习目标} 精读与通俗拆解》文档、to-video 出视频），但 Stage ① 信源分流只有 A 型（论文 PDF）/B 型（活信源）两型：GL 已完成通读、通俗化与循证拆解的冻结本地文档不匹配任何一型——`source_ledger.py` 只吃 URL 且 kind 仅 repo|site、A 型流程假设从原始 PDF 分章重读。同一信源被两套 Skill 各精读一遍，GL 的白话主线/类比/三拍叙事等通俗化成果进不了记忆点原料库。

**根因**：references/01 顶部信源分流表设计先于 GL 产物形态定型，形态枚举封闭；下游 02/03/04/05/PIPELINE.md 十余处硬编码 `paper-notes.md`（B 型 `source-notes.md` 同存命名缺口——02 完全未提），新形态无泛化落点；SKILL.md「先判任务类型」表无 GL 产物入口、description 触发面未枚举该形态、evals 无对应用例。

**定性**：非阻断改进（用户点名启动）。编号自 030 起：018–029 已由 PR #23–#26 消重后占用（018/019=#23、020/021=#24、022=#25、023..029=#26），本条承接其后。

**方案比选**：三案——① `source_ledger.py` 新增 kind="gl" 纳管本地冻结文档（否决：fetch/verify 是「活信源重抓比对」语义，冻结本地文档强挂 kind 制造语义漂移，且违背最小干预）；② 01 新增 C 型规格小节 + 下游指针化泛引（采纳：对齐 A 型「断言回溯到事实源文件小节」地基铁律；穿透抽查复用 paper_extract.py find 与 B 型台账纪律；活源指纹沿用 sources.toml 既有机制，不开第二本笔记；零机制脚本改动）；③ 不设 C 型、仅口头建议先跑 GL（否决：无规格无验收门等于没有，且触发面不含该形态）。

**处理方式**：01 顶部表加 C 行 + 「# C 型信源 · guided-learn 精读产物」大节（冻结快照 / 锚点回溯 / 穿透抽查 / 证据定级 / 补证 / 鲜度登记 / 验收）；02:3/:11/:18/:24、03 头部模板行与素材引用、04 核查表列名、05:17/:145、PIPELINE.md 目录树与脚手架清单的事实源引用泛化为三型指针（顺带修 B 型命名缺口）；SKILL.md 任务表加 GL 产物入口行 + 速查表 ① 行补 C 型（门列不动）+ 相邻技能协作第一条改为输入信源关系 + description 触发面扩充；README 相邻 Skill 行同步；scaffold.py 建集指引补 C 型半句；trigger-evals 追加 1 正 1 负；新增 tests/test_source_types.py 锚定测试。[PR #27](https://github.com/ThreeFish-AI/to-video/pull/27)，commit `1aba7a8`。

**后续防范**：① 新增信源形态先查 01 顶部分流表是否可挂，挂不进 = 规格缺口而非绕路理由；② 下游规格提及事实源一律三型泛引（文件名清单只在 01 顶部表一处枚举，防第四型再复制十余处）；③ 触发面变更必须补 trigger-evals 近邻用例（正负各一）防精度回归。

**同类问题影响**：B 型 source-notes.md 在 02 的命名缺口随本次泛化一并修复；04 核查表列名泛化后 A 型既有集不受影响（锚点语义不变）。

合并前评审（2026-09-30）：穿透抽查口径的出处订正——01「三、穿透抽查」与 CHANGELOG 原写「口径沿 ④ 验收」，但 04 并无该抽样口径（A 节是逐句全扫 + 锚点停在事实源笔记、不穿透原始信源），改为数字全量沿 04 A 节「数字……逐一核对」加严为穿透、非数字抽样沿用本规格 A/B 型验收的抽 10 条（01 与 CHANGELOG 两处同步）。

合并前评审二（2026-09-30）：02:11 与 03:126 的「B/C 型对应素材节」半悬空——C 型在 01 §七「素材映射」有锚点，B 型六节无素材节定义，执行者按指引回 01 找不到落点。订正为三型各有实锚：A 型 paper-notes 第 4 段、B 型 source-notes 叙事正文（B 轨）、C 型 01 §七「素材映射」（02 与 03 两处同步）。

<a id="I-031"></a>
## I-031：录制器异常路径泄漏整套系统 Chrome：browser.close 是顺序语句非结构保证，全仓无浏览器纪律成文

**表因**：用户提出（2026-09-29）——要求「能用 Headless Chrome 就用 Headless、用完的孤儿浏览器进程及时清理、能复用则复用」。核查：record_archify.py 是全仓唯一程序化驱动浏览器的脚本（Playwright channel="chrome" headless=True，:616-621，跨章复用单 browser——headless 与复用已达标），但 `browser.close()`（:628）只在正常返回路径执行：pump_until 超时 sys.exit（:684）、encode_frames 三处 sys.exit（:226/:230/:292）、wait_for_selector/wait_for_function 15s 超时抛 TimeoutError（:646/:705）、激活失败（:716 仅此一处先关再退）等路径全部跳过——每章 context（new_ctx :643/:698）异常路径同样泄漏；长批次（record_archify_all 逐图独立子进程 ~45 分钟）一次超时即残留整套 headless 系统 Chrome 常驻内存。文档层全仓无「headless 优先/用后清理/复用」任何表述，且 record_archify_all.py:17-19 与 10-final-render.md:94-96 的串行理由「多实例互抢前台焦点会掉帧」与 headless=True 矛盾（真实机理是 CPU/GPU 资源争抢，错误归因会诱导未来错误优化）。

**根因**：浏览器生命周期关闭是顺序语句而非 try/finally 结构不变量；无异常路径兜底；进程生命周期纪律只存在于 TTS 域（07:55-64 按端口 kill + 防误杀）未泛化到浏览器域；PIPELINE.md §三 脚本表漏登 record_archify*.py、README 依赖表漏 playwright/系统 Chrome，浏览器使用面无 SSOT 登记。

**定性**：非阻断改进（用户点名启动；含阻断级缺陷成分——异常路径资源泄漏）。

**方案比选**：清理路径三案——① 全局 pkill -f Chrome（否决：误杀用户在用的可见 Chrome，违背 TTS 域已确立的防误杀纪律）；② try/finally 结构化保证 + 失败时窄域清理指引（采纳：close 成为结构不变量；SIGKILL 级残留给出「headless + playwright 临时 profile 双特征」窄域检测/清理命令、只指引不自动杀）；③ atexit+signal 兜底（否决：finally 已覆盖全部可捕获路径，信号钩子复杂度收益边际）。context 关闭形状两案：统一 contextmanager 替换三处显式 close（否决：:753 编码前关 context 是刻意次序，统一包裹会改变正常路径生命周期语义）vs 显式关闭保留 + finally 幂等兜底（采纳，正常路径行为不变）。

**处理方式**：record_archify.py 提取 launched_browser contextmanager（launch/close 结构化，SystemExit/TimeoutError 路径必关）+ 每章 context try/finally 幂等兜底；新增 tests/test_record_archify_session.py（importorskip playwright + Mock 假 browser/context，断言异常路径 close 仍被调、正常路径恰一次；--with playwright 专项跑入 PR 记录）；record_archify_all.py 失败汇总后补孤儿复核指引 + 串行理由勘误；PIPELINE.md 新增「浏览器进程纪律」小节（headless 缺省 / 复用既定决策 / Remotion 无头自退 / 两步窄域清理与防误杀禁令）+ §三 脚本表补 record_archify*.py 两行；10:88-90 勘误指向新小节；SKILL.md 运行时陷阱加一行指针；README 依赖表补 playwright 与系统 Chrome。[PR #27](https://github.com/ThreeFish-AI/to-video/pull/27)，commit `1aba7a8`。

**后续防范**：① 浏览器生命周期一律 contextmanager/finally 结构化，禁止裸 close 顺序语句；② 进程清理必须窄域双特征匹配（headless + 临时 profile），严禁全局 pkill Chrome；③ 文档归因须与代码实况对拍（headless 无前台焦点——错误机理描述会诱导错误优化）。

<a id="I-032"></a>
## I-032：C 型信源（guided-learn）止步于 Stage ① 取证：类比规则与 GL 四硬律冲突，缺跨模态过程具象化与被动线性收看门禁

**表因**：用户提出（2026-09-30）——I-030 虽在 Stage ① 引入了 C 型信源（`research/gl-notes.md` 冻结快照与穿透核查），但下游 Stage ②–⑥ 对如何将《{学习目标} 精读与通俗拆解》从「主动阅读文档」转化为「具有画面感和过程具象化、让小白读者被动收看就能轻松理解的科普视频」存在三处断层：① **类比规则冲突**：guided-learn（`lecture-format.md §1.1`）强制执行类比四硬律（难点准入 ≤5 个、一物一喻、严禁升格为贯穿全篇的剧场/世界观、1–3 句即止并带失配拦截），而 `references/02-planning.md:9` 却硬性要求「一个贯穿全片的拟人化/比喻体系」、`03-narration.md:126` 要求「每个新概念配比喻」，诱导制片时推翻 GL 已核验的局部类比并强造失配大剧场；② **过程具象化映射缺位**：`01 §七` 仍引用 GL 已废除的「PREP 叙事」，且未规定 GL 的「三拍叙事（白话→机制→走查实例）」「动手实验室破坏性实验」「实证数字表」「适用边界」如何映射为分镜动画，压字数时极易删掉具体输入走查（Worked Example）与反例，只剩抽象规则配静态卡片；③ **被动收看门禁缺失**：`04 B 节` 缺「具象走查在场性」与「线性收看零回溯负担」判据，且未打通 GL 已产出的 `archify` 图与 `sources.md` 台账的直通复用。

**根因**：I-030 仅解决了「信源真实性回溯（Veracity）」单维，未覆盖「跨模态教学转化（Pedagogical & Visual Translation）」维度；`02/03` 的比喻条款写于 GL 类比四硬律定型之前，两仓规范演进产生 Split-Brain。

**定性**：非阻断改进（用户点名启动）。

**方案比选**：① 仅在 01 补几句提示（否决：02/03 的全片剧场硬约束仍在，下游照旧违背一物一喻，且 04/06 无门禁抓手）；② 跨阶段正交对齐（采纳：01 §一/二/七补齐 GL 台账/类比表/archify 资产承接与五大构件具象化映射；02/03 改为「视觉母题统摄 + 局部类比按难点准入/继承 GL 一物一喻」并确立「宁砍旁支广度、不砍具象走查深度」；04 B 节新增「过程具象化在场」与「线性收看零回溯负担」两判据；06 新增过程具象化四定式）。

**处理方式**：更新 `references/01-source-extraction.md`（§一/二/七 与 Stage ① 浏览器通道纪律）、`references/02-planning.md`（叙事策略与取舍原则）、`references/03-narration.md`（术语降落与三拍走查）、`references/04-verification.md`（B 节新增「被动收看双门」两判据）、`references/06-storyboard.md`（GL 构件动态具象化四定式）；扩展 `tests/test_source_types.py` 锚定 C 型跨模态映射与类比继承不变量。[PR #28](https://github.com/ThreeFish-AI/to-video/pull/28)。

**后续防范**：① 跨 Skill 协作不仅对齐文件格式（语法层），必须同步核心概念约束（语义层：如类比四硬律 vs 全片剧场）；② 压缩长文档为视频逐字稿时，Worked Example（具体输入走查）与破坏性反例属不可裁减的骨架，只许裁旁支章节。

<a id="I-033"></a>
## I-033：批量录制 67 图冷启动 67 次 Chrome、可见自动化孤儿进程漏检且无 doctor/Stage ⑩ 终扫闭环

**表因**：用户提出（2026-09-30）——① `record_archify_all.py` 虽在单图内部跨章复用 browser，但跨图仍逐图 `subprocess.run` 冷启动全新 Chrome（如 67 张图连续冷启动并销毁 67 次 macOS Chrome 主进程 + GPU Helper + 67 个临时 profile），系统开销极大；② Stage ① 动态网页取证与 Stage ⑥/⑧/⑨ 预览缺少显式的「三档浏览器通道优先级」，Agent 易调 `open`、`remotion studio` 或非无头工具在桌面弹出多个可见 Chrome 窗口；③ `PIPELINE.md §十` 的孤儿检测命令 `grep -E '[Cc]hrome.*--headless' | grep -F playwright` 只认 `--headless` 且必须含 `playwright`，导致**带自动化 profile 的可见 Chrome 孤儿进程**、Remotion `chrome-headless-shell` 残留及 Stage ① `--dump-dom` 孤儿进程全部漏检，且 `pipeline.py doctor` 与 `10-final-render.md` 收尾均无自动体检与窄域回收入口。

**根因**：① `record_archify_all.py` 将「故障隔离（单图崩不拖垮整批）」与「进程边界（每图新建 OS 进程）」耦合——实际上 Playwright 的状态隔离单位是毫秒级的 `BrowserContext`，单 `Browser` 进程配合每图异常捕获 + 崩溃时按需重启 `Browser`，即可兼得 1 次冷启动复用与 100% 故障隔离；② 孤儿进程判据将 `--headless` 当作必要条件而非特征之一，忽略了 `playwright_chromiumdev_profile-` / `puppeteer_dev_chrome_profile-` / `.temp/.*browser-data` 等沙箱 profile 特征本身即足以与用户日常 Chrome 100% 区分。

**定性**：非阻断改进（用户点名启动；含系统资源开销优化与可见孤儿进程漏检修复）。

**方案比选**：跨图复用三案——① 维持逐图子进程（否决：N 图 N 次冷启动 Chrome，违背复用减负要求）；② 裸共享单 Browser 无恢复（否决：任一图触发 Target closed 或连接断开会连坐后续全部图，违背 I-031 历史隔离初衷）；③ 进程内共享单 Headless Browser + 每章独立 Context + 单图异常捕获与 Browser 断连自愈重拉，并保留 `--no-reuse-browser` 逃生舱（采纳：正常批次 N 图仅启动 1 次 Chrome，异常时单图隔离并自动换新 Browser 续跑，显式权衡并升级 I-031 的跨图策略）。孤儿清理两案——① 仅更新文档 shell 命令（否决：无自动体检入口易被遗忘）；② `pipeline.py doctor` 内置 `scan_automation_browsers`（覆盖无头与可见自动化沙箱实例、区分 `ppid=1` 确认孤儿与在途实例）+ `doctor --clean-browsers` 按 PID 精准 `SIGTERM` 回收 `ppid=1` 孤儿 + Stage ⑩ 收尾必跑终扫（采纳：零误伤用户日常 Chrome，工具化闭环）。

**处理方式**：`record_archify.py` 提炼 `BROWSER_LAUNCH_ARGS` 与 `record_one_diagram()` 单图入口；`record_archify_all.py` 新增 `run_batch_reusing_browser()`（默认 `--reuse-browser`，支持 `--no-reuse-browser` 回退）；`pipeline.py` 新增 `scan_automation_browsers()` / `clean_orphan_browsers()` 并接入 `cmd_doctor` 与 `doctor --clean-browsers`；同步 `references/PIPELINE.md §十`、`references/10-final-render.md` 与 `CHANGELOG.md`；扩展 `tests/test_record_archify_session.py` 与 `tests/test_stages.py`。[PR #28](https://github.com/ThreeFish-AI/to-video/pull/28)。

**后续防范**：① 性能优化触碰既有隔离决策时，通过「细粒度沙箱（Context）+ 监督器自愈重启（Supervisor Restart）」同时满足低开销与故障隔离；② 孤儿浏览器识别一律以「自动化沙箱特征（profile/headless-shell/headless）× 主进程（非 `--type=`）× 父进程状态（`ppid=1`）」三维判定，兼顾无头与可见孤儿且永不触碰用户日常主 profile。

<a id="I-034"></a>
## I-034：配音默认档为 IndexTTS 克隆：制作期被小时级长跑阻塞，评审后重配/多语言追配无显式轨道，升档中间态预算门假红

**表因**：用户提出（2026-10-02）——① `tts.engine` 默认 `indextts`（config.py SCHEMA），新集建集即要求样本指纹（scaffold 写 `TODOTODOTODO` 占位、登记 refs.toml），首轮 `tts` 就是 2.5–3.5 小时克隆长跑，而此时逐字稿还在多轮改稿评审回路里，每轮都付克隆成本（README quickstart 甚至靠 sed 手翻 edge 才能免克隆跑通——README.md:110）；② 「整集评审通过后，用 IndexTTS-2.5 + 本人声音重配本集（story 段落演绎，其余内容零变更）」「额外为本集配英文配音」两类用户诉求在 SKILL 路由与 07 规格里无入口，只有散落的「重制存量集」手工配方；③ toml 已翻 `indextts`、音频目录还是 edge 草声时，`tts --pre-tts` 前置预算门拿旧引擎 manifest 的墙钟对按 story 254 字/分标定的 target_minutes 窗执法，语速差导致假 FAIL，把重配拦死在启动前。

**根因**：① 引擎只有「克隆为主、edge 兜底」的单档语义，缺「草声（制作迭代载体，秒级免费）↔ 终声（交付音色，小时级）」的两档生命周期——成本结构与使用时机错配；② 预算门实测口径假设 manifest 恒属当前生效引擎，未建模「换引擎中间态」；③ 重配/追配无路由行与规格章节，安全闸（`.engine` 签名护栏 + `--allow-voice-switch`）已存在但没有被流程化承接。

**定性**：非阻断改进（用户点名启动）。

**方案比选**：四案——① 仅改文档教每集手改 toml（否决：README sed 即现状痛点证据，缺省值语义未变，每个新集仍默认长跑）；② 新增 `tts.draft` 布尔草稿键（否决：与 style 锚点语义重复，重配要改两个键，第二意图源）；③ 实测门按语速比缩放窗口（否决：edge 无整集实测口径，造第二事实源）；④ `tts.engine` 默认翻 `edge` + `tts.style` 在 edge 期兼作「终声档锚点」（估算门分档机制既有且引擎无关——config.py tier 只读 `tts.style`）+ 实测门双条件跳过（草声锚点在 / `.engine` 标记首 token ≠ 当前生效 engine，后者消掉升档中间态假红，升格为「实测门只对当前生效引擎的 manifest 执法」不变量）（采纳：零新 SCHEMA 键、零新子命令，重配/追配两条触发流全骑既有轨道：`.engine` 护栏、`--allow-voice-switch`、tts-store 按_digest 恢复、双语 `[tts.en]` 混引擎）。

**处理方式**：`config.py`（默认翻转 + 锚点语义）；`check_script.py`（预算门实测口径双条件跳过，各打一行点名）；`pipeline.toml.tmpl`/`scaffold.py`（草声模板：engine=edge、ref/ref_sha1 注释预置、style 标注锚点）；`SKILL.md`（任务表新增「评审后重配音」路由行 + 工作流/⑦ 速查改写，gate 与 stages.toml 双址同步、阶段更名「TTS 配音：草声与克隆档位」）；`references/07-tts-voice.md`（决策树第 0 闸引擎分支 +「重配（评审后升档）」节 + 双语克隆追配要点 + 完成门双条件语义）；`VOICE-CLONING.md`/`PIPELINE.md`/`README.md`（两档策略对齐，quickstart 删 sed 行）；新增 `tests/test_voice_tiers.py` 锚定 + `test_config`/`test_check_script` 回归（含升档中间态钉子）；trigger-evals +1 正（重配话术）/1 负（近邻不触发）。独立验证代理四门对抗核验全过（887 用例 0 失败、15/15 不变量、升档中间态假红 origin/main 实机复现 vs HEAD 修复实证），其抓出的 2 处 MUST-FIX（PIPELINE §四 `tts --plan` 范例 edge 分集复制即跑失败、⑦ 行参考样本未分档）+ 8 项承诺面内漏网已修复（ef338a3）。[PR #29](https://github.com/ThreeFish-AI/to-video/pull/29)（ef5bb57/4c55607/d71a319/ef338a3）；合并后待办：trigger-evals 新旧对拍（同名遮蔽须合并后做）。

**后续防范**：① 成本差数量级悬殊的同类引擎必须显式分档（草声/终声生命周期），默认档取便宜者，贵的档只由用户显式触发；② 一切「按 manifest 实测执法」的门必须先核 manifest 属不属于当前生效配置——换引擎/换档中间态是常态而非异常；③ 显式触发型重配的安全闸复用既有 `.engine` 护栏与 `--allow-voice-switch`，不另造门；④ 文档声明「默认引擎」处（VOICE-CLONING/PIPELINE/README）与 SCHEMA 默认值必须同 commit 对齐，防再出现「文档说 edge、机制默认 indextts」的 Split-Brain。

<a id="I-035"></a>
## I-035：tts_resume 默认 server argv 缺 --use-qwen-emo：story 档（skill 默认配音档）MPS 泄漏自愈后必败

**表因**（2026-10-01，E1《刻意做小》配音实测）：story 档长跑遇 MPS 显存 OOM 后，`tts_resume.py` 自动冷重启的服务 health 显示 `supports_emo_text:false`，续跑客户端对 emo 块（`[block.*]` 台本，story 档标配）合成必然失败——自愈回路对 skill 默认配音档不闭环，须人工带 `--use-qwen-emo` 重启服务再裸跑 tts.py 才能续。

**根因**：`tts_resume.py` 的 `default_server_argv()`（L73-91）硬编码 argv 不含 `--use-qwen-emo`（也不含 `--indextts-version 2.5`/`--host`）；该函数 docstring 声称与 `tts.server_launch_hint` 同构并由 `tests/test_tts_resume.py` 钉死——但 hint 本身或测试快照若同样缺 emo flag，则「单一事实源」自身不完整：`references/07-tts-voice.md` 的启动命令明确带 `--use-qwen-emo`，两处口径已漂移。

**定性**：阻断性缺陷（默认档自愈失效）。

**处理方式**：待子代理（G1 复现=health emo 字段翻转即可判定；G2 修复方向=server_launch_hint 补 flag + default_server_argv 同步 + 测试快照钉死）。

**后续防范**：改 tts_server 启动参数时，hint / default_server_argv / 07 规格 / 测试快照四处同批走。

复盘（2026-10-02，RSI 子代理）：**登记的失败链经 G1 静态核对 + E1 现场日志双重证伪**。①story 档块情感走台本 cue 的**向量**（`tts.py` `resolve_block_vec` → `parse_emo_vector`，`[block.*]` 的 `emo` 字段恒为 `happy:0.6` 向量式，自然语言会被 `parse_emo_vector` 直接报「未知情感键」），服务端 `emo_vector` 不需要 QwenEmotion（`tts_server.py` 仅对 `emo_text` 查 `supports_emo_text`）；②客户端健康门对 story 档只查 `supports_blocks`/`version`/`low_vram`/sampling/seed/`duration_factor`，`supports_emo_text` 仅在 CLI 显式 `--emo-text` 时被查（tts.py 长跑健康门）；③E1 现场 `.temp/tts-resume/server-8766.log`：四次 resume 冷重启**全部** `use_qwen_emo=False`（`>> QwenEmotion not loaded`），块合成持续 200 OK（`Use the specified emotion vector` ×N）——「默认配音档自愈后 emo 必败」不成立，**定性由阻断性降级为非阻断潜在缺陷**；E1 实测当时真正卡住的是 I-036 的水位线问题（人工重启带 `--use-qwen-emo` 只是顺带）。另勘误：启动命令 SSOT 在 [VOICE-CLONING.md §2.3](../../references/VOICE-CLONING.md)（07 只是指针行），且其 `--use-qwen-emo` 标注为**可选**、`--indextts-version 2.5`/`--host` 为服务端缺省等价——「07 规格明确带 flag」的口径表述不准。真实缺口：`--emo-text` 长跑（手册既有特性）冷重启后服务静默降级 → 客户端健康门硬失败 → resume 循环重启至 `--max-restarts` 放弃（自愈器把可续跑变确定性失败）；以及 `server_launch_hint`/`default_server_argv` 与 §2.3 权威命令的显式 flag 口径差。G2 比选：A（登记原方向）缺省 argv 无条件带 `--use-qwen-emo`——否决：与手册「可选」冲突、无条件 +1.5 GiB 常驻强加全部长跑、qwen 权重未下载的机器（§2.4 已登记该失败形态）会把能自愈变启动必败；B（采纳）`tts_resume` 新增 `--use-qwen-emo` 透传（缺省不带、同名映射服务端 flag、`--server-cmd` 下拒收指点写进命令串），`server_launch_hint` 对齐 §2.3 显式 flag + 可选 flag 尾注释，测试快照钉死缺省不含/透传含/与 hint 口径一致；C 通用 `--server-flag` 字符串透传——否决：无校验面 + 已知需求是枚举型（YAGNI）。实施：分支 `ThreeFish-AI/rsi-034-036-emo-memlimit-cue-form`（PR 链接待回填），回归测试 `test_default_server_argv_flags_pinned_to_manual` / `test_use_qwen_emo_passthrough_appends_flag` / `test_use_qwen_emo_rejected_with_custom_server_cmd`。后续防范补充：服务端 flag 语义唯一事实源 = `tts_server.py` parser；hint 显式 flag 集 = §2.3 权威命令；resume 透传参数与之同名映射——三处同批走。独立核验（2026-10-02，第二子代理）：E1 日志复核（≥4 次冷启动全 `use_qwen_emo=False`、159 次 "Use the specified emotion vector" + 165 次 200 OK）与三链代码复核确认降级成立；hint 尾注释 `\`+`#` 形态经 zsh/bash/sh 三口径实测粘贴安全（注释不入 argv）；核验建议①已采纳——hint↔§2.3 手册锚升机器执法（`test_server_launch_hint_flags_anchored_to_manual`，仿 test_tts_mps_oom_contract 读手册先例），「三处同批走」不再只靠纪律。

复盘补（2026-10-02，PR #30 冲突消解复核）：复核子代理**证伪上文「尾注释 `\`+`#` 形态经 zsh/bash/sh 三口径实测粘贴安全」**——其 zsh 口径在 rc 加载态跑（本机 oh-my-zsh lib/misc.zsh 默认 `setopt interactivecomments` 造成遮蔽），macOS 缺省交互 zsh 该选项 OFF：`#` 不是注释，注释文本整体进入服务 argv、被 tts_server argparse 拒收（unrecognized arguments → exit 2），服务起不来且报错无「注释污染」可定位性。修复：hint 命令止于 `--port {port}`（去尾续行符），可选能力改为独立 `: 可选：--use-qwen-emo（…）` 提示行（POSIX `:` no-op 前缀，bash/zsh/sh 粘贴均无害；`--use-qwen-emo in hint` 机器锚子串不受影响）。教训：「粘贴安全」类核验必须在 pristine shell（`zsh -f -i`，无 rc）口径实测。另：本次合并重编号曾盲扫误伤 CHANGELOG §⑦ 与 PIPELINE §五的 I-034 配音两档标号（已回滚）——判据教训：对双侧都改过的文件，终验须锚定「main 侧行逐字节不变」，而非「文件内新号零残留」。

<a id="I-036"></a>
## I-036：--mps-high-ratio env 兜底对「服务端缺省已设限」不生效：水位线开关两层打架

**表因**（同日实测）：传 `--mps-high-ratio 0.0`（resume 注入 `PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0`）冷重启服务后，OOM 报错仍为「当前上限 15.98 GiB」且 health `mps_mem_limit_gib:15.98`；直接给服务端传 `--mps-mem-limit-gib 0` 后 health 该字段变 `None`、泄漏块一次通过——env 兜底路径失效，真开关在服务端 flag。

**根因**：`tts_resume.mps_env()` docstring 自述「env 仅服务自定义 --server-cmd 未带 flag 的场合」，但默认 argv 路径下 `tts_server.py` 的 `--mps-mem-limit-gib` **缺省即设进程水位线**（I-017 行为）——服务端缺省逻辑覆盖/无视了 resume 注入的进程 env，两层各说各话。

**定性**：非阻断改进（参数存在但行为与文档承诺不符；文档已部分承认边界）。

**处理方式**：待子代理（G1 复现=对比两种注入路径的 health 字段；G2 方向=resume 冷重启 argv 直接透传 `--mps-mem-limit-gib`（如新增 `--mps-mem-limit-gib` 透传参数或 mps_env 并入 argv），env 兜底降级为仅自定义 server-cmd 路径并更新 docstring）。

**后续防范**：涉及「缺省已设 X」的服务端参数，客户端编排一律走 flag 透传不走 env 猜测。

复盘（2026-10-02，RSI 子代理）：G2 比选——A「env 兜底继续 + 文档强调局限」否决（缺省命令路径服务端缺省 setter 结构性覆盖 env，文档修不了行为）；B（采纳）`tts_resume` 新增 `--mps-mem-limit-gib` 透传（同名映射 `tts_server.py` flag）+ env 兜底**降级圈定** `--server-cmd` 路径：缺省路径传 `--mps-high-ratio` 改为入口大声拒绝并指路新 flag（静默无效正是本条病理，放过等于埋同一个坑）；C「`--mps-high-ratio` 自动换算 GiB 透传」否决（ratio×recommended 的 recommended 值只有服务端知道，客户端换算引入第二事实源）；D「删除 env 兜底」否决（自定义 `--server-cmd` 命令无 flag 追加通道，env 是唯一手段——降级不删除）。入口防呆次序刻意：值校验（≥0 有限，nan/inf/负数同拦）**先于杀服**——坏值若透传到服务端，冷重启会先杀掉健康服务、新进程才被服务端 argparse 拦下起不来；`--mps-mem-limit-gib` 与 env 旋钮互斥、与 `--server-cmd` 组合拒收（同 I-035 的「编排器不猜用户命令的参数面」）。`mps_env` docstring 与 `--mps-high-ratio` help 同步圈定作用域；PIPELINE.md §三脚本表 MPS 句改写。实施：分支 `ThreeFish-AI/rsi-034-036-emo-memlimit-cue-form`（PR 链接待回填），回归测试 5 条：透传落 argv（0/16.5/缺省三态）/坏值先于杀服拦截/`--server-cmd` 与 env 旋钮双拒收/缺省路径 `--mps-high-ratio` 大声拒绝且指路/env+`--server-cmd` 路径保留放行。独立核验（2026-10-02，第二子代理）：17 参数组合矩阵推演+实测无漏洞、值校验先于杀服经源码序结构性确认、文档三处互洽。备查两条（不改行为）：①`-0.0` 经 `:g` 格式化落成 `-0`（服务端 `>=0` 放行、语义等同 0，仅形态略怪）；②16 GB 级机型服务端缺省额度低于常驻底线时缺省路径**不调 setter**（env 实未被覆盖），`reconcile_mps` 对缺省路径 env 旋钮一刀切拒绝在该机型属过度拒绝——换来的是全机型确定性语义（flag 路径恒有效），取舍保留。

复盘补（2026-10-02，PR #30 复核）：复核子代理抓出拒收矩阵漏口——`reconcile_mps` 的 elif 只守 `--mps-high-ratio`，单独传 `--mps-low-ratio`（缺省路径）误落 mps_env 的「须成对使用」，照做配对后又被同一入口以「env 兜底仅 --server-cmd」驳回——两步矛盾链把用户引上必然被拒的路（与 I-038 登记的「指路不可执行」同类病理）。修复：elif 放宽为 high/low 任一在场即拦（报错覆盖两旋钮并指路 `--mps-mem-limit-gib`），`--mps-low-ratio` help 补 server-cmd 圈定；回归钉 `test_mps_low_ratio_alone_rejected_on_default_argv`（含「未杀服」计数断言）。同批测试加固：`test_mps_high_ratio_env_still_works_with_server_cmd` 升为真触发一次冷重启并断言 `extra_env` 注入（此前 extra_env→start_server 接线全仓零覆盖）、`test_mps_mem_limit_rejects_bad_values_before_killing_server` 补「restart 零调用」钉。

<a id="I-037"></a>
## I-037：覆盖门 cue 形态对 prettier 默认格式化零容错：多行/`{ ` 空格即解析失败

**表因**（同日实测）：场景代码经 prettier 默认格式化（cue 对象多行、`{` 后空行/空格）后 `check_archify_coverage` 只识别 10/18 个 cue；`CUE_OBJ_RE = \{chapterId:...` 要求 `{` 与 `chapterId` 零空白，格式化工具的默认输出直接破坏可解析性。

**根因**：`check_archify_coverage.py` L70 `CUE_OBJ_RE` 正则未容空白；计数断言（声明数=识别数）本意防静默缩水，但把「格式化副作用」也当成了静默缩水。

**定性**：非阻断改进（有 FAIL 报错不静默，但每个并行撰写场景的集都要再修一轮格式）。

**处理方式**：待子代理（G2 方向=`\{\s*chapterId:` 放宽 + 回归测试：多行 cue 对象/`{ ` 空格形态可解析且计数不变；G4=确认宽松化不弱化「同锚句双 cue」「dur 单参」等既有断言）。

**后续防范**：对代理产出代码做正则解析的门，正则先过 prettier 默认输出形态的快照测试。

复盘（2026-10-02，RSI 子代理）：按登记方向修复——`CUE_OBJ_RE` 放宽为 `\{\s*chapterId:`（`{` 后容换行/空格），**其余断言一律不动**（chapterId 仍须首键、`at('句id')` 形态、dur 单参/求和形态、同锚句一致、计数断言）；G4 核对：放宽只增提取覆盖面（合法多行 cue 从「计数失配 FAIL」变为可提取），既有合规单行形态解析结果逐字节不变，块外 `chapterId` 仍走计数断言硬失败——对账口径未弱化。episode 侧 `check_archify.py` 反向 import `extract_cues`（单一提取器），同一放宽自动受益。实施：分支 `ThreeFish-AI/rsi-034-036-emo-memlimit-cue-form`（PR 链接待回填），回归测试 3 条：`test_prettier_multiline_cue_objects_parse`（多行+`{ ` 空格两形态可解析且锚定统计与单行基线逐数一致）/ `test_multiline_cue_still_enforces_at_form`（多行对象 at 形态断言照旧硬失败）/ `test_prettier_form_count_assertion_still_fires`（块外多行 chapterId 仍打计数失配）。独立核验（2026-10-02，第二子代理）：对抗矩阵全过（多行可解析/dur 双参仍 FAIL/锚句时长句分家仍 FAIL/块外计数失配/chapterId 非首键行为与修复前逐位一致，无新弱点）；episode 侧 check_archify 经 extract_cues 无行为回退。**残余风险登记**：`CUE_BLOCK_RE` 的 2200 字符窗未动，prettier 多行化把 cues 数组拉长 ~30–50%，大场景整体格式化后可能超窗触发「声明 N 只识别 0」——失败响亮不静默，但报错文案指向 at/dur 写法、不点名窗口，易误诊；撞上时按新条目处理（扩窗或在报错里点名窗口）。

复盘补（2026-10-02，PR #30 复核）：复核子代理指出引号残差——prettier 出厂默认 `singleQuote=false` 会把字符串翻双引号，只放宽空白不容引号时「容 prettier 默认格式化」只修一半（双引号形态整块零识别、报错仍指向 at/dur 写法易误诊；全机真实语料 828/828 cue 恒单引号，故此前未暴露——属承诺面内的未来风险）。修复：CUE_OBJ_RE/CUE_AT_RE/CUE_DUR_RE 三处引号放宽为 `['"]…['"]`（捕获组序不变，锚句 id 字符类 `[a-z0-9-]+` 与全部形态断言不动，declared 侧计数与引号无关不受影响）；回归钉 `test_prettier_double_quote_cues_parse`（双引号多行形态锚定统计与单引号基线逐数一致）。

复盘补二（2026-10-02，PR #30 评审）：评审抓出引号放宽的同类残差——同一提取循环**第 4 处**单引号正则 `fit:\s*'(stretch|hold|trim)'`（extract_cues 函数体内、不在正则常量块）漏改：`fit: "stretch"` 双引号形态 CUE_OBJ_RE 可匹配、fit 静默解析为 None，下游 check_archify 的 `explicit_stretch` 集合漏收该 cue、「显式 stretch 越界」FAIL 不再触发——该门防的正是渲染期抛错（与 ArchifyRecap.pickFit 同构：自动挡越界降档 hold/trim，唯显式 stretch 越界才渲染期抛错），静默 None 即「少算不报错」病理。修复：fit 正则同步放宽 `['"]…['"]`（值词表 stretch|hold|trim 不动）；回归钉 `test_prettier_double_quote_fit_extracted` 直调 `extract_cues` 观测 fit（CLI 门输出不含 fit，直调单一提取器是唯一可观测面）。教训：对「容 X 格式化」类修复，验收须枚举同一数据流上的**全部**消费者/提取点逐个比对容差口径——三兄弟正则在常量块同批改，函数体内第四处漏网。

<a id="I-038"></a>
## I-038：archify 3.0 产物与录制器断层：无官方支持路径，使用侧兼容层方案未文档化

**表因**（2026-10-01，E1 实测）：archify 3.0 出的 HTML 无 guided-views 模块（JS+容器全无），`record_archify_all.py` 预检 FAIL 且指路「须用仍含该模块的版本重新出图」——但 2.x 无备份可寻（skill 非 git 历史、npm 同名包无关），指路不可执行。E1 以 80 行兼容层绕过（桥接 3.0 原生 `focus.set/view.reveal/view.centerAt` + 播放期 opacity 脉动保帧率 15→62fps），注入器幂等可复现（negentropy E1 `scripts/patch-archify-html.py`）。

**根因**：录制器（`record_archify.py` L815+）硬依赖 `Archify.guidedViews` 五 API，archify 3.0 移除该模块后两侧无桥接层；录制器报错文案写成时的「重新出图」路径在 3.0 时代已不存在。

**定性**：非阻断改进（有 FAIL 报错不静默；每支用 3.0 图的集都要自行重造兼容层）。

**处理方式**：暂缓（G2 方案比选成本高：录制器消费 3.0 原生 focus API vs skill 内置注入器 vs 文档化使用侧方案——三条路线须对比；先由本条沉淀 E1 的可复现实例）。触发条件=下一支集再用 archify 3.0 图时一并比选。

**后续防范**：升 archify major 前先跑 `record_archify_all --dry-run` 预检，断层在制作早期暴露。

<a id="I-039"></a>
## I-039：视频开篇缺乏强留存钩子范式与人机协同决策：首句易平淡、缺「这是 XXX」模式、与核心主干易脱节

**表因**：用户提出（2026-10-02）——视频开篇需要以「这是 XXX ……」模式开头；开头内容需充分吸引人，足够第一时间留住观众；且开篇所讲的「这是 XXX」必须与后文内容主干或核心机制强关联，正好抛出全片核心引子；该入场表述重要性高于视频标题，必须足够慎重，策划期需提供多个优质备选项交给人自主选择。原有流水线中，Stage ② 策划案仅有抽象的「一条主线问题（钩子 → 悬念 → 回答）」，缺少对首句黄金 3–5 秒留存的工程定义与句式范式；Stage ③ 逐字稿首句常沦为平淡介绍或空泛寒暄；Stage ④ 易懂性校验无首句留存与核心引子门禁；且全流程缺少人机协同多候选决策环节。

**根因**：认知模型将开篇钩子视为普通段落的一部分，未将其识别为「高于标题权重的顶级注意力留存入口」；且未建立「强吸引力（3–5s 留存）× 核心主干深度咬合（抛出引子）× 人机协同选型（提供候选备选）」的三维正交规范体系。

**定性**：非阻断改进（用户点名启动，创作规范与质检门禁体系演进）。

**处理方式**：
1. **Stage ② 策划案规格（`references/02-planning.md`）**：确立开篇钩子顶层设计地位（高于视频标题），建立「这是 XXX ……」句式范式与「人机协同钩子候选矩阵」，强制策划期输出 3–5 个不同维度的优质备选 Hook（阐明文本、留存逻辑、核心主干锚点、抛出引子），交给人自主决策；
2. **Stage ③ 逐字稿规格（`references/03-narration.md`）**：确立首句（`p0-01`）「这是 XXX ……」入场铁律，杜绝平庸开场与脱节噱头，并在英文译稿对齐 "This is ..." 模式，在自检清单新增开篇钩子专项核查项；
3. **Stage ④ 校验规格（`references/04-verification.md`）**：在易懂性评审中新增「开篇钩子与核心引子门（Opening Hook & Catalyst Gate）」，并在双语校验中加入首句 Hook 保真度检查，对缺乏「这是 XXX」模式、前 3–5 秒无留存力、与核心主干脱节或无法抛出精准引子的开篇，一律判 `REWRITE`；
4. **Stage ⑤ 成文优化规格（`references/05-prose-refinement.md`）**：L1 结构 pass 强化开篇钩子破题与全片收尾回扣闭环，去机器味表新增 `Z14`（严禁开场平铺直叙与无钩子报幕）；
5. **Stage ⑥ 分镜表规格（`references/06-storyboard.md`）**：新增「开篇首镜视听合力定式（Visual Hook on 0-A / p0-01）」，确保首镜画面与口播形成强视听合力；
6. **SKILL.md**：关键不变量增补开篇钩子铁律。

合并前评审加固（2026-10-02，PR #31 深度评审，21 项）：① 修复台账残留 `<<<<<<< Updated upstream` 冲突标记，并新增全仓冲突标记卫生测试防复发；② 03「下方写作纪律第 3 条」编号引用改名称引用（「术语降落与三拍走查」），免疫未来重排；③ ④ 输出节 / ⑤ §九.4 / stages.toml ⑤ 注释**三处**改动句复核枚举补入开篇钩子门（p0-01 在改动句内时）——⑤ 的 Z14 正是冲着开场去的，此前 ⑤ 改写首句后钩子质量脱管；④ 06 开篇首镜定式移出「四定式」编号组（非「过程具象化」性质）、独立成条，08 实现层镜像同步补落地条目，并裁定 P0 首镜与定式 1（全景坐标先行）的优先级；⑤ 02 候选矩阵补「★ 选定」落盘标记约定与无人工介入降级口径、④ 门补「选定一致性」判据——「人机协同选型」此前无执法面（③ 无从得知选定项）；⑥ stages.toml gate 与 SKILL.md 速查 ② 行双址同步承接候选矩阵；⑦ ④ 门补 zh/en 判定口径（zh 句首即「这是」，「这不是 XXX」否定式悬念钩合法、句首禁寒暄唤语；en 以 "This is" 起头，变体须点名理由），03「通常以」改「如」统一 en 限定词，门标题「黄金 3 秒」改「3–5 秒」；⑧ README 快速上手示例首句改严格「这是」句式（原「你好，这是…」正是 ④ 点名判 REWRITE 的寒暄形态）；⑨ 跨文档一致性测试改行锚共现断言并补 en/Z14/门名锚；⑩ check_script `--pre-tts`/`--lang en` 补 p0-01 句式 WARN（执法载体=④ 评审门，WARN 不 FAIL）；⑪ 05 Z14 补「口播稿」作用域（§八表原会作用于策划案/研究笔记、与 L1-2「结论先行」打架）并修反例、L1 总表行同步；⑫ 07 补开篇块高唤醒情绪提示、09 人工目检清单补开篇首镜条目；⑬ SKILL.md 不变量行修悬空「②」并压缩守住 8000 上限（四道门枚举以 RSI.md 为 SSOT）。完备性批判增量（同日第二轮，4 项）：① quickstart 出厂组件 `assets/quickstart/P0.tsx` 原为「居中标题卡」静止文字墙（每支 hello-video 的 cp 源）——重设计为首秒 oversized accent 视觉锚快速入场（frozen 词表内无冲击原语，skeleton 级升级须全集同步、另走 RSI），README 分镜行同步并纠「ScaleIn」不存在原语的笔误；② evals id 1（①–⑥ 全链输出评测）补钩子断言——候选矩阵 + ★ 选定 + p0-01 句式，原 7 条断言对顶级铁律零可见（evals 2/3 断言全为流程面、不受 quickstart 组件改动影响，trigger-evals 零涉及）；③ [01 §七](../../references/01-source-extraction.md) 映射契约第 1 条加注 P0 首镜优先级（该条「开篇→全景坐标」是参与首镜冲突的第三规范源）；④ SKILL.md RSI 段压缩属路由文本改写，经核 trigger-evals（触发面）与 description 均零涉及、四道门判据语义以 RSI.md 为 SSOT 未变——G3 新旧对拍豁免，据实记录。[PR #31](https://github.com/ThreeFish-AI/to-video/pull/31)（d2a5a1c + 评审加固 commit）。

**后续防范**：凡涉及全片完播率的顶级入口（首句 Hook），一律采取「强范式约束 + 核心关联审查 + 人机协同多候选决策」定式，避免单点随机生成。

<a id="I-040"></a>
## I-040：IndexTTS 启用缺人为触发硬闸：.engine 护栏是变化检测器不是授权门，首次启用与同签名重跑均可无授权实跑

**表因**：用户提出（2026-10-04）——① 制作全程（写稿→校验→成文→分镜→草渲→抽帧 QA→多轮评审→看整体效果试配音）应一律 edge 草声快速配音承担反复调试，IndexTTS-2.5 + 本人声音克隆仅在最后人工显式要求出上线成品时启用、尽可能只启用一次（本地合成小时级太贵）；② 现状机器层拦不住该纪律：`check_voice_marker`（tts.py:504-518）对**无 `.engine` 标记直接放行**（首次启用 indextts——正是升档长跑的入口——不经任何授权判定）、对**签名一致放行**（重配成功后再 `tts`/`all`/`--force`，含改稿后增量重跑，均无闸静默再跑小时级合成）；③ 文档层 07 只到「仅用户显式触发」「未经要求不得启动」，未写明「agent 不得主动提议 IndexTTS」「zh 与 en 各算一次独立人工要求」。

**根因**：`.engine` 签名护栏的设计职责是**变化检测**（防「README 旧命令静默整集换音色」，tts.py:474-477 自述），不是**使用授权**——它回答「音色变了吗」，回答不了「这次昂贵操作被本人允许了吗」。I-034 后续防范③「显式触发型重配复用既有 `.engine` 护栏与 `--allow-voice-switch`、不另造门」把变化检测误当授权门使用，两个形态天然漏放：首次启用（无标记可比）与同签名重跑（无变化可比）。授权证据只能来自**本次命令行里在场的具名声明**，不能来自上次合成的遗留状态。

**定性**：非阻断改进（用户点名启动）。

**方案比选**：四案——A 仅文档纪律自守（否决：I-034 文档「不得启动」即现状，无执法面即漂移，用户被迫再次提出即自证）；B 环境变量授权（否决：写进 shell profile 即持久授权，违背「每次/每语言各一次显式要求」的瞬时语义）；C toml 加 `authorized` 键（否决：toml 是配置事实源不是意图声明，一次写入永久有效，且 `cmd_all` 会透传即一键链可绕）；D 具名 flag `--final-voice`（采纳：在场即证、缺席即拒——每次非 `--plan` 合成命令行里必须在场＝每次启用对应一次人工显式要求的**可审计意图声明**；`all` 结构性不透传、`tts_resume` 入口预检、`--plan` 免闸；edge 下误带归入既有 clone_only 硬失败族防降级）。**修正 I-034 后续防范③**：「不另造门」的前提是 `.engine` 护栏能承载显式触发的执法，如上根因所示不成立；本条升级为「授权型开关必须是命令行级瞬时声明（在场即证、缺席即拒），不得落持久配置或进程环境；与变化检测闸（`--allow-voice-switch`）互补不互替」。

**处理方式**：`scripts/tts.py`（`--final-voice` flag + 主闸置于工程文件读取之前 + edge 侧 clone_only 族收编 + SPEC_07 指针 + docstring 示例）；`scripts/pipeline.py`（tts 子命令透传、`cmd_all` 入口 fail-fast 预检与结构性永不透传、报错引擎中性防误导已重配集）；`scripts/tts_resume.py`（`require_final_voice` 入口预检先于任何冷重启；循环内自愈语义保持 I-022 原样——曾试加「退出码 2 不冷重启」短路，评审判定误泛化后回撤：`tts.py` 对能力失配（如缺 `--use-qwen-emo`、服务端过旧）亦用 `parser.error` 退出 2，其既定修复恰是冷重启）；`scripts/config.py`（SCHEMA `tts.engine` 说明对齐）；`scripts/tts_sample.py`（docstring 纪律注 + 运行时「下一步」hint 补 flag）；`references/07-tts-voice.md`（人为触发原则段、升档闸前置、延续条款——同任务延续免新要求，跨会话以 `--plan` 对账划界：零待合成属恢复操作照带 flag、有待合成即整集重配＝新显式要求、双语独立要求、示例命令全量更新、顺手修正「第 4 步试听」→「闸 3」编号笔误）；`references/10-final-render.md`（TTS 恢复按引擎分派：edge 集免服务直跑，indextts 集零待合成回收 vs 有待合成＝新显式要求）；`SKILL.md` + `references/stages.toml`（gate 双址同步 + 关键不变量 + 预算瘦身守 8000）；`assets/video-skeleton/pipeline.toml.tmpl` 注释 / `assets/workspace/voices/README.md`（scaffold 克隆食谱）/ PIPELINE.md / VOICE-CLONING.md / README.md 同 commit 对齐；tests（test_engine_guard +5，含顺序不变量钉 `test_wrong_signature_marker_cannot_preempt_gate`——错签名不得抢跑授权闸 / test_tts_resume +2 与 FWD 补 flag / test_stages +4 含 all 存在性 guard / test_voice_tiers 锚点）；evals.json id1/id3 负例断言。两轮评审：Round1 三镜头（代码/文档/测试）7 缺陷（存量可执行文案漏 flag ×5、evals id1 示例误导、all 测试空转绿灯）+ Round2 核验与 Staff 终审 4 缺陷（rc==2 误泛化、07/10 跨会话语义矛盾、cmd_all 报错处方误导、台账失实）全数修复。四门核验表见 PR 描述。[PR #33](https://github.com/ThreeFish-AI/to-video/pull/33)（ff986c2）；合并后待办：trigger-evals 新旧对拍（同名遮蔽须合并后做，与 I-034 待办合并）。

**后续防范**：① 授权型开关必须是命令行级瞬时声明（在场即证、缺席即拒），不得落持久配置或进程环境；与变化检测闸互补不互替。② 残余面登记：`tts_sample.py`/`tts_bench.py` 未加机器闸（试听/基准是升档闸的组成部分，文档纪律约束在「用户已显式要求终声」上下文内使用）；HTTP 直连 `tts_server.py` 可绕客户端闸（本闸是 agent 纪律闸不是能力锁）；拷至 ~/tools/index-tts venv 的旧版 tts.py 副本无闸（更新滞后残余）。③ 成本差数量级悬殊的操作（本例：秒级 vs 小时级）默认档之外的一切启用路径，须逐一排查「首次」「同状态重跑」两类变化检测天然盲区。

<a id="I-041"></a>
## I-041：分镜缺少逐镜视觉锁定与过渡边界验收契约

**表因**：文章复盘暴露出，复杂 Morph 或连续状态变形若只写「画面有质感」，缺少可执行的参考、保持、禁止约束；现有抽帧 QA 主要覆盖 beat 头部、句中点和尾句，对形变边界的中间态、文字交接和循环速度连续性没有统一排期入口。

**根因**：Stage ⑥ 的四列表格把视觉意图与动效意图分开，但没有逐镜 Visual Lock 字段；Stage ⑨ 的采样器按叙事句选点，未提供针对过渡窗口与 loop 端点的专用采样模式。

**定性**：非阻断改进（质量门增强；不改变默认 30fps、句边界时序或现有抽帧判据）。

**处理方式**：Stage ⑥ 增加可选 Visual Lock 列与 Morph Continuity 约束；Stage ⑨ 新增 `--transition` 与 `--loop` 抽帧入口，复用 manifest/timing 单一事实源，显式拒绝非法或越界请求；Motion Blur 仅作为 opt-in 规范，不新增默认渲染后端；补充纯函数、参数互斥和转发测试。

**评审加固**：独立 Staff Review 发现并修复五类边界缺陷：Visual Lock 第五列不得改变既有渐黑豁免；`--offset` 不得把被裁掉的边界帧替换成伪样本；过渡范围必须包含 timing 的 `tailSec`；显式 `0` 参数仍须参与互斥校验；过渡/loop 的渐黑豁免须按帧位判定（`_fade_exempt_last`：末位样本落入末句窗口才豁免）——check_frames 的豁免只认列表末位，请求集不覆盖片尾时末位只是普通边界帧，按位次豁免会把真实黑帧吞成绿色体检（注释「末位即时间轴最后样本」只在请求集覆盖尾幕时成立）。另将新模式 seek 精度提高到微秒文本精度，9 个合成视频样本均与请求帧号对齐。

**后续防范**：复杂变形必须先声明参考/保持/禁止三类可观测约束；过渡验收不得以单张 beat 中点代替边界与中间态采样；loop 只验标记主体的端点位置与速度连续性，不把字幕、章节条或全帧像素相等误当作 loop 判据；不得用音乐 BPM 替代旁白句边界时间轴。

**同类问题影响**：适用于 UI 状态演进、机制流程动画、片头循环装置和高风险字幕交接；普通科普镜头无需强制 Morph、Motion Blur 或 loop 检查。

<a id="I-042"></a>
## I-042：SVG Visual Renderer 缺少统一的 frame-to-geometry 原语

**表因**：分集可以手写 SVG `strokeDasharray`、路径 Morph 和沿路径定位，但每集各自实现会重复处理窗口边界、路径长度、切线旋转与非法输入；文章中的“逐笔绘制”和连续 Morph 尚未沉淀为可复用机制。

**根因**：既有 `src/motion/` 只提供数值运动 hook，不承载 SVG 几何；模板没有明确的 Renderer Contract，也没有与 Remotion 版本一致的 SVG path 工具依赖。

**定性**：非阻断改进（新增 opt-in SVG 能力；不改变唯一 Remotion 时间轴、默认 30fps、既有场景和 Canvas/Three.js 策略）。

**处理方式**：模板新增精确同版 `@remotion/paths`；新增 frozen `src/visual/index.ts` 的 path draw/Morph/path-follow 纯函数，以及 `components/VisualLayer.tsx` 的 Remotion frame-driven 封装；测试位于 `video/tests/unit/visual.test.ts`，并通过模板 `pnpm test:visual` 运行；补充边界测试、骨架档位测试，并在 [08 实现规范](../../references/08-remotion-implementation.md) 与 [09 QA 规范](../../references/09-render-qa.md) 建立 Renderer Contract 和 Morph 中间态抽样要求。

**后续防范**：SVG Renderer 不得拥有自己的时间轴；路径主体、身份锚点和色板由场景注入；不得使用 `timer`、`requestAnimationFrame`、`Date.now()`、随机数或帧间状态；`pathLength` 与像素版 `strokeDasharray` 不得在同一元素混用；模板新增 `@remotion/*` 必须与 Remotion 全家桶精确同版并同步 lockfile。

**同类问题影响**：适用于人物描边、机制线路、UI 状态 Morph 和沿路径移动的标签/角色；需要体积、内外结构或大量粒子时仍应分别评估 Three.js 或 Canvas 2D，不把 SVG 原语泛化成所有画面类型的默认答案。

<a id="I-043"></a>
## I-043：场景 TSX 中带引号的 `'theme.xxx'` 死字符串零门覆盖

**表因**：negentropy 工作区 ep1 提交 b542a2ae5 做「裸 hex → theme 常量收敛」的批量替换把引号一并保留，`background: '#0B0E13'` 变成 `background: 'theme.bgDeep'`（字符串字面量而非常量引用），共 12 处（P1:2/P2:7/P3:2/P5:1）。`'theme.bgDeep'` 是非法 CSS 色值，浏览器渲染时静默丢弃、背景透明——深底场景与画布底色差异小，肉眼与像素级 QA 双双看不出，直到评审用 `git show` 逐行对账才揭穿。

**根因**：三层门对该形态集体失明——① `tsc` 放行：React `CSSProperties` 的样式值类型是 `string`，任何字符串都合法（`--strict` 下最小实验复验 rc=0）；② 既有「裸 hex 字面量 vs theme.ts 登记集」探针（`qa_frames.py --check-theme`、`check_series.py` 规则 4）的输入面分别是 theme.ts 与 accents 登记表，不扫 scenes/*.tsx；③ `check_script.py` 的 TSX 扫描家族（复述口播/未翻译文字/beat 互比/动效互比）查的都是文本内容与调用结构，无一条查样式值的取值形态——「引号内整串恰为 theme 成员路径」这一缺陷签名在全仓 scripts 中零覆盖（grep 实证）。

**定性**：阻断性缺陷（产物级渲染错误实锤 12 处；修复本身即收益，走快速通道但 G1–G4 一道不省）。

**处理方式**：`scripts/check_script.py` 新增 `check_quoted_theme_literals`（FAIL，缺省执法、无需 flag——同 I-007 的 ISSUE-168 立场，忘带 flag = 检查面静默缩小；语言无关、只在主稿执法、--pre-tts 不跑因场景未写）。判据窄到零误报：逐行扫描 `video/src/scenes/*.tsx` 与 `video/src/components/*.tsx`，引号内**整串**恰为 `theme.<标识符>`（单/双引号同罪）才命中——长文案含子串、注释行（`//`、`{/* */}`、JSDoc `*`）、`theme.ts` 文件名字面引用（agent-skills 集图表配色 code 标注先例）全部豁免；同行同串去重；命中行或其上一行注 `quoted-theme-ok: <理由>` 降 WARN 留痕（同 caption-dup-ok 立场：逃逸口必须存在且必须被记录）。校准：对内容工作区 15 集 248 个创作层 TSX 实跑，现存裸形态命中仅 agent-skills P5.tsx:434 一处（合法上屏，词表豁免），门命中 0、误报 0；历史快照 b542a2ae5 的 12 处全部命中且行号精确。references/08 规则 7 补判据说明；回归测试 +8（事故行锚定/常量引用不报/注释跳过/文件名豁免/整串判据/豁免注记/双引号与 components 扫面/同行去重），撤修复（注释 main 中的调用）即 4 条命中型用例全失败，恢复后 8/8 过。[PR #35](https://github.com/ThreeFish-AI/to-video/pull/35)（113e838 + 台账补登 f7b42dd）。

**后续防范**：批量替换裸色值改读 theme 常量时，替换产物必须验证「新形态真实在场」——grep 引号包裹的旧产物（如 `'theme\.`）计数须为零、裸引用新形态计数须为正，双向核对（negentropy MEMORY 已有同款条目：quoted-theme-replace-needs-positive-verify）。凡「把值换成常量引用」类机械改动，验收判据是引用关系的成立而不是字面量的存在。

**同类问题影响**：适用于一切「字符串形态恰与标识符形态同构」的替换类事故（如把 `'useMemo'` 误当 `useMemo` 调用、把 token 名写进文案却没接线）；对 en 版 TSX 同样适用（本门语言无关）。残余面：反引号模板串（含插值时整串判据失效）不抓，family 上无事故先例；`video/src` 其余目录（design/、Root.tsx 等）不在扫面，与 check_script 既有 TSX 扫描家族口径一致。**已知误报方向**（独立核验实测确认，当前 15 集零实害）：豁免判据只认**整行注释**，行尾注释中出现的引号死串形态（如 `background: theme.bgDeep, // 曾写 'theme.bgDeep'` 旧写法留痕）、屏显文本/模板字符串语境中整串恰为 token 名或内嵌单/双引号形态的字面量会被门命中——处置 = 命中行注 `quoted-theme-ok: <理由>` 留痕降 WARN（后续版本可把行尾注释并入豁免判据，须先积累真实场景再动判据）。

<a id="I-044"></a>
## I-044：tts.duration_factor 无配置通道：可执行参数只活在散文里，「唯一来源」承诺对它失效

**表因**（2026-10-05，negentropy ep1 复盘发现）：以 `--duration-factor 1.24` 录制全片配音的集（story 风格预设默认 df=1.0，实测校准 1.24 才落入时长硬窗），其 `pipeline.toml` 文件头声明「本集可执行参数的**唯一来源**」、README ③ 又写「配音参数全部取自 pipeline.toml，勿在命令行另写」——而 df 无处可写，只能以「⚠️ 例外注记」形式活在两处散文注释里。复现断裂实锤（`--plan` 对账实证，零合成）：以 df=1.24 摘要写桩集内缓存后，照编排器口径重跑（无 df token → tts.py 回落 story 预设 1.0）整块缓存全失配（「待合成 1 块 / 3 句 · 已整块缓存 0 块」），直调 `tts.py --duration-factor 1.24` 则整块命中（「待合成 0 块 / 0 句」）——141 句全集即整集重配（小时级），且回落 1.0 后实测时长门 FAIL。配置层同证：`duration_factor = 1.24` 写进 toml 后 `config.resolve` 原样透传（未声明、无来源登记），`config.validate` 仅 WARN「未知键 tts.duration_factor（无人读取）」。

**根因**：df 是合法的 per-episode 可执行参数（进 `digest_indextts` 摘要、影响全部合成结果），但 SCHEMA 从未给它键位——「SCHEMA 是默认值唯一来源、toml 只写偏离」的制度对它结构性缺位；ep1 的 R11 收口（pipeline.toml+README 注「重录须直调 tts.py」）是止血不是修复：散文例外条款正是 ISSUE-161 立论要消灭的形态（可执行参数不落散文文档），且每支校准集都要各自维护一份例外注记，承诺破缺持续累积。

**定性**：非阻断改进（有 `--plan` 对账与注记兜底不静默；但承诺破缺 + 复现路径依赖人读注释，属「契约不清致代理误用」族）。

**处理方式**：候选比选四案——(a) SCHEMA 增键 + 编排器透传（采纳）；(b) 仅文档化「须直调」（否决：维持承诺破缺，ep1 现状即此案的反证）；(c) 命名风格预设承载慢速档（否决：df 是**连续的** per-episode 时长硬窗校准值，非可跨集复用的离散听感档位；离散化会为每个新校准值改机制仓 + 孪生档污染 STYLE_PRESETS 生产/候选分界——预设承载跨集风格、SCHEMA 键承载本集校准，两机制正交）；(d) 环境变量（否决：`ENV_OVERRIDES` 既定立场「仅机器属性」，env 覆盖使同一 toml 两机产出不同摘要，与缓存确定性直接冲突）。落地：`scripts/config.py` SCHEMA 新增 `tts.duration_factor`（float，缺省 None＝沿用 style 预设；取值域 [0.5, 2.0]＝tts.py `--duration-factor` 既有 parser.error 同域，TOML 字面量 nan/inf 一并拦；edge 集误写给点名 WARN——同 tts.lang「静默忽略会让人误以为改了参数」口径；逐语言覆写表 `_TTS_EN_KEYS` 不收——语速按整集硬窗校准、双语继承，en 误写给白名单 FAIL）；`scripts/pipeline.py` tts 子命令 indextts 分支透传（落点与 `--style` 同构，紧跟其后）。**键缺省 ⇒ 命令行字节不变 ⇒ 摘要不变 ⇒ 存量集零重合成**：测试逐 token 钉死历史命令形态（非只查「不含 token」——防插入位置漂移漏网）；digest 层补「df 参与摘要」显式钉（同句两档 df 摘要必不同，即本条失配机理的机制依据）。文档同步：PIPELINE.md 字段表（自称字段 SSOT）、07 重配流程第 3 步（首配即定值纪律）、VOICE-CLONING §4.3（配置通道指针）、`pipeline.toml.tmpl` 注释预置。回归 10 条（test_config 5 / test_stages 4 / test_digest 1 + 撤修复实证：仅藏实现文件跑新测试 6 条即红；首条 commit 信息曾误记「12 条」，2026-10-06 核验收口订正——分项 5+4+1 与 grep 实数 10 为准）；`tts_resume.py` 走 `--` 原样转发天然覆盖，零改动；I-040 `--final-voice` 硬闸与 `all` 结构性永不透传不变量逐一核对未触碰。**核验收口**（2026-10-06，独立核验 PASS-with-notes 两条注记）：① validate 类型分支显式排除 bool（`isinstance(val, bool) and typ is not bool` 先于「整数不苛求」分支）——TOML `duration_factor = true` 此前被收编成 1.0 静默放行（直调 tts.py 到 argparse 才以英文报错、编排器路径静默变 1.0），现在配置门即给可读 FAIL；该分支为全 SCHEMA 数值键共用，bool 键自身（`archify.forbid_inset`）经 `typ is not bool` 豁免零波及，真集 grep 实证 bool 只写在 bool 键；+2 测（bool FAIL 可读 / bool 键自身不受误伤）。② 台账与 commit 元数字归一（本段）。[PR #36](https://github.com/ThreeFish-AI/to-video/pull/36)（主实现 2f47e8b + 核验收口 1cbbf38）。**评审加固**（2026-10-06，review-once 独立盲审 3×P3）：① 校准值测试的断言与注释对齐 cfg 实际行为——int 字面量 cfg 保留 int（validate 收编只改局部变量不写回），断言改类型敏感、注释改「下游经 tts.py argparse 归一」；② 逐语言覆写引擎非 indextts 时 df 点名 WARN（同「静默忽略必须点名」口径；条件含基础层判定防与基础层 WARN 双报）；③ 基础层 df WARN 收敛为「无任何 indextts 生效语言才点名」（混合形态——基础 edge + en 覆写 indextts——df 对 en 真实透传（cmd_tts 命令字节实证），原「忽略」文案失真、诱导删键即 en 静默变速整集重配）。②③ 共 +2 测（共 14：test_config 9 / test_stages 4 / test_digest 1）。

**后续防范**：新增可执行参数（进缓存摘要/影响合成结果的旋钮）必须同批审视其配置承载位——SCHEMA 无键位即「唯一来源」承诺的存量破缺，不得以散文例外注记收口；散文注记只许作**临时**止血（登记触发条件），机制通道落地后回改。离散预设（STYLE_PRESETS）与连续校准（SCHEMA 数值键）是正交的两类承载位：跨集复用的听感档位走预设（试听定档），本集数值对齐走 toml 键（实测校准），勿互相借道。

**同类问题影响**：存量以非预设 df 录制的集（目前已知 negentropy ep1 df=1.24）在通道合并后可回改编排器路径——把例外注记换成 toml 一行 `duration_factor = 1.24`，重跑 `--plan` 应显示零待合成（值相同摘要不变）；换 worktree/换机重建不再依赖 README 注记的人读纪律。以预设 df 录制的集零波及。

<a id="I-045"></a>
## I-045：tts_bench.check_env 恒 return True，「环境硬门」名存实亡

**表因**：`tts_bench.py --check-only` 恒退出 0；main 中「环境门未通过」分支不可达。
**根因**：`check_env` 的 `strict` 形参从未读取，`ok` 初始化 `True` 后交换区/内存/端口占用各分支只 print 不置 False——docstring 声称「唯一硬门是已有其它 IndexTTS 实例」但 others 同样不拦（preening 测绘静态证实；2026-10-06 S8 仅剥除死形参，门语义未动。原登记号 I-043 与先合入的 PR #35 撞号，让位重编号）。
**定性**：疑似阻断性缺陷（A/B 基准前置门失效，环境不合格时耗时结论不可信），待 G1 实机复现定性。
**处理方式**：待复现后修复——恢复 ok 置 False 判定或显式改 docstring 为「纯报告」二选一，须与「静态指标一律只作告警」的历史注释对质后定案。
**后续防范**：门函数的布尔返回值必须有置 False 的可达路径，否则改为报告函数命名（report_env）。
**同类问题影响**：凡「返回 bool 的门」皆可静态扫描「恒真路径」复核（preening 审计方法可复用）。

<a id="I-046"></a>
## I-046：test_config 机制常数期望值未感知 story 分档默认（集成模式预存红）

**表因**：集成模式（TO_VIDEO_TEST_WORKSPACE）下 `test_real_episodes_resolve_identically_to_literal_values` 对 `agent-skills-video` 断言 `narration.chars_per_min == 280` 实得 254（2026-10-06 基线即红，单仓模式不受影响）。
**根因**：I-021 引入 `chars_per_min` 默认层按 `tts.style` 分档（story=254），该测试的 `LITERALS_BEFORE_DELETION` 仍按单一默认 280 书写；新入语料集为 story 档即触发。
**定性**：非阻断改进（测试预期 vs 分档语义漂移；单仓全绿、CI 无感）。
**处理方式**：待办——期望值构造改为「按集生效 style 查 STYLE_CHARS_PER_MIN 分档」或对 story 集点名豁免；改断言属预期变更，走 RSI 常规流程。
**后续防范**：钉「删除前字面值」的等价变换测试，其期望值应从 SCHEMA/分档表派生而非手抄，防分档演进再漂移。
**同类问题影响**：`negentropy` 工作区新增 story 档集都会触发；内容仓补 LICENSE（5 集缺 source-archive/LICENSE 的同批预存红）在内容侧另行处理。

<a id="I-047"></a>
## I-047：「终渲=Edge」配音档位未显式声明：规格措辞构成「终渲≈终声≈IndexTTS」滑动面

**表因**：用户 2026-10-06 需再次澄清配音档位（原话：「在终渲中使用的配音依旧是 Edge，而不是 TTS Index。只有在所有工作都完成了，且人工审核后认为视频已达到可发布状态时，人工触发我的声音克隆配音时，才需要启用 TTS Index。在整个制作过程中，全部都使用 Edge 进行配音。」）——澄清的必要性本身即缺陷证据：多处规格措辞可被读出「终渲阶段应启用/已启用 IndexTTS」。具体滑动面：① [10 前置行](../../references/10-final-render.md)「音频已冻结（B 遍完成）」以两遍法（IndexTTS sunny 存量概念）术语作终渲前置，字面把克隆两遍写成终渲必要条件；② 10 终渲节零配音语义——未声明终渲只消费既有音轨（`cmd_render` 机制上从不分派 TTS，规格却空白，读者只能从档位术语反推）；③ [SKILL](../../SKILL.md) frontmatter「制作期 edge-tts 草声默认」与速查 ⑦ 行「（制作期）」限定词暗含交付期另有一档；速查 ⑩ 行零配音语义；④ [07 两档表](../../references/07-tts-voice.md)草声时机枚制止于「试配音」不含终渲/交付；「迭代与定稿」只有升档单边叙事，缺「不点名＝以 edge 草声直接终渲交付」对偶路径；完成门「终声完成后…才算交付」可读作交付前须有克隆终声。

**根因**：两层历史措辞叠加。定义层：I-034 台账把终声定义为「交付音色」，字面等价「终渲（交付）≈终声≈IndexTTS」（07:15「以 edge 为终声交付的集（合法路径）」——本条⑧复审落词「edge 终声集」——与 10 换机 runbook 的「TTS 恢复（按引擎分派，I-040）」节已在事实上修正它，但两档表叙事未回收）；触发层：I-040 台账表因「仅在最后人工显式要求出上线成品时启用」把启用时点绑在「出成品」上——正确的语义是克隆重配是成品渲之外/之后的独立人工触发步骤，成品渲本身仍 edge。机制面自始正确（`--final-voice` 硬闸、`all` 拒克隆、`cmd_render` 无 TTS 分派、evals id3 已有终版负例断言），缺的只是「终渲消费哪档音轨」的显式规格声明与执法锚点。

**定性**：非阻断改进（规格措辞与执法锚点补齐；零脚本行为改动——`render --final` 仅 help 文案补充「沿用既有音轨，不触发 TTS」；用户点名启动）。

**处理方式**：[PR #37](https://github.com/ThreeFish-AI/to-video/pull/37)（commit c80b990，分支 `ThreeFish-AI/rsi-045-final-render-edge-voice`；原登记号 I-045 与先合入 PR #38 的 tts_bench 条目撞号——该条目自身亦因 I-043 撞号让位占用 045——按让位重编号先例改为 I-047）。① 10：前置行中性化（末次 TTS 产物即可——默认 edge，克隆重配仅显式触发后存在，不是终渲前置）、终渲节首补「终渲只消费既有音轨」「不触发任何 TTS」（同句双强调，中间隔音轨路径括注）与「直接以 edge 成片交付即合法路径」、交付清单 A/B 遍措辞改「末次 TTS 后又位移过——edge 或克隆皆同」；② 07：草声时机枚举补「→终渲/交付」、迭代定稿补「不点名＝以 edge 草声直接终渲交付」对偶路径、完成门改「末次 TTS 完成后（edge 或克隆皆同）」；③ SKILL：frontmatter「制作期」→「全程（含终渲与交付）」、速查 ⑦「（制作期）」→「（全程默认）」、速查 ⑩ 做什么列补「终渲沿用既有音轨（未显式重配即 edge 成片）」（不动 gate 列——避免与 stages.toml 双址同步义务；刻意不落在工作流步骤 7 注释——8000 字符预算下与 ⑩ 行二选一）、关键不变量补终渲细化括注「含终渲与交付，终渲不自动升档」；④ VOICE-CLONING §八与 README「两档配音」条目「制作期」同步对齐（README 补对偶交付路径半句）；⑤ `pipeline.py` `render --final` help 补「沿用既有音轨，不触发 TTS」；⑥ test_voice_tiers 新增 2 锚点测试（终渲音轨消费/对偶路径，含 B 遍/A 遍两遍法术语负例锚与不变量括注锚）；⑦ 为守 SKILL 正文 8000 字符硬预算（main 侧贴线 7998）做等量压缩（I-040 同款手法）：相邻技能 CAD 安装命令下沉 references/08 换指针、RSI 段示例枚举（脚本报错、命令失败、规格漂移等）删减；⑧ 复审追加（PR #37 Review 三 Finding）：模板 [tts] 头注「制作期」→「全程（含终渲与交付）」同词对齐并补对偶交付路径（[pipeline.toml 模板](../../assets/video-skeleton/pipeline.toml.tmpl)，残存旧口径的唯一 shipped 面）＋模板头注锚点测试；07:15 落词「edge 终声集」使 10:9/10:88 指向 07『两档生命周期』的引用获得同词锚点（根因段 07:15 引语按时代一致性仍引 base 原词）；test_voice_tiers 10 侧锚串换新句独有指纹「直接以 edge 成片交付」（原「edge 终声集」系 10 换机 runbook 存量术语，base 即有、断言可平凡满足）。历史台账（I-034/040 原条目）与 CHANGELOG 历史条目零触碰。

**后续防范**：终渲/交付不自动升档、不触发任何 TTS——「终渲」是渲染开关、「终声」是音轨档位，两个概念不得互为定义；写终渲相关规格禁用 A/B 遍等两遍法术语作前置（那是 IndexTTS 存量集概念）；档位枚举必须同时写升档与不点名两条路径，单边升档叙事＝滑动面；配音授权语义表述统一为「人工审核认定可发布 → 本人显式点名 → 才启用」，不得把启用时点绑在「出成品」上。

**同类问题影响**：凡只消费既有产物、不触发上游合成的阶段（⑩ captions/deliver 同理）都适用「阶段说明须声明其消费的产物档位」规则；机制正确而规格空白的领域，优先补显式声明+锚点执法而非再造机制门。

<a id="I-048"></a>
## I-048：镜头语言·节奏·动画原则等导演知识全仓零覆盖：视频专业表达缺理论坐标系

**表因**：用户点名要求融入「专业动画制作导演」的知识与机制以提升视频专业性与表达能力；调研实证（2026-10-07，双 Explore + 六路联网调研）：`景别`/`运镜`/`anticipation`/`staging`/`eye-trace`/`转场语义`/`视觉节奏曲线` 在 references/scripts/tests/SKILL 全仓零命中——导演语言体系性缺失，仅有零散实战定式（四定式 I-032、Visual Hook I-039、Morph Continuity、声音表演导演规则 03:99-107——音频侧有导演学、视觉侧无对应物）。

**根因**：既有视觉质量资产是「实战事故驱动的补丁式积累」，每条都有实证锚点但无理论坐标系组织——补丁只在已知失败形态上生效，未知形态（节奏均质化、焦点漂移、眼动跳切、镜头无动机）无判据可依。08 运动层（frozen）只管「怎么动」的机制正确，MODELING-PLAYBOOK 只管「画什么」的策略经验，「怎么导」（景别/运镜/转场/节奏/构图/动画原则）恰落两层都不管的夹缝。

**定性**：非阻断改进（知识融入·用户点名启动；零 parser/frozen/stages.toml/机器门改动）。

**处理方式**：[PR #41](https://github.com/ThreeFish-AI/vibe-video/pull/41)（commit 006125d，分支 `ThreeFish-AI/rsi-048-directing-craft`）。新建 [DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md)（工艺层 SSOT，六节+28 反模式表）+ [研究文档](../research/directing-craft.md)（G2 比选存证+数据契约 roadmap）；⑥ 规格 `@shot:` 景别约定（落画面列，check_motion 不读该列零干扰，误写动效列得「不在词表」WARN 免费护栏）；②⑥⑧⑨ 四阶段规格注入指针+核心规范（⑤ 冻结清单另加 `@shot` 记号）；09 目检清单 +「导演级四维」（焦点/节奏/连续性/静音语义）；SKILL 按需加载表 +1 行（等量压缩保 8000 预算）；05 §七.4 冻结清单加 `@shot`；tests/test_directing_craft.py 5 锚点 + test_check_script 2 护栏钉。机械门族（@cam 词表门/eye-trace/read-time lint）作为后续 RSI roadmap 存证于研究文档——「先有数据再有门」，首集 @shot 实践产出校准数据后再立项。

**后续防范**：新增视觉质量维度先查 DIRECTING-CRAFT 是否已有判据，再决定立新定式或扩展词表；导演经验（构图/隐喻类）仍走建模手册策展分支，镜头语言/节奏类归 DIRECTING-CRAFT——两层候选不互投。

**同类问题影响**：02/06/08/09 四阶段规格的视觉规划面；后续若 @shot 标注使用率与失约样本积累（≥2 集），触发机械门族 RSI（触发条件详见研究文档 roadmap 节）。

<a id="I-049"></a>
## I-049：字幕单行约束未规定长句切换，内容门与渲染层之间存在语义断层

**表因**：实际终渲中，过长的 zh 片头字幕在字幕容器内自动折成两行；即使 `Subtitle.tsx` 已有 `whiteSpace: 'nowrap'` 路径，系列片头等 seeded 组件仍可能保留 `overflowWrap: 'break-word'`，且 Stage ⑥ 只写「底部单行」没有规定长句如何前后切换。

**根因**：字幕规范只声明结果形态，没有把「内容长度门 → 语义拆句 → 连续窗口 cross-fade → 抽帧验收」固化为完整契约；内容层、Remotion 实现层与 Stage ⑨ QA 层因此各自拥有局部规则，缺少同一条不变量。

**定性**：非阻断改进（补齐字幕内容与渲染契约；既有 frozen `Subtitle.tsx` 机制不变；用户在终渲验收中显式提出）。

**处理方式**：[PR #40](https://github.com/ThreeFish-AI/vibe-video/pull/40)。原登记号 I-048 与先合入的 PR #41（导演手艺知识库）撞号——按「首创得号」纪律让位重编号为 I-049。更新 [06 分镜规格](../../references/06-storyboard.md)、[08 Remotion 实现规格](../../references/08-remotion-implementation.md) 与 [09 渲染 QA](../../references/09-render-qa.md)：zh 强制单行；过长句必须按语义边界拆为连续字幕窗口并用淡入淡出切换；禁止依赖自动换行、压缩字距、持续缩小字号或画布外溢；抽帧验收覆盖第二行、裁切、挤压、外溢及切换帧。视频侧同步修复系列片头组件，将两句长字幕拆为五个单行显示窗口并完成 IndexTTS 2.5 终声集的终渲验收。

**后续防范**：字幕内容门与 `fitText` 渲染适配不得互相替代；zh 字幕出现第二行即 FAIL，优先回到 narration/storyboard 在语义边界拆句，再回到 Remotion 做窗口时序；每次字幕布局变更必须抽查长句本身及其前后切换帧。

**同类问题影响**：所有自定义字幕 overlay、系列片头和未来双语字幕都适用该边界；en 仍按 frozen `Subtitle.tsx` 的两行 `textWrap: balance` 回落规则处理，不得把 zh 的单行约束泛化为英文实现。

<a id="I-050"></a>
## I-050：check_series 规则1 只扫 narration.md，组件口播字面量（NARRATION/SUBS）是顺序词执法盲区

**表因**（2026-10-08，上游 ISSUE-208 回流）：Claude Code 系列片头组件 `series-intro.tsx` 的 NARRATION/SUBS 字面量口播首词「本系列视频」违反系列禁词表（顺序词），`check_series.py` 规则1 全绿漏放行——该组件在 `video/src/components/` 而非 `scenes/`，连规则 7 的 AUDIENCE_GLOBS 都不覆盖；靠 2026-10-07 评审轮人工按禁词表核对才发现，收口须重配音（take 18.08s）并按新静音带全量重排 T 表（上游修复 commit 595b8bfdf）。上游台账：<https://github.com/ThreeFish-AI/maxwell/blob/c7e59d5e35bc4430c535d944cf988fa1b2f26ee3/docs/.agents/issue.md#I-208>（钉 commit；原分支 ThreeFish-AI/claude-code-video-opening 已随上游合并删除，条目合入后由 ISSUE-208 重编号为 I-208）。

**根因**：规则1 的受检面枚举只含 narration.md / narration.en.md，而系列片头口播是独立音轨资产、设计上**不入** narration SSOT——narration 扫描对它结构性失明。「口播永不出现顺序词」的不变量覆盖一切口播面，受检面枚举却漏了组件字面量这一承载形态（机制纵容了它）。

**定性**：阻断性缺陷（机器门漏放行已上线违规口播；收口代价＝整段重配音 + 重排 T 表）。

**处理方式**：[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42)（commit 1b34f55，分支 ThreeFish-AI/rsi-050-series-intro-knowledge-batch）。`scripts/check_series.py` 规则1 新增扫描面：`episodes/*/video/src/{scenes,components}/*.tsx` 中 `const (NARRATION|SUBS) = …;` 块（DOTALL 非贪婪到首个分号）内的单/双引号字符串字面量，过 ORDINAL_WORDS / EN_ORDINAL_WORDS / 他集标题互查（跨系列全局、与 narration 扫描同权；组件按宿主集路径段排除自身标题）。容器名 NARRATION/SUBS 硬编码为机制契约，不进 toml——与 course_series_ids 的内容策略分置。方案比选：**B**（全量扫 tsx 观众层文本）否决——实测误伤 self-evolving 系 P6Ending.tsx 合法视觉层 `ep: '第一集'` 进度卡序数词（「序号活在视觉层」是既定不变量；常假报的门等于被关掉的门）；**C**（组件口播与 narration.md 对账）否决——片头口播设计上就不入 narration.md（独立音轨资产契约），对账要么恒 FAIL 要么排除后零对象，结构性不可行。红绿闭环：tests/test_check_series.py 新节「组件口播字面量（I-050）」首版 +7、评审加固后共 23 例（NARRATION 顺序词 FAIL 事故复刻 / SUBS 数组序数词 FAIL / 场景内联视觉层序数词 PASS 钉死方案 B 否决 / 干净容器 PASS / en 顺序词 FAIL / 他集标题 FAIL / 宿主集自身标题 PASS），扩面前 4 条命中型用例全红（rc==0 漏放行）、扩面后全绿。**评审加固**（2026-10-08，PR #42 评审 15 条，+16 例）：①单引号空串 `''` 曾让 `group(1) or group(2)` 取到 None、`t in s` 抛 TypeError（规则1 整体崩溃、其余规则不再执行，fail-closed 但门不可用）——改词法单元逐项取、`is not None` 判；②类型注解 `const X: T =` 与 en 后缀 `NARRATION_EN`/`SUBS_EN` 曾整块逃出执法面；③无分号写法（合法 TS）曾被 `.*?;` 吞到后文视觉层造成假 FAIL（与「常假报的门等于被关掉的门」冲突）——容器体改终止于分号 / 下一条声明起点 / 文件尾；④注释内分号曾截断容器体、注释内字符串曾被误收——体内按词法单元跳过注释；⑤他集标题被 `+` 折行或 SUBS 切窗切在两个字面量之间曾静默漏检——改按容器内字面量拼接串判（顺序词仍逐字面量判）。另补 scenes/ 路径、跨系列、容器边界三条变异杀手（首版 7 例在收窄 glob / 收窄候选标题 / 贪婪匹配下仍全绿）。真实树对拍：修复前组件（595b8bfdf^ 版本）放入 15 集真实 series.json 的 tmp 工作区，旧门规则1 零命中、新门报出 NARRATION/SUBS 两条「本系列」FAIL；修复后真实工作区（negentropy ulaanbaatar-v1）新门 FAIL 0（存量 WARN 5 条为规则 6 既有，零新增误报）。PIPELINE.md 脚本表与 03 系列纪律条同步。

**后续防范**：新增口播承载形态（片头/预告/品牌声画组件）时，口播文本一律进 NARRATION/SUBS 命名容器——容器名是规则1 扩面的执法锚（命名约定见 references/SERIES-INTRO.md §五，I-051）；改稿先过机器门、再人工核对禁词表（机器门拦形态、人工拦语义——五同步检查单第 5 条）。已知残余不改判（近似口径，同 check_scenes 家族既定声明）以 `scripts/check_series.py` 容器正则旁注为**唯一声明处**，此处不复述（评审实证原三处声明互相不一致）。

**同类问题影响**：所有独立挂载音轨的组件（片头、预告、品牌声画）；en 侧组件口播（EN_ORDINAL_WORDS 同权执法）；两集字幕容器复述口播的形态（SUBS 与 NARRATION 同容器族执法）。

<a id="I-051"></a>
## I-051：系列片头资产契约零覆盖：独立音轨/T 表方法论/改稿五同步无 SSOT 落册

**表因**：系列片头的资产形态知识（独立音轨不入 narration、静音带 T 表实测方法论、改稿五同步、双语 drift 登记、NARRATION/SUBS 容器命名）全部活在单集组件头注与上游事故台账里——skill 仓 references 零覆盖，`check_series.py` 规则1 扩面（I-050）落地的机制契约「容器名 NARRATION/SUBS 是命名约定」在册面上无发现通道；下一系列做片头只能靠考古上游 commit。

**根因**：片头资产是「分集口播」（03 管）、「配音档位」（07 管）、「骨架档位」（08 管）、「抽帧验收」（09 管）都不管的夹缝层——上游 ISSUE-208 的三方漂移（文案/字幕/音轨）正是该夹缝无册可依的实证；知识只随事故逐条补丁，未结晶成资产契约。

**定性**：非阻断改进（知识融入·攒批启动；零 parser/frozen/机器门改动）。

**处理方式**：[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42)（commit 3e08878，分支 ThreeFish-AI/rsi-050-series-intro-knowledge-batch）。新建 [references/SERIES-INTRO.md](../../references/SERIES-INTRO.md)（资产层 SSOT，五节 ≤55 行：资产形态契约——独立音轨 gitignored/不入 narration SSOT 且显式声明这不是不变量 2 的例外而是系列级资产与分集 narration 并行/leadInSec 仍读 timing.json 的时序归属/五集同构 seeded 复制与逐集差异全数据驱动；静音带实测 T 表方法论——三阈值一致口径/起播偏移/词首非对称吸收/顿号间隙实测优先/改稿重测只改 T 表/重排后三处派生注释穷举对账且先排 T 后改注；改稿五同步检查单；双语 drift 登记范式；口播容器命名约定——文档执法互锚）。**评审订正**（2026-10-08，PR #42 评审）：①点火口径声明片头例外——片头点火是反应式脉冲（词首实测后 +4 帧触发），区别于 DIRECTING-CRAFT §5.1 正片预判式入场，不外推正片，M-005 同步收窄并指向 DC §5.1；②seeded 组件内偏离写组件头注、不进 `[[skeleton.drift]]`（该面只收受门档位路径，登记 seeded 路径会令 verify_skeleton 载入期退出）；③`$V/refs.toml` 记法、不变量改带 RSI 前缀链接、mech 派生口径订正。**实测数字不入册**：take 时长/阈值/帧数一律留在各集组件 T 表头注作 SSOT（防数字时鲜性，ISSUE-179 活数据教训：<https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-179>）；命令全用 $T/$W/$P/$V 记法；音色只写 refs.toml 指纹记法不写样本文件名（生物特征纪律）。入链：07（独立音轨配方）/08（seeded 组件与 components/ 约定）/09（T 表验收目检条）各 +1 行指针、03 系列纪律条补约定链接、SKILL.md 按需加载表 +1 行（等量压缩守 8000 字符：GL 行/重配音行尾/双语行/排障行/ADVANCED 行五处压缩共 57 字符，压缩后 7996/8000，全部避开测试锚串）、knowledge-map references 表 +1 行（同 commit 纪律义务）。回归：tests/test_series_intro.py 5 锚点（存在+目录+≤500 行 / 07-08-09 指针 / 单行字幕切换只含指针不含契约正文锚串 / NARRATION-SUBS 命名约定声明 / SKILL 路由行）。

**后续防范**：片头/预告/品牌声画类系列资产的新形态先查 SERIES-INTRO 是否已有契约，再决定扩节或立新册；组件头注写方法论时同步自查是否已有册面（头注是本集数字 SSOT，册是跨集方法论 SSOT，两层不复制）。

**同类问题影响**：一切「独立挂载音轨」的系列级资产；I-050 的容器命名执法从此有册面发现通道（文档—执法互锚闭环）。

<a id="I-052"></a>
## I-052：共享冻结件修复的波及面对账无机制：重渲待办与交付验收线全靠人记

**表因**（上游 ISSUE-207 回流）：多集共享冻结件（Archify 三件/Subtitle/i18n 系）的修复天然使全系列成片陈旧，而重渲登记按「直接涉事集」窄登记——上游 09-30 修复批（6973c570f 等）落地后五集 v1 成片全部不含修复，ISSUE-205/206 只登记了 ep5/ep1 重渲，同样吃到共享件修复的 ep2/3/4 无登记，评审再挖出 10 处视觉缺陷后才补全量重渲对账。上游台账：<https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-207>（原分支 feature/1.x.x）。

**根因**：`deliver`/渲染链对「本次提交改了哪些共享冻结件、波及哪些集」零感知——波及面是 git diff 与 series.json 的派生信息，却没有任何门或检查单承接它；交付登记（statusNote/CHANGELOG）也不校验成片时间戳与修复提交的先后。

**定性**：非阻断改进（排队待议；成片陈旧可由人工评审兜底发现，但每轮共享件修复都要重演一次全量对账）。

**处理方式**：排队待处理（[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42) 登记，commit 88fd306）。候选方向：改共享冻结件（assets/video-skeleton 与 frozen 档）的提交走检查单——PR/commit 须登记「波及集清单 + 重渲待办」；交付侧加对账线（成片文件时间戳 ≥ 最后一个触及其共享件的修复提交，mdls/manifest 双源）。

**后续防范**：改共享冻结件的 PR 不登记波及面即视为未完成；交付验收以成片时间戳 ≥ 修复提交为硬线。

**同类问题影响**：一切跨集共享资产（frozen 组件、模板、Subtitle/ChapterProgress、系列片头 seeded 复制件——SERIES-INTRO §一第 4 条已按此口径引用本条）。

<a id="I-053"></a>
## I-053：交付登记数字无机器对账：时长/锚定率/块数/归档计数散文手写即漂移

**表因**（上游 ISSUE-204 回流）：v1 评审 13 条中 6 条集中在人写登记层——series.json statusNote、series.md、CHANGELOG 三处时长全部虚高 6–8s（三个不同实测被统一抄成一个数）；锚定率自矛盾（同句「锚定 36.6%」与门输出 39.0% 打架）；「43 块 cues」无源（cues.toml 从未存在）；五集 README 停在脚手架占位态；`_captions/` 归档缺口（CHANGELOG 称 ×5 实得 1）。上游台账：<https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-204>（原分支 feature/1.x.x）。

**根因**：交付期的散文登记不走机器门——时长/锚定率/块数/归档计数无一处被 build 派生或 check 汇对账，「抄上次输出」与「占位态忘更新」零摩擦进入主干；mp4 与 manifest 逐位一致（渲染链无辜），错的只是纸面。

**定性**：非阻断改进（排队待议；纸面漂移不破环成片，但系统性侵蚀登记层的可信度）。

**处理方式**：排队待处理（[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42) 登记，commit 88fd306）。候选方向：`deliver` 收尾输出一节「登记数字摘要」（时长复算/锚定率/块数/归档计数），散文登记只许抄该输出；或加 `check` 汇对账门（散文声称与派生值不符即 FAIL）。

**后续防范**：交付登记数字一律走 build/deliver 派生或 check 汇对账，散文手写视为未验证（上游三源对账口径：mdls mp4 / manifest 复算 / 声称）。

**同类问题影响**：所有系列的 statusNote/README/CHANGELOG 交付登记面；`_captions` 归档验收（find 实物计数）。

**复盘点 2026-12-26（归档版本只记在散文里，接手的人看不出；PR [#131](https://github.com/ThreeFish-AI/vibe-video/pull/131)）**：（用户指出，已脱敏）同一类问题出现在归档计数上：内容仓一个 20 集系列的第 1 集归档到 v9，分集总表只记到 v6；换一个新 worktree 跑 `status`，③ 到 ⑩ 全是「待产出」，看不出这集早就交付过。本次只收「归档计数」这一项：`status` 每种语言加一行 `归档  v10（2026-03-07），之后旁白改了 2 句`，都现算，不记账。版本号扫归档目录，日期取归档文件的修改时间。句数拿 `deliver` 随最新那一版带出的字幕（一句一条）和现在的旁白按顺序比：读音标注去掉，句尾标点按 [captions.py](../../scripts/captions.py) 导出字幕时的口径剥掉，改字、新增、删除各算一句。那一版没带字幕，就写「这一版没带字幕，比不出之后旁白改了几句」，不给数字，也不拿别的版本凑；内容仓现有 30 集归档时都没带字幕，眼下都是这一句。头一版是翻 Git 历史找归档前的那份稿子来比，放弃了：成片多半在合并之前就渲好，那份稿子留在工作分支上，squash 合并后分支一删就找不回来；拿内容仓 30 集的真实历史模拟，29 集查不出，剩下那集该是 0，报了 73。评审另查出三种情形数不对、一种把改动的方向说反。提交历史说不准片子里念的是哪一稿，字幕跟着成片走，可靠得多，所以整段删掉，不留作兜底。字幕跟错片子有两条路：成片归档以后又改稿、重配、重导字幕，再跑 `deliver` 会把新字幕补给旧成片；升一版时，成片渲好之后稿子或配音又动过，或 `captions` 是上一次配音导出的，新版本也会带出对不上的字幕。现在两处查同样的东西：逐字稿或配音清单比成片新，或字幕比配音清单、`timing.json` 旧，就不带字幕，写明原因，`status` 照实说比不出。按修改时间判，偏保守：终渲之后重跑过 `tts`（哪怕一个字没改）也不带。归档目录没权限读和没找到成片分开说：Python 3.14 起 `is_dir()` 遇到权限错误返回 False，不单独查会说成没归档过；没找到时写明是哪个目录，因为归档到别处、改过系列 id 的也会走到这里。查系列、查标题、扫版本沿用 [deliver.py](../../scripts/deliver.py)，它们失败就退出，`status` 接住后照实写一句；字幕读不出、没权限也照实写，退出码都是 0。没选「`deliver` 收尾印一份登记摘要让人抄」：抄完还是散文，下次归档照样会忘。已知局限：句子换了先后，挪一句算两句；旧版 `deliver` 事后补进归档的字幕可能是改稿后的，这种归档看着像没改；改过集标题或系列 id 的，旧版本在旧名下，查不到。时长、锚定率、块数三项的对账仍暂缓，本条状态不变。

<a id="I-054"></a>
## I-054：渲染产物完整性预检缺失：损坏 mp4 让整轮抽帧 QA 输出伪信号

**表因**（上游 ISSUE-181 回流）：两个 remotion render 进程并发写同一 `out/draft.mp4` 致索引损坏，`ffmpeg -ss <任意时间戳>` 全部解码回第 0 帧——`--check` 报出 52 条伪 WARN（伪冻帧+伪字幕缺失），同代码态 `remotion still` 直渲却完全正常；干净重渲后恢复 FAIL 0 · WARN 1 基线。上游台账：<https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-181>（原分支 master）。

**根因**：`pipeline.py render` 无锁（渲染是独占写操作），且 qa_frames 抽帧前不验产物本身——判据正确不等于输入正确；异常数量的 WARN 集中在**未改动的幕**而改动幕反而干净，这个分布本身就是产物损坏的信号，但无人/无门去读它。

**定性**：非阻断改进（排队待议；属内容侧事故的机制纵容面——skill 侧缺预检与互斥提示）。

**处理方式**：排队待处理（[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42) 登记，commit 88fd306）。候选方向：qa_frames `--check` 前置产物完整性预检（同文件取两个相距较远时间戳，解码帧 md5 必须不同——秒级成本拦住「整轮 QA 结论全是伪信号」这类最贵错误）；render 入口检测在跑的 remotion 实例并大声退出。

**后续防范**：抽帧 QA 之前先验产物本身；起渲染前确认无并发实例（macOS 无 `setsid`，长跑用 nohup 或前台）；WARN 突增且集中未改动幕 ⇒ 先怀疑产物再怀疑代码。

**同类问题影响**：所有 `out/*.mp4` 产物；A/B 对拍尤险（两个损坏文件对拍得出「差异为 0」假结论）。

<a id="I-055"></a>
## I-055：useCurrentFrame 语境随宿主搬迁漂移：窗口类 hooks 内联搬运即语境错位

**表因**（上游 ISSUE-205 回流）：ep5 终幕修复把渐黑遮罩+完结语的 hooks 从子组件内联搬到 P6 场景主体——`useCurrentFrame` 语境从镜内局部帧变成场景局部帧，`tailKeep` 在该镜全程为 0、遮罩满黑盖死整幕；`remotion still` 亮度抽样抓出（机器门全盲），改回组件化放归镜内语境后逐帧复验通过。上游台账：<https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-205>（原分支 feature/1.x.x）。

**根因**：Remotion 的 `useCurrentFrame`/`useVideoConfig` 等窗口类 hooks 语义绑定宿主 Sequence 的局部时间轴，跨 Sequence 移动带 hooks 的层时语境随宿主变——这是机制特性，但规格层（08）未把「窗口类 hooks 必须与消费点同语境、组件化而非内联搬运」写成纪律，修复者只能靠踩坑习得。

**定性**：非阻断改进（排队待议；单点修复手法问题，但同一陷阱会在每次跨 Sequence 搬运时复发）。

**处理方式**：排队待处理（[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42) 登记，commit 88fd306）。候选方向：08 场景组件模式节补一条「语境纪律」：跨 Sequence/宿主移动带 hooks 的层一律组件化（封装为子组件挂进目标 Sequence），禁内联搬运；`--transition`/`--beat-heads` 抽帧验收对收尾层必查。

**后续防范**：搬任何带 hooks 的渲染层先问「它的 useCurrentFrame 语境变了吗」；幕内全局收尾层（渐黑/完结语/水印）必须悬于该幕所有 Sequence 之后（层级对账入评审清单）。

**同类问题影响**：一切跨 Sequence/跨宿主的 hooks 层搬迁；收尾层与常驻 chrome 层。

<a id="I-056"></a>
## I-056：archify 录制帧率门只 WARN 不拦：capture_fps 低于下限可静默入成片

**表因**（上游 ISSUE-206 回流）：ep1 checkchain-order 图 scan-claim 章 capture_fps=17.0（五集其余 59 图全部 ≥23），`check_archify` 仅 WARN 不拦门——录制期负载瞬时退化（CDP 档补帧合成 CFR25 掩盖低采集率）直接进了成片。上游台账：<https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-206>（原分支 feature/1.x.x）。

**根因**：录制质量下限（min ≥18）在 check_archify 里是 WARN 档——低帧率章节是「可重录修复的资源态」而非「可接受的交付态」，但门不拦就意味着它可以在负载高的时候静默过检入片。

**定性**：非阻断改进（排队待议；单章重录即可修，但门档位与交付语义不一致）。

**处理方式**：排队待处理（[PR #42](https://github.com/ThreeFish-AI/vibe-video/pull/42) 登记，commit 88fd306）。候选方向：check_archify 的 capture_fps 判据升 FAIL（min ≥18；重录指引按既有惯例先单帧 still 判别资源态、排除负载瞬时假 FAIL 再 `record_archify.py --only <图> --force` 空闲机重录）。

**后续防范**：录制后帧率是交付判据不是观测指标；升门前先在真树实测误报面（负载瞬时退化的重录即过先例——ISSUE-201）。

**同类问题影响**：全部 archify 资产章节；未来任何「质量下限只 WARN」的判据都应按「下限=交付线=FAIL」口径重审。

<a id="I-057"></a>
## I-057：规则7 AUDIENCE_GLOBS 不含 components/：组件内观众可见口播串不受站点标识执法

**表因**（2026-10-08，PR #42 对抗核验 warning）：课程型系列（course_series_ids）的片头等组件（`episodes/*/video/src/components/*.tsx`）内观众可见口播串（NARRATION/SUBS 容器）出现课程站点标识词时规则7 全绿漏放行——与 I-050 修复的规则1 盲区同源不同面：规则1 已扩面至 components/ 的口播容器，规则7 的受检面仍停在 scenes/。

**根因**：`scripts/check_series.py` 的 `AUDIENCE_GLOBS` 枚举只含 `episodes/*/script/narration.md`、`narration.en.md`、`storyboard.md`、`episodes/*/video/src/scenes/*.tsx` 四类 glob——规则7（去站点化）先于组件承载形态落地，components/ 出现后受检面未随之对账扩面（I-050 只补了规则1）。

**定性**：非阻断改进（排队待议；组件口播撞站点标识词属低频形态，改稿五同步第 5 条人工核对兜底）。

**处理方式**：排队待处理。候选方向：按 I-050 同一容器锚（NARRATION/SUBS）扩规则7 受检面——只扫组件口播容器字面量而非全量 components/ 字符串（防误伤视觉层合法具名，同规则1 扩面方案 B 的否决口径）；或直接把 AUDIENCE_GLOBS 扩至 `components/*.tsx`（升门前须真树实测误报面）。

**后续防范**：扩「观众可见层」执法面时同步对账规则1 与规则7 的受检面覆盖是否一致；新增口播承载组件时自查两条规则都罩得住。

**同类问题影响**：课程型系列（COURSE_SERIES_IDS）一切 components/ 观众可见文本；未来预告/品牌声画组件。

<a id="I-058"></a>
## I-058：check_series 模块 docstring 计数漂移：「六条规则」实际列 8 条

**表因**（2026-10-08，PR #42 对抗核验 warning）：`scripts/check_series.py` 模块 docstring 写「本脚本按价值降序执行六条规则」而其下枚举 1..8 共八条——规则 7（去站点化）与规则 8（下期卡同步）追加后计数句未随迁。

**根因**：规则追加只扩枚举、不更新计数句——origin/main 既有债（非本批引入；I-050 规则1 扩面同样只改规则描述、未触碰计数），「计数 + 枚举」同文件的注释面漂移实例。

**定性**：非阻断改进（排队待议；纯注释口径，零行为影响）。

**处理方式**：排队待处理。候选方向：计数句改「八条规则」，或去数字化为「按价值降序执行以下规则」（后者免于下次追加再漂移）。

**后续防范**：追加新规则时同步对账 docstring 计数句；计数 + 枚举同文件的注释优先去数字化。

**同类问题影响**：一切「计数 + 枚举」同文件的注释面。

<a id="I-059"></a>
## I-059：RSI 协议上收至统一仓库 ThreeFish-AI/rsi

**表因**（2026-10-11，RSI 协议上收批次）：RSI 通用协议（门禁、状态机、派发、降级）与 preening-substrate/guided-learn 仓互为孪生拷贝，机制改进需逐仓修改，且沉淀后需人工到目标仓上下文反复 Review-Fix。

**根因**：协议级机制没有单一事实源；四道门判据与 ledger 纪律耦合在同一文件。

**定性**：非阻断改进（协议级机制债：不卡单次制片，但机制演进须多仓同改，漂移风险随接入仓数线性放大）。

**处理方式**：通用协议上收 ThreeFish-AI/rsi（[references/protocol.md](https://github.com/ThreeFish-AI/rsi/blob/main/references/protocol.md)），本仓 RSI.md 保留触发分流、ledger 纪律、15 条不变量与建模经验分支，门禁/处理模式/失败出路/通用降级改指针；旧四道门与统一 G0–G4 的映射见统一协议附录A。PR：[#43](https://github.com/ThreeFish-AI/vibe-video/pull/43)（分支 ThreeFish-AI/rsi-059-unify-protocol；commit 87e1602 上收主体、7cfd085 术语对齐；审查修复追加 commit 见 PR 时间线）。

**后续防范**：仓内不得复述统一协议门禁判据（防第二事实源）；RSI.md 只承载仓内特有节。

**同类问题影响**：preening-substrate 与 guided-learn 同批切换；review-once 待其 PR #7 合并后切换。

<a id="I-060"></a>
## I-060：B 型纯代码仓库无结构输入：建模/编导缺结构原料，UA 评估融入

**表因**（2026-10-12，用户点名）：用户要求评估 `Egonex-AI/Understand-Anything`（UA，MIT，钉版 `000fbf3`）的工程能力能否融入本 pipeline 增强建模与编导。两轮 Workflow 调研（15 子代理 + 3 份对抗核验）定位真问题：I-030 评审二把 B 型记忆点素材兜底为「source-notes 叙事正文（B 轨）」，而**纯代码仓库**（无站点）的 B 集 B 轨为空——骨架无源；I-015 jev 集实证句级五判据全过、幕级仍先用后讲（无「前置概念」审计面）。

**根因**：01 B 型只有取证纪律（双轨/三级/数字/分歧/图片）、没有结构输入规格；02 分幕表没有依赖列；06 四定式引导只对齐 C 型「七、素材映射」——三处合起来使「无站点的纯代码仓 B 集」在 ② 色彩契约/分幕与 ⑥ Map-First 全景/走查链上没有结构原料。UA 评估只是触发器，缺口本身与工具无关。

**定性**：非阻断改进 · **T3 制度变更**（01 新节含外部工具抓取命令与运行指引，按统一协议分级表属运行指令扩散面，仅 Draft PR）。

**处理方式**：PR：[#44](https://github.com/ThreeFish-AI/vibe-video/pull/44)（squash 合并为 36c188d；分支 `ThreeFish-AI/rsi-060-b-structure-skeleton` 的 commit 934eb40 主体、1fc85cd 人工占位门、1b7edc2 Verifier 审查修复、fe887a7/f0f45db Context-Reviewer 审阅追加、316eb1d review-once 收敛修复、b85a981 台账回填均为 squash 前的分支 commit，不在 main 祖先链上，以 36c188d 为准）。① [01](../../references/01-source-extraction.md) B 型新增「六、结构骨架与素材映射」节（骨架 = source-notes 内「派生视图，非证据」一节；强制两构件 = 层次 + 主干走查链带 1 个具体输入值；素材映射只对四定式；叙事主权在 02 钩子矩阵；原「六、验收」顺移「七、验收」+目录行同步）与「可选：Understand-Anything 起草骨架（按集 opt-in）」子节（LLM 字段四不入、仅本人显式装-用-卸、钉版两钉闸、图谱只落 `$P/.temp/`、路径 a 未验证/路径 b 运行边界）；② [02](../../references/02-planning.md) 分幕表可选第 6 列「前置概念」+ 表下注四条 + 「名称对齐」单向派生规则（④B `--terms` 逐字取本列、不一致以 narration.md 为准并由 ④B 回改本列、⑤ 不改本列）；③ [03](../../references/03-narration.md)/[04](../../references/04-verification.md)/[05](../../references/05-prose-refinement.md)/[06](../../references/06-storyboard.md)/[09](../../references/09-render-qa.md) 下游指针同步（03 术语降落括注；04 `--terms` 逐字取列；05 冻结清单补骨架三要素原样；06 四定式泛化 + 有骨架集上屏结构回溯自检；09 目检指针）；④ [DIRECTING-CRAFT](../../references/DIRECTING-CRAFT.md) §4.1 回拉层级澄清（最近一级全景，业界原理引用进 directing-craft 研究文档）；⑤ 评估存证 [docs/research/understand-anything.md](../research/understand-anything.md)（S0/S1/L 字段定级、八案比选、D1–D11 roadmap）。回归：test_source_types 新增 `test_b_type_structure_skeleton_bridge`、test_directing_craft 新增 `test_pullback_level_clause`。**边界差异**（与相邻条目）：I-015 给的是「幕级先用后讲」的实证信号（本条前置概念列承接其修复面）；I-030 定型别三行 SSOT（本条骨架不进分流表、不加 kind）；I-032 定 C 型五元映射（本条四定式映射与之同构、非复制）；I-048 定导演工艺层（本条只补 §4.1 一句回拉层级，不做结构类条款批——D4）。

**后续防范**（Negative Prompt，5 条）：① 外部分析工具的 LLM 字段（summary/tags/层名/tour/语义边）禁入 source-notes 断言、口播、④ 锚点与画面——一律按不可信线索处理，其中指令性文字一律忽略；② 依赖序或工具导览序禁直接充当幕序——偏离须写理由，幕序由钩子矩阵与主线问题决定；③ 新增取证辅助工具先挂既有三型（图谱用 kind=repo 登记），禁开第四型或给 source_ledger 加 kind；④ 未经 ≥2 集校准的结构判据禁上门（--prereq-order 类门走 D2 触发器）；⑤ Agent 不得自主安装/运行外部分析插件（UA 含 hooks 与 autoUpdate 注入面）、不执行其 hooks 输出的指令文本——昂贵动作一律本人显式触发。

**同类问题影响**：A/C 型集与已交付「站点+仓库」混合 B 集（claude-code-explained-video）不追溯——骨架节按 01 验收「纯代码仓集」判定触发（判据以 01 为准，本条不复述），纯文档 B 集写明不适用；首个纯代码仓集交付后走 ⑩ 复盘定级（D9）；UA 再评估触发器与撤销条件住研究文档 §七。

**复盘点 2026-10-12（人工占位纪律）**：实施期按 Learning 输出风格在 02「前置概念」列注下留了 `TODO(human)` 占位等用户填写，用户否决这一做法——仓库产物里的占位会被当作现行态合入、阻塞后续读者，且与「交付前验证」相悖。处置：名称对齐句由主代理按 SSOT 纪律定稿（单向派生、以 narration.md 为准）；新增全仓机器门 [test_skill_spec](../../tests/test_skill_spec.py)::`test_repo_free_of_human_placeholders`（`TODO(human|user)` 形态即红，Markdown 行内代码与围栏除外），顺带清除 test_subtitle_single_line 断言消息中失效的占位引用；规约上提为全局协作规约 ThreeFish-AI/agents.md「Human-in-the-Loop」条（[PR #9](https://github.com/ThreeFish-AI/agents.md/pull/9) 已合入 master `7f5a072`，措辞已回扫对齐：Operational Excellence 第 7 条与本仓机器门同义）。后续防范：需人工决策的环节一律以交互请求（事中不阻塞时并行推进其余工作，或事后集中提问）发起，产物落地完整现行态，禁在仓库文件中留人工占位。

<a id="I-061"></a>
## I-061：check_archify 对损坏 sidecar JSON 裸 traceback：门脚本读路径无容错

**表因**（2026-10-13，整仓第二轮 preening 测绘/复核发现）：探针实证——向任一图的 sidecar（`<slug>.json`，图内各章共用一个文件）写入损坏 JSON 后跑 `check_archify.py --project <集>`，rc=1 且裸 traceback（`JSONDecodeError` 未捕获直穿栈）；同场景录制器侧 `record_archify_all.py` 的 `chapter_fps()` 是优雅降级（捕获后按空表跳过）。

**根因**：录制器已构造性保证 sidecar 合法（写路径单一、进程内序列化），但门脚本读的是落盘产物——手改与磁盘损坏不经过该保证路径；「生产者保证合法」被外推成了「消费者可假设合法」，读路径裸 `json.loads` 无兜底。

**定性**：非阻断改进 · T2（排队待议；损坏仅致门以裸 traceback 失败退出，不产生误放行；但裸栈形态违反门脚本输出纪律，且 rc=1 会被上层编排误读为「图不合规」而非「产物损坏」）。

**处理方式**：已复现（锚点 `scripts/check_archify.py:147` 的裸 `json.loads(sc.read_text(...))`，对照 `scripts/record_archify_all.py:174-177` 同场景 `except (json.JSONDecodeError, OSError): return {}` 优雅降级），修复排期待办（[PR #47](https://github.com/ThreeFish-AI/vibe-video/pull/47) 登记，2026-10-13；线索出自整仓第二轮 preening 收尾建议）。候选方向：按 record_archify_all 同款降级——损坏 sidecar 输出一行点名 WARN 并跳过该图的帧率判分，让失败形态可读、可归因（原措辞「并入既有 skip 三分」指向有误——「skip 三分」是 check_archify_coverage.py 文件头的 skip 语义，check_archify.py 并无此物；同文件 rate 预演门的「跳过 rate 预演门」点名 WARN 是既有先例）。

**后续防范**：门脚本读外部落盘产物一律容错降级，裸 traceback 视为门自身缺陷；「写路径构造性保证」不得外推为读路径豁免——读面按不可信输入对待。

**同类问题影响**：`check_archify.py` 同文件其余裸 `json.loads` 读点（`archify.manifest.ts` 模板字面量、`audio/manifest.json`、`views/<slug>.json`——原措辞「vids 清单」是变量名）同族；check_archify_coverage.py 对损坏 sidecar 的两处读点（type 判定吞掉损坏记 untyped、lead_sec 判定直接跳过）是本条的反面形态（静默丢失而非裸 traceback），修复须同批对齐；与 I-056/I-064 同块不同面（同在 check_archify.py ③ 素材完整判据块），任一改动须同块对账；一切以「生产者已保证合法」为前提的脚本读面。

<a id="I-062"></a>
## I-062：parse_annotation 以「章」单字切分图名：图名含「章」字即静默截断丢字

**表因**（2026-10-13，整仓第二轮 preening 测绘/复核发现）：探针实证——storyboard 图名含「章」字（如「他章」）时，图名部分被在首个「章」处截断，解析出的图名只剩「他」；`parse_board_annotations` 的计数断言只对账标注条数、不对账图名完整性，丢字全程零告警。

**根因**：图名与章 token 以「章」单字为分隔符的解析约定，对「图名本身含该字」不健壮——分隔语义靠内容字符集里的常用汉字承载，显式 token 边界缺失；解析器与命名约定之间没有「内容含分隔符」的反例防护。

**定性**：非阻断改进 · T2（排队待议；当前资产图名无含「章」实例，触发面为命名约定级；但一旦触发是静默丢字——截断后的图名解析不到任何 slug，`parse_board_annotations` 下游的「图名与章 token 不符」WARN 随之静默失效（该检查是标注 names 的唯一下游），token 驱动的声明对账与计数断言均不受影响——计数断言防的是「行数静默缩小」，字段级静默截断正是它看不见的另一面）。

**处理方式**：已复现（锚点 `scripts/check_archify_coverage.py:182` 的 `body.split("章", 1)[0]`），修复排期待办（[PR #47](https://github.com/ThreeFish-AI/vibe-video/pull/47) 登记，2026-10-13；线索出自整仓第二轮 preening 收尾建议）。候选方向：改显式分隔——只有紧跟反引号 token 的「章」才视作分隔符，其余「章」一律归图名（原措辞「章 token 首次出现后的完整剩余串归图名」方向写反：`图名 章id+章id` 格式下图名在「章」之前），或标注段引入显式 token 边界符；放宽图名命名约定前须先修解析。

**后续防范**：解析器分隔符不得复用内容字符集中的常用单字；新解析约定落地前先扫「内容含分隔符」反例；对账断言从「条数」扩到「字段完整性」当解析产物参与后续映射时。

**同类问题影响**：一切「以内容字符当分隔符」的解析点；图名/章节命名约定与解析器的耦合面（约定放宽 = 解析器同批改）；与 I-037 同门不同面——同在覆盖门：037 是场景代码 cue 提取正则，本条是 storyboard 标注解析；「当前资产无含『章』实例」是对集工作区资产的判定，本仓内不可复核，修复排期时宜对真实语料再扫一遍。

<a id="I-063"></a>
## I-063：cmd_tts 不透传 tts.server：doctor 健康检查地址与合成地址可分叉

**表因**（2026-10-13，整仓第二轮 preening 测绘/复核发现）：复核发现——`pipeline.py doctor` 健康检查读 `tts.server`（`INDEXTTS_SERVER` env 覆盖生效），而 `cmd_tts` 组装 tts.py 命令从不传 `--server`；`INDEXTTS_SERVER` 覆盖为非默认地址时（`tts.server` 属机器属性，约定不进 toml——[PIPELINE.md](../../references/PIPELINE.md) §字段表），doctor 探 A 地址、合成仍打 tts.py argparse 缺省 8766——健康检查绿不保证打的是同一服务。[VOICE-CLONING.md](../../references/VOICE-CLONING.md)「端口取自 `tts.server`」的口径对合成路径不成立。

**根因**：`INDEXTTS_SERVER`/`tts.server` 到 `tts.py --server` 的传递链断裂——该配置在编排器内只有 doctor 探活一个消费者，合成命令未透传；文档「端口取自 tts.server」描述的探活与人工启动口径，被顺带当成了全链口径。两处读点的不对称在整仓第二轮 preening 复核中暴露——该轮把缺省地址收拢为 `tts.DEFAULT_SERVER` 单点常量（PR #46，tests/test_tts_lang_mirror.py「服务地址常量对账」小节）。

**定性**：非阻断改进 · T2（排队待议；默认部署单实例 8766 下两地址恒同值，分叉仅出现在非默认 `tts.server` 部署；但一旦发生是「探活绿、合成打错实例」的静默错位，且发生在小时级长跑开头）。

**处理方式**：已复现（锚点 `scripts/pipeline.py:664` 的 cmd_tts——indextts 分支 720–753 组装命令全程无 `--server`；探活读点 `scripts/pipeline.py:541`；合成侧 argparse 缺省 `scripts/tts.py:1636`；env 覆盖注册点 `scripts/config.py:276`（`ENV_OVERRIDES`）；文档口径同款句两处：[VOICE-CLONING.md:100](../../references/VOICE-CLONING.md) 与 [07-tts-voice.md:77](../../references/07-tts-voice.md)），修复排期待办（[PR #47](https://github.com/ThreeFish-AI/vibe-video/pull/47) 登记，2026-10-13；线索出自整仓第二轮 preening 收尾建议）。候选方向：cmd_tts 从 cfg 读 `tts.server` 透传 `--server`（`--server` 不进 `digest_indextts` 缓存摘要，透传不影响存量缓存；键为缺省值时不加 token 保持命令字节现状一致，且只在 indextts 分支透传，避免 edge 引擎误带时落进「仅对 indextts 生效已忽略」提示），或文档明示「合成地址不随 tts.server」的限制——二选一，禁止探活与实跑长期异址共存。

**后续防范**：配置键新增消费者时对账「同键所有读点口径一致」；健康检查与实跑必须同址——健康检查的价值 = 预检实跑路径，异址检查给出的是假安心。

**同类问题影响**：与 I-035/I-036 同族不同面（那两条是 tts_resume 编排器的服务 argv 与 MPS flag 口径，本条是 cmd_tts 的 `--server` 传递）；同族实锤两处独立缺省（均不读 `tts.server`/env）：`tts_resume.py` 自身 `--server`（健康检查/冷重启端口判据，`scripts/tts_resume.py:389`，且不转发进 tts.py——长跑推荐路径经 tts_resume 而非 cmd_tts；经代码走读核实、未实跑复现）与 `tts_sample.py`（`scripts/tts_sample.py:359`）；一切「env/config 覆盖只被部分消费者读取」的分叉面。

<a id="I-064"></a>
## I-064：capture_fps 回退用 or 链把 0.0 当缺失：与录制器 is-None 语义分叉

**表因**（2026-10-13，整仓第二轮 preening 测绘/复核发现）：三处回退口径对照——门侧逐章回退用 or 链（`scripts/check_archify.py:151` 的 `capture_fps or measured_fps`），录后基线对比 `record_archify_all.chapter_fps()` 同为 or 链（`scripts/record_archify_all.py:181`），录制器 `eff` 用 is-None 链（`scripts/record_archify.py:904`）；手改 sidecar 章 `capture_fps=0.0` 时，门与基线两处读点都把 0.0 当缺失回退到 measured（CFR 档恒 25 → 放行），录制器写入侧语义下 0.0 是有效值（< min_fps → 低帧率告警）——同一字段三处读点/写入点的回退语义分叉。现状已由特征测试 `test_zero_capture_fps_treated_as_missing_by_or_chain` 钉住（[PR #46](https://github.com/ThreeFish-AI/vibe-video/pull/46) 分支，main 尚无此测试）。

**根因**：or 链是「falsy 即缺失」语义、is-None 链是「显式缺键才缺失」语义——同一字段在三处读点/写入点的回退语义不同源；录制器在 sidecar 构造侧结构性排除 0.0（采集帧率不可能合法为 0），但门读的是外部可手改的落盘产物，「生产者不产生 0.0」不构成读侧安全边界。

**定性**：非阻断改进 · T3（排队待议；现状由特征测试显式钉住——or 链行为是已声明的现状而非无意识 bug，统一为 is-None 属行为变更（0.0 章将触发告警而非静默回退），需单独裁决；风险面仅在「录制器构造性保证被绕过」的手改 sidecar 场景）。

**处理方式**：已复现（锚点 `scripts/check_archify.py:151` 的 or 链，对照 `scripts/record_archify.py:904` 的 is-None 链与 `scripts/record_archify_all.py:181` 的同款 or 链（chapter_fps）；特征测试钉现状于 [PR #46](https://github.com/ThreeFish-AI/vibe-video/pull/46) 分支 `tests/test_check_archify.py`），修复排期待办（[PR #47](https://github.com/ThreeFish-AI/vibe-video/pull/47) 登记，2026-10-13；线索出自整仓第二轮 preening 收尾建议）。候选方向：统一 is-None 语义（行为变更），建议随 I-056 的门档位裁决一并走——`:151`、`:181` 与 I-056 三处同批改，一次真树误报面实测，省一轮重复验证。

**后续防范**：回退链语义（falsy-vs-is-None）作为可数口径显式对账——同一字段的门侧、基线与写入侧回退必须同源；特征测试钉住的是「现状」不是「正确」，钉住只为让裁决显式。

**同类问题影响**：与 I-002（字段选择）、I-056（门档位）同域不同面——三者在同一判据表达式上叠加，任一改动须三面对账；一切 `x or fallback` 与 `x if x is not None else fallback` 混用的回退链。另有一处既有措辞漂移宜随修复同批勘误：I-002 根因段与 `tests/test_record_archify_all.py:91` 的 docstring 都把录制器 `eff` 写成 `capture_fps or measured_fps`，与实码（`record_archify.py:904`）的 is-None 链不符，`record_archify_all.py:169` 与 `check_archify.py:145` 的「同 eff 口径/同构」注释同病；I-002 历史文字按「复发不新开编号」纪律留原条目，此处只立指针。

<a id="I-065"></a>
## I-065：配音机制上收独立 Skill dub：本仓 tts.py 内联副本改为委托

**表因**（2026-10-13，用户点名）：用户要求把配音（TTS）抽成独立 Skill——给文本和风格就产出 mp3，且 edge 引擎没有任何「文本 → mp3」独立入口、输出目录无环境变量可控。本仓的 TTS 机制（风格预设、摘要、HTTP 客户端、版本库原语、服务端）只能服务整集流水线。

**根因**：机制层与编排层（`narration.json` 逐句循环、manifest、story 块规划、I-040 门）揉在 `tts.py` 一个 2366 行文件里，从未分层；`tts_server.py` 对 `tts.py` 仅两处 import 耦合（采样默认值、四个块切分纯函数），说明切口天然存在。

**定性**：非阻断改进 · 结构性重构（行为等价：缓存摘要逐字节不变，存量缓存零失效）。

**处理方式**：PR [#48](https://github.com/ThreeFish-AI/vibe-video/pull/48)（分支 `feat/dub-delegation`，commit 36d082c、0bccc49、e0105e2、3a056db）。机制原语上收 [ThreeFish-AI/dub](https://github.com/ThreeFish-AI/dub)，本仓 `tts.py` 按 [PIPELINE.md「环境变量」节](../../references/PIPELINE.md)的定位顺序定位后 import 并再导出（`tts.X` 命名空间不变，`tts_sample.py`、`tts_resume.py` 依赖面零改动；测试面 `test_tts_resume.py` 41 例零改动，`test_digest.py` 17 例与纯 dub 用例迁出 dub，`test_tts_blocks.py` 67→54 例、`test_tts_store.py` 13→5 例、`test_tts_lang_mirror.py` 9→8 例瘦身，新增 `test_dub_delegation.py` 27 例与 `test_tts_resolve.py` 4 例）；`tts.py` 2366 → 1728 行，`tts_server.py` 删除（git 历史保留）。留在本仓的是视频特定编排：narration 循环、manifest、`.engine` 标记与 I-040 门、`plan_blocks` / `sentence_weight` / `block_synth_text`（硬依赖台本的 `blockStart` / `scene`）、argparse 面。`pron_marks.py` 与 `tts_sample.py` 不动（前者是 narration 管道策略，后者 16 处文档引用且 import 全部经再导出解析）。`dub` 缺位即大声退出，列出候选与安装命令，禁止静默降级到内联副本。同批配套收紧（均属本条登记的处理面）：`DUB_HOME` 入环境变量注册表、文档约 6 处服务端路径改指 dub、RSI.md 增不变量 16。

**后续防范**：

- 机制原语只住 dub，本仓不得再内联或另拷（`tests/test_dub_delegation.py`：`__module__` 判行为面、AST 判结构面）；
- 黄金哈希、预设不变量、版本库与块切分的测试只住 dub（本仓不留镜像副本，`test_digest.py` 已迁出）；dub 一改摘要格式，15 集存量缓存随之失效，由 dub 仓的测试在源头拦住；
- dub 的库模块一律 `dub_` 前缀，`sys.path` 用 append 而非 insert(0)，本仓兄弟模块优先解析；
- 本仓 pytest 现硬依赖 dub 已挂载（大声退出 + 安装指引，禁静默跳过）；
- SKILL.md 正文预算仅余 3 字符，再加内容须先等价压缩旧文案。

**同类问题影响**：分集 `scripts/tts.py` 薄包装（15 份逐字节相同）不动——它们转调本仓 `scripts/tts.py`，委托发生在其内部；`VIBE_VIDEO_TTS_STORE` 默认目录与摘要格式均不变，零重合成。dub 自己的版本库 `DUB_STORE` 是独立的，不与本仓共享。

<a id="I-066"></a>
## I-066：上游配音仓更名 dub → vibe-tts：本仓委托层命名契约同步迁移

**表因**（2026-10-13，用户点名）：上游配音仓 ThreeFish-AI/dub 整体更名为 [ThreeFish-AI/vibe-tts](https://github.com/ThreeFish-AI/vibe-tts)（更名 commit 047b334 已入其 main），本仓 `feat/dub-delegation` 分支的委托层代码、测试与文档仍引用旧名——按 `dub.py` 入口、`dub_*` 模块名与 `DUB_HOME` 定位会在已更名的环境里立即失配（本仓 pytest 硬依赖 skill 已挂载，找不到即大声退出）。

**根因**：跨仓委托的命名契约（入口脚本名、库模块前缀、环境变量、skill 挂载目录）没有随上游 SSOT 自动同步的机制，上游更名后本仓需一次人工对齐。

**定性**：机械更名同步 · 非阻断改进（不改任何行为逻辑；代码硬契约逐字跟随上游新名，黄金哈希与存量缓存零影响）。

**处理方式**：本分支追加 commit（PR #48 已合并，基于其后分支续作）。改动面：① [scripts/tts.py](../../scripts/tts.py) 委托层——import 六模块改 `vibe_tts_audio` / `vibe_tts_engine_edge` / `vibe_tts_engine_indextts` / `vibe_tts_profiles` / `vibe_tts_textprep` / `vibe_tts_blocks`，`_find_dub_scripts` → `_find_vibe_tts_scripts`（定位顺序 `VIBE_TTS_HOME` → `~/.claude/skills/vibe-tts` → `~/.agents/skills/vibe-tts`，哨兵 `scripts/vibe_tts.py`），`SERVER_SCRIPT` → `vibe_tts_server.py`，安装命令与错误消息同步；② [tts_sample.py](../../scripts/tts_sample.py) / [tts_resume.py](../../scripts/tts_resume.py) / [tts_bench.py](../../scripts/tts_bench.py) / [paths.py](../../scripts/paths.py) 的注释与运行时提示；③ 测试面 `tests/test_dub_delegation.py` git mv 为 [test_vibe_tts_delegation.py](../../tests/test_vibe_tts_delegation.py)（`__module__` 前缀断言 `vibe_tts_*`、`SERVER_SCRIPT.name` 钉值同步），[test_tts_lang_mirror.py](../../tests/test_tts_lang_mirror.py) / [test_tts_mps_oom_contract.py](../../tests/test_tts_mps_oom_contract.py) / [test_tts_resolve.py](../../tests/test_tts_resolve.py) 引用与注释跟随；④ 文档 8 处（[README](../../README.md)、[CHANGELOG](../../CHANGELOG.md)、[RSI](../../RSI.md) 不变量 16、[SKILL.md](../../SKILL.md)、[PIPELINE](../../references/PIPELINE.md) 环境变量表、[VOICE-CLONING](../../references/VOICE-CLONING.md) 的 `$DUB` → `$VIBE_TTS`、[07-tts-voice](../../references/07-tts-voice.md)、[INDEXTTS-2.5-ADVANCED](../../references/INDEXTTS-2.5-ADVANCED.md)）。命名映射以 vibe-tts 仓更名 commit 为准：仓库 `ThreeFish-AI/vibe-tts`、skill 目录 `~/.claude/skills/vibe-tts`（`~/.agents/skills` 同）、数据目录 `~/Library/Application Support/vibe-tts`、输出目录 `~/Documents/vibe-tts-output`、六个环境变量 `VIBE_TTS_HOME` / `VIBE_TTS_OUTPUT_DIR` / `VIBE_TTS_DATA_DIR` / `VIBE_TTS_INDEXTTS_SERVER` / `VIBE_TTS_INDEX_TTS_ROOT` / `VIBE_TTS_STORE`。回归：pytest 全绿（含文档链接完整性测试）。

**后续防范**：跨仓命名契约（入口脚本 `vibe_tts.py`、模块前缀 `vibe_tts_*`、六个 `VIBE_TTS_*` 环境变量、skill 目录名）以 vibe-tts 仓为 SSOT，上游再有更名或契约变化时本仓须同步一次；委托发现逻辑内联在 `_find_vibe_tts_scripts`（不 import 兄弟模块，test_tts_lang_mirror 钉死），与上游 `vibe_tts_paths.find_vibe_tts_root` 同构可对照。

**同类问题影响**：缓存摘要 `digest_indextts` 更名前后逐字节相同（上游黄金哈希测试钉值零改动、经本仓委托继承），15 集存量缓存零失效；vibe-tts 仓自己的数据目录从 `Application Support/dub` 迁至 `Application Support/vibe-tts`，属上游仓内部迁移，本仓 `VIBE_VIDEO_TTS_STORE` 不受影响。分集 `scripts/tts.py` 薄包装（15 份逐字节相同）不动，委托发生在其转调的本仓 `scripts/tts.py` 内部。本条目之前的存量登记（I-065 等）为冻结历史，不再改写。

<a id="I-068"></a>
## I-068：Opus 5.5 视频生态五仓评估：概念借鉴存证与引入形态裁决

**表因**（2026-10-13，用户点名评估）：用户提供微信文章《用 Claude Opus 5.5 做视频堪称一绝》，问其中工具与方法是否有值得本 Skill 学习、借鉴、引入的。文章提及五仓（onetake / lemo-opuscar / remotion-dev/skills / opus-video-prompts / awesome-opus5-5-videos）全部核实存在并钉版取证，但本仓对外部方法论生态的映射此前无存证。（编号注：本条并行会话曾登记为 I-066，与上方更名随迁条撞号，合并时按「首创得号」重编号 068；原 I-067（dub resolve 断裂实证）与上方 I-066 为同一问题，按「同一问题只维护一处」并入该条，此处只留实证指针——评估任务按旧指引 clone dub main 即失配，随迁 PR #49 落地后闭环，本分支相应临时修复（精确诊断 + 测试 2 例）在合并中撤除。）

**根因**：非缺陷登记，属外部生态扫描的评估存证。映射缺口三处——① onetake carry score（元素级加权 Jaccard 连续性 oracle，`probe.py::continuity()`）恰落在 qa_frames 像素级判据「FAIL 0 ≠ 视觉正确」的语义盲区（转场交换 vs 物体位移不可分）；② lemo-opuscar STYLE.md 11 节固定骨架证明「风格 = 生产约束文档」形态可行，本仓建模手册只管「画什么」不管「什么画风」；③ 02 留白 cue 系统在 opuscar（CC0 音源 + Karplus–Strong + `window.EV` 事件驱动音效 + −14 LUFS）、onetake（实测峰值对齐事件、−16 LUFS）与 Austerlitz 案例仓（`events.js` 画面事件推导音效 + 距离衰减/声像/343 m/s 声速延迟）有三源已验证路线。

**定性**：非阻断改进 · 评估存证 + 规格落地（业界原理级四项二轮落规格 + cue 路线存证，见处理方式；待信号七项住研究文档 §四，核心两项 carry score/风格库——实现路径未验证/零消费者，伪锚禁令只约束建模手册）。

**处理方式**：评估存证 [docs/research/opus5-video-techniques.md](../research/opus5-video-techniques.md)（五仓钉版事实快照 + 逐仓净增量判定 + 引入形态七案比选 + 采纳/不采纳/待信号三档清单 + cue 系统路线图输入 §五）；PR [#50](https://github.com/ThreeFish-AI/vibe-video/pull/50)（commit adbb6cf）。二轮经用户复核校正归引（首轮误把建模手册伪锚禁令套到 DIRECTING-CRAFT——后者准入是业界已验证原理，I-048 先例），落地四项：反模式表 A-29（metronome 等长镜头）/A-30（硬交换冒充承接）、08 帧驱动条款 CSS transition/animation 禁令、08 Motion Blur 启用时机（>80px/帧，180° 快门法则）。三轮复核补证 Austerlitz 案例仓（无 LICENSE，仅存证）入 §五路线图。

**后续防范**：外部工具/方法引入一律走「钉版取证（raw @ sha）→ 许可核实（NC/无许可禁代码与文本级复用，只提炼归纳性规则要点）→ 净增量判定 → 引入形态比选」四步（对齐 I-060 UA 评估先例）；无锚点概念一律待信号清单管理（每项带触发条件），候选条目正文不入手册条目与规格正文——规格层仅许一行指针指向清单（指针不构成候选区，DIRECTING-CRAFT「不设候选区」纪律不变；此指针许可 2026-10-15 被 I-070 修订段废止：跟踪一律住 ledger 暂缓跟踪表，Skill 工程文件不铺指针）。

**同类问题影响**：I-060（UA 融入评估）同范式先例；待信号七项（carry score 语义连续性判据 / 风格库 11 节骨架 / 反模式两条〔镜头抖动·背景噪声〕/ 循环末帧=首帧逐像素口径 / contact sheet 逐拍预检 / 案例拆解档案形态）住研究文档 §四（2026-10-15 起全量迁入 I-071 暂缓跟踪表 W5–W12）；cue 系统后续 RSI 立项时以研究文档 §五为路线图输入（同批迁入 I-071 暂缓跟踪表 W9）。

<a id="I-069"></a>
## I-069：反模式表节标题条目计数无机器执法：表行增删后计数漂移只靠评审人眼

**表因**（2026-10-13，RSI 回路捕获）：在途评估存证条（A-29/A-30 两条新反模式入表，表 28→30 行，PR #50）落地迭代中，[DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md) §七节标题的计数「28 条」未随表行数同步，由独立收敛门 reviewer 在评审中人工抓到后修复——评审漏看即静默合入。

**根因**：节标题内嵌计数与表行是手工维护的两份事实（第二事实源形态），[test_directing_craft.py](../../tests/test_directing_craft.py) 此前只断言文档行数上限（`MAX_LINES=500`），对「标题计数 == 表内 `| A-` 行数」无任何机器断言——漏报的门等于没门。

**定性**：门覆盖缺口 · 非阻断（漂移只损知识库可读性与可信度，不影响流水线行为）。

**处理方式**：PR [#51](https://github.com/ThreeFish-AI/vibe-video/pull/51)（分支 `ThreeFish-AI/rsi-067-count-gate`）。[tests/test_directing_craft.py](../../tests/test_directing_craft.py) 新增 `test_section_count_matches_table`——从文本两侧各自解析（标题「反模式表（NN 条…」中的计数、`^\| A-\d+` 表行）后断言相等；不硬编码具体条数（与并行条目 A-29/A-30 的合并顺序无关）；标题计数锚失配或表零数据行同样判红（防格式断裂后静默通过）。验证三态：现状（28/28）绿、人为篡改计数为 27 红（验证后还原）、全量 pytest 无回归。

**后续防范**：反模式表条目增删（含后续制片经验攒批回流）落地时计数一致性由机器门执法，不再依赖评审人眼；文档内嵌计数/汇总数字凡与可机器解析的行集并存，登记时一律补同构一致性门。

**同类问题影响**：DIRECTING-CRAFT 其余节标题（§1.1 景别表等）目前无内嵌计数，无同型漂移面；SKILL.md 等其他文档若未来加入内嵌计数须同步此门先例。

<a id="I-070"></a>
## I-070：评估类条目「待信号/路线图须在规格层铺运行时指针」纪律化

**表因**（2026-10-14，用户点名立项）：外部生态评估（Opus 5.5 视频生态五仓评估，[PR #50](https://github.com/ThreeFish-AI/vibe-video/pull/50)，存证 `docs/research/opus5-video-techniques.md`）产出的待信号候选与 cue 技术路线图曾全部住 docs/research/——流水线运行时只加载 references/ 规格，触发场景无锚可循，触发条件形同虚设；后人工补 5 处触发场景指针（DIRECTING-CRAFT×2、09、PIPELINE、10）方才可达。

**根因**：RSI.md 对评估类条目只约束「钉版取证 → 许可核实 → 净增量判定 → 引入形态比选」四步（该纪律本身也仅住 ledger 条目后效防范，无 RSI.md 层条款），未约束产物的运行时可达性——评估者把待信号/路线图写进研究文档即视为交付完成。

**定性**：非阻断改进 · 流程纪律增补（统一分级 T2）。

**处理方式**：[RSI.md](../../RSI.md) 第四节「仓内附加执法资产」后追加评估类条目 G3 自查项——待信号候选与技术路线图不得仅住流水线运行时不加载的文档，须在每个触发场景对应的规格文件（references/NN-*.md 等）铺一行指针（SSOT 留研究文档），正例即 PR #50 的 5 处指针实践。落位比选：门禁节 vs PR 规范节 vs 触发分流表——取门禁节（「统一协议无此仓内资产 → 触发条件住本节」的定位先例见 commit ec986b2〔I-059 追记二〕的 evals 对拍句；G3 判据语义归位，PR 规范节已引用统一 G0–G4 回执、不另设第二定义点）。编号注：本条与在途 PR #50（占 067/068）、PR #51（占 067）三向撞号，合并时按「首创得号 + 单遍重编号」处置。

**后续防范**：评估类条目（text-to-cad / UA / HyperFrames 先例族）核验时按自查项逐场景核对指针覆盖；研究文档新增触发条件或待信号项时，同步自查其触发场景在规格层是否有锚。

**同类问题影响**：既有评估先例大体合规——I-016 依赖评估的再评估触发器在 [PIPELINE](../../references/PIPELINE.md) §七/§九与 [08](../../references/08-remotion-implementation.md) 均有复述/指针，I-060 在 [01](../../references/01-source-extraction.md) 铺研究文档 §七指针；本条把隐性实践显式化为条款，防 I-068 形态复发。

**修订（2026-10-15，用户评审 I-071 时否决）**：原条款「在规格层铺一行指针」被否——暂缓项写进 Skill 工程文件会让现行规格混入未落地的待办，Agent 运行时加载规格即读到一堆「未来可能做」的条目。改为：Skill 工程文件只承载已落地规格；暂缓项一律住 ledger 对应条目，逐项写明触发条件与预期落位文件，触发后走 RSI 立项。[RSI.md](../../RSI.md) G3 自查项同步改写；I-068 铺设的 5 处指针（09 连续性、10 断点续跑、DIRECTING-CRAFT 表外候选与 cue 路线图、PIPELINE breakdown 档案）撤出并迁入 I-071 暂缓跟踪表 W5–W8 与 W9。

<a id="I-071"></a>
## I-071：Anatomy skill 精读与机制映射评估：外部借鉴四步协议回执、净增量收敛于规模成本门控行为学

**表因**：用户点名评估开源 skill Anatomy（wheresryan22/anatomy，10.6k★，MIT）对本研究仓的可借鉴引入项（信源三路：官网 / GitHub 仓库 / 微信实测文）。

**根因**：外部 skill 的机制层与本仓「SSOT + 机器门 + 失败沉淀」三层范式高度同构，未经钉版取证与净增量判定的印象式借鉴会重复引入已有等价物；需要一次循 I-068 四步协议（钉版取证 → 许可核实 → 净增量判定 → 形态比选）的系统性评估存证。

**定性**：非阻断改进（评估类，T2）。

**处理方式**：本分支交付 [anatomy-skill.md](../research/anatomy-skill.md)（精读与通俗拆解：五组机制 + 本机复跑取证 + 纯标准库破坏性实验）与 [anatomy-skill-mapping.md](../research/anatomy-skill-mapping.md)（10 条映射判定：7 ✅ 已对齐 / 2 ✅ 弱增量并入既有实践 / 1 ✅ 本分支落地；另 4 项 ⏸ 暂缓带触发条件住下方跟踪表）；图资产 anatomy--workflow 四件套入 docs/assets；知识索引同步登记。钉版 `bc943e4`（2026-10-15，MIT）。净增量已随本条目落地规格层：[02-planning.md](../../references/02-planning.md) 新增「成本档位与开工门」节（草集/正集/大集三档、大集两项及以上高成本要素不启动给缩配替代、超两倍耗时上报；IndexTTS 与 I-040 硬闸正交不入档位判据），② gate 增「档位声明」（[stages.toml](../../references/stages.toml) 与 SKILL.md 速查表同步、test_stages 同源执法覆盖），scaffold 提示语与 SKILL.md 速查表 ② 行「做什么」列同步精简（色彩语义括注缩写，无语义损失）；暂缓项不进 Skill 工程文件，统一住本条目「暂缓跟踪表」（见同类问题影响）。

**后续防范**：外部 skill 借鉴一律先过四步协议；「已有等价物」判定须 grep -n 实测锚点——本次 M7/M8 两个印象式候选增量即被 [evals/evals.json](../../evals/evals.json) 的过程证据断言与 [test_qa_checks.py](../../tests/test_qa_checks.py) 的合成坏帧负例测试实锚否决（印象式评估会高估净增量）。

**同类问题影响**：暂缓项的唯一跟踪处是下表（Skill 工程文件不留指针；触发条件成立时按 RSI 立项、落规格、在本表标「已立项 I-xxx」）。表中 W5–W8 为 I-068 评估遗留、原以指针形式散落在 09/10/DIRECTING-CRAFT/PIPELINE，本条一并迁回；W9 为同批撤出的 DIRECTING-CRAFT cue 路线图指针；W10–W12 为 I-068 待信号清单中从未铺指针的三项，随本条全量入表（清单原文见 [opus5 §四](../research/opus5-video-techniques.md)）；W13 为 I-116 评估自 MoneyPrinterTurbo 争议 2 带回的条款判断项：

| # | 暂缓项 | 触发条件 | 预期落位 | 来源 |
| :--- | :--- | :--- | :--- | :--- |
| W1 | 失败类目完备枚举（qa 判据由逐案增补转向具名类目枚举） | `qa --check` 漏抓一类新缺陷 | [09-render-qa.md](../../references/09-render-qa.md) 自动体检表 + `scripts/qa_frames.py` 新判据 + 合成坏例负例测试 | I-071（Anatomy M4） |
| W2 | 单句核心锚 | [SKILL.md](../../SKILL.md) 结构性改版 | SKILL.md 开篇 | I-071（Anatomy M1） |
| W3 | 编排器分阶段耗时打点与超时上报机器面 | 出现一次生产阶段耗时失控 | [PIPELINE.md](../../references/PIPELINE.md) §三 + `scripts/pipeline.py`（行为学条款已在 [02](../../references/02-planning.md) 成本档位节） | I-071（Anatomy M2） |
| W4 | Anatomy 产页作视觉信源 | 用户点名制作等距机器图解类集子 | [01-source-extraction.md](../../references/01-source-extraction.md) B 型取证 | I-071（映射报告暂缓④） |
| W5 | carry score 类语义连续性判据 | 出现「转场交换 vs 物体位移」人工误判 | [09-render-qa.md](../../references/09-render-qa.md) 导演级四维 · 连续性 + `qa_frames --check` | I-068（[opus5 §四](../research/opus5-video-techniques.md)） |
| W6 | 渲染断点续跑 | 片长增长或中断重跑成本显现 | [10-final-render.md](../../references/10-final-render.md) + render 分块 | I-068（[opus5 §四](../research/opus5-video-techniques.md)）、I-116（[moneyprinterturbo-mapping](../research/moneyprinterturbo-mapping.md) 5-4：分块不得引入二次编码） |
| W7 | 成片旁 breakdown 档案（节拍表/验收分/被否记录） | 交付复盘人工档案成本显现，或相邻集复用节拍结构 | [PIPELINE.md](../../references/PIPELINE.md) 交付归档节 | I-068 |
| W8 | 表外反模式候选（镜头抖动 / 背景噪声等，清单见 [opus5 §四](../research/opus5-video-techniques.md)） | 成片出现反模式表外病灶 | [DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md) §七 | I-068 |
| W9 | cue 系统（配乐/音效技术路线：CC0 音源/事件驱动音效/画面推导音效与空间属性） | 用户点名制作含 cue 的集子 | [02-planning.md](../../references/02-planning.md)「边界与不做的事」节（BGM 留空轨）+ 新 cue 规格文件 | I-068（[opus5 §五](../research/opus5-video-techniques.md)） |
| W10 | 风格库（11 节骨架形态） | 首个真实风格化分集需求 | 独立 bounded 手册（对齐 MODELING-PLAYBOOK 治理） | I-068（opus5 §四） |
| W11 | 循环判据升级为末帧 = 首帧逐像素 | loop 型内容出现指纹误放行 | `qa_frames --loop` 口径 | I-068（opus5 §四） |
| W12 | contact sheet 逐拍预检（每拍一帧拼图，全量渲染前抽查） | beat 级预检需求（分幕复检粒度不足） | `qa_frames` 抽帧模式扩展 | I-068（opus5 §四） |
| W13 | edge-tts 调用方式的条款判断（本仓写作「免费接口」「微软在线语音」，机制 SSOT vibe-tts 写作「非官方客户端」；缺一手微软条款文本，未取证） | edge 出现限流类故障，或上游出现批量访问被封禁的记录 | [VOICE-CLONING.md](../../references/VOICE-CLONING.md) edge 义务条与 [PIPELINE.md](../../references/PIPELINE.md) 许可段的措辞对齐 | I-116（[moneyprinterturbo-mapping](../research/moneyprinterturbo-mapping.md) C2） |

<a id="I-072"></a>
## I-072：类比条款三型对齐：零类比出口升三型通用 + A-14 悬空指针改指实存节 + 硬律计数副本漂移

**表因**：类比条款族三处缺陷——02-planning「零类比直讲合法」嵌在 C 型信源括号内而 03-narration 以规定语气写「难点概念配 1–3 句类比」（A/B 型执行者读成必须有类比，与禁剧场条款张力）；DIRECTING-CRAFT A-14 令核对「全片隐喻注册表（02 视觉语言）」而 02 无该节（指针出生即悬空）；02「对齐 guided-learn 类比四硬律」计数过时（GL 现行五硬律）。

**根因**：I-032（012fd602，PR #28）承接 GL 类比纪律时把零类比合法声明写进了 C 型括号、未提三型通用；A-14 由 I-048（83d0ce1，PR #41）指向当时规划未落地的注册表增量；硬律计数是副本计数——GL 上游演进为五律后本仓副本未跟（数字应住上游、引用用指针）。2026-10-16 context-layer 集（B 型）零类比直讲整集可行且过全部机器门，但流程只能靠评审报告显式声明兜底，实证 A/B 型无显式出口。

**定性**：T1 错误修正（自相矛盾 + 死链 + 事实错误；条款语义对齐，不改门禁）。

**处理方式**：02:21 零类比出口升三型通用一句（括号内去重防双事实源）+ 去计数留规约指针；03:127「配」改「可配」并明示三型合法（Worked Example 硬要求逐字保留）；A-14 改指实存节「02 叙事策略」+零类比集免查。PR [#55](https://github.com/ThreeFish-AI/vibe-video/pull/55)（分支 ThreeFish-AI/rsi-072-analogy-clause-three-type，commit 129fe2c2）。

**后续防范**：上游规约计数一律指针化不抄副本；规约条款变更时对「条款生效前开工」的在制集做一次合规回检（本次剧场返工 ISSUE 同源教训的规约侧对偶）；「零类比直讲合法」未来如需执法面锚定（test_source_types），另立条目（本次超 T1 边界未做）。

**同类问题影响**：所有 A/B 型集的类比写作决策；DIRECTING-CRAFT 其余指向「02 视觉语言」增量交付物的验法条目（如有同型悬空按同法改指实存节）；被弃候选 c3（落地隐喻注册表节）作暂缓项——触发条件：出现需要跨镜核对隐喻一致性的多类比集，预期落位 references/02-planning.md 叙事策略节。

<a id="I-073"></a>
## I-073：主题门表面绑定色误报：--check-theme 全量扫描把 paper*/terminal* 槽按「概念色 on bg」判 FAIL

**表因**（2026-10-16，context-layer 集 ⑨ 草渲 QA）：`qa_frames.py --check-theme` 对含纸面/终端双表面色板的集报 FAIL 3——paperInk #171C26（1.11:1）、paperInkDim #5a6472（3.15:1）、terminalBg #0B0E14（1.02:1）对 theme.bg 对比度 < 4.5。三个色全是表面绑定色：paperInk/paperInkDim 落纸面（#F2F5FA 上，对纸面实测远超 4.5）、terminalBg 是终端内底——语义上永不出现在页面 bg 上，「对 bg 配对」的 FAIL 不对应任何真实可读性风险。

**根因**：门实现按「theme.ts 全部 hex 对 bg」扫描（THEME_COLOR_RE 提取 + 逐一配对），未区分「页面概念色」与「表面绑定色」两类语义槽。Chesterton 溯源（`git log -S THEME_COLOR_RE` → 初版 f418950）：①门初版时 seed 的 [theme.ts.tmpl](../../assets/video-skeleton/video/src/design/theme.ts.tmpl) 只有七个底座槽（bg/panel/panelBorder/text/dim/danger/ok）+概念色占位——theme.ts 内一切非容器 token 语义上都是「页面读的字」，全量扫描当时无歧义；②豁免行与门同龄（初版即含 `bg/panel/panelBorder` + `*Deep` 后缀），证明设计者已知全量扫描的容器色误报形态，选择硬编码豁免清单应对；③[08 视觉契约](../../references/08-remotion-implementation.md)「面色常量绝不进 theme.ts——深色面板色会被当概念色查而直接 FAIL」是用行政约束（3D 面色放模块内）规避第三类误报，只覆盖 3D 面色语境。演化破绽：context-layer 集把 paper/paperInk/paperInkDim/terminalBg 四个 DOM 表面槽收口进 theme.ts（多场景复用的全局 token，放模块内会跨场景重复；它们不是 08 语境的 3D 面色，行政约束未覆盖 DOM 表面）——门与契约都没跟上 token 语义演化，「每新增一类表面槽就改一次脚本豁免或写一条行政禁令」的策略过时。

**定性**：门禁误报（判据辖域过宽的系统性误报）· 新增豁免出口=放宽，按 G3(b)/(c) 升 T3——仅 Draft PR、Chesterton 调研、盲评回放、回归测试全数履行。

**处理方式**：`check_theme` 豁免行追加 `key.startswith(("paper", "terminal"))`（与既有 panel 系 / `*Deep` 豁免同构，无新机制），[qa_frames.py](../../scripts/qa_frames.py) 头部 docstring 同步豁免口径；回归测试三条钉住失败形态——`test_check_theme_surface_slots_exempted`（表面槽夹具转净）、`test_check_theme_still_fails_low_contrast_concept`（真低对比概念色仍 FAIL，防豁免打开检出口子）、`test_check_theme_surface_prefix_does_not_shadow_other_keys`（前缀豁免只遮蔽同前缀键；`paperline` 豁免而 `term` 非前缀仍 FAIL）——既有 `test_check_theme_golden_output` 全文黄金合同继续覆盖常规过门集不劣化。**豁免口径选择**（三案比选）：A) 键名前缀豁免（取）vs B) 显式豁免清单（theme.ts 注释标记=机器读注释反模式且每集改、脚本枚举表=不随前缀泛化每集改脚本）vs C) 概念色显式声明制（theme.ts 声明 conceptKeys 只查声明的）——C 口径最正交但「未声明即全盲」是三类中最大的静默放行风险且全部存量集要迁移，B 双形态各有维护税；A 迁移成本零、与既有机制同构、豁免面收窄到两个强语义前缀、真概念色仍被查。**Chesterton 结论**：门原意自始是「概念色 on bg ≥ 4.5:1」可读性判据（[08:271](../../references/08-remotion-implementation.md)），表面绑定色语义上不落页面 bg，对 bg 配对从来不是门的设计目标——豁免是把门收窄回设计辖域，不破坏原意。**可证伪预测**：豁免有效 ⇔ ①context-layer 形态夹具（paper/paperInk/paperInkDim/terminalBg + 合格概念色）FAIL 3→0；②含真低对比概念色（#5A6274 类）夹具仍 FAIL；③`term`/`muted` 等非前缀低对比键逐一仍 FAIL。任一不成立即豁免打开检出口子，回退本改动。Draft PR 由主 Agent 开（T3 盲评回放编排）。PR：[#56](https://github.com/ThreeFish-AI/vibe-video/pull/56)。

**后续防范**：theme.ts 引入新语义槽族时（未来 card*/screen* 类表面），同步评估是否属「不落页面 bg」辖域——是则扩豁免前缀并在本条目追加复盘点，不是则该槽值须过 4.5:1；不要再以「行政禁令禁止进 theme.ts」应对 DOM 表面槽收口需求（多场景复用 token 进 theme.ts 是合理演化，08 的行政约束仅辖 3D 面色）。

**同类问题影响**：`check_series.py` 的撞色检测消费 series.json 的显式 `accents` 登记面（非 theme.ts 全量扫描），与表面槽正交——表面槽不登 accents 即不受影响，无需同步改动；`test_check_theme_golden_output` 黄金合同行集不受豁免影响（[fixtures/theme.ts](../../tests/fixtures/theme.ts) 无表面槽，输出逐字节不变）。

<a id="I-074"></a>
## I-074：媒体面派生链与改稿再生纪律成文——图示真源链、指纹清单禁手改与 TTS 降级出路

**表因**：narration 与 archify candidate 改稿后「改哪里、重跑什么、什么禁手改」无规约可依——episode `video/public/archify/*.json` 是录制清单非 candidate（candidate 图源真源在工作区所在内容仓 `docs/diagrams/<slug>/`）、episode 侧 html 为 gitignored 本地产、audio manifest 每句 `durationSec` 是实测时长（手改文本即与 mp3 静默分叉）。改前 [SKILL.md](../../SKILL.md) 内 candidate / `docs/diagrams/` / `durationSec` 三串 grep 均 0 命中（origin/main 实测），改稿再生路径只存在于操作者经验。

**根因**：媒体面派生链与「带指纹清单只能管线再生」纪律未成文——路由壳（SKILL.md）无锚点承载，规格层（PIPELINE.md）无细则住处，改稿决策每次靠回忆或事故复盘兜底。

**定性**：非阻断改进（模板缺位类运行时证据，T2）。

**处理方式**：[PIPELINE.md](../../references/PIPELINE.md) §五新增「媒体面派生链与改稿再生」小节——图示链三层辨析（candidate 图源真源 → 本地产 HTML → 录制 sidecar，改 candidate 后重 finalize 重录）与配音链（manifest `durationSec` 指纹清单，改稿走 `tts` 再生、服务不可用登记待办）；[SKILL.md](../../SKILL.md) 图示资产句与逐字稿不变量行各追加从句指针，17 处等量压缩守 8000 字预算（7989/8000，`test_body_within_budget` 实测）；[tests/test_media_derived_chain.py](../../tests/test_media_derived_chain.py) 锚点钉子测试两例（SKILL.md 路由壳 `durationSec`/`docs/diagrams/` 锚、PIPELINE §五 sidecar/candidate 辨析锚）钉住纪律文本不被误删。PR [#59](https://github.com/ThreeFish-AI/vibe-video/pull/59)（分支 ThreeFish-AI/rsi-074-media-derived-chain-regen）。

**后续防范**：改 candidate 后须重 finalize 出集侧 html 并重录受影响章节——改的是真源，集侧产物全部派生；带指纹清单的产物（audio manifest、录制清单）只能管线再生、禁手改；TTS 服务不可用时登记待办，勿以手改 manifest 文本顶替实测时长。

**同类问题影响**：所有含 archify 图示与配音的重制集改稿流程——改稿后图示与配音两侧的再生决策都依赖本条成文的派生链纪律；未来新增媒体派生物类型（如字幕烧录档）时按同法入 §五 小节并在 SKILL.md 路由壳补锚。

<a id="I-075"></a>
## I-075：主题门论据句文档债：I-073 豁免落地后 references/08 读色契约仍称「遍历全部色 token」

**表因**：I-073（PR #56）把 `--check-theme` 的 vs-bg 配对扩出表面绑定色豁免（paper*/terminal*，叠加既有 bg/panel/panelBorder/*Deep 共六类槽位）后，[references/08](../../references/08-remotion-implementation.md) 读色契约论据句仍写「遍历 theme 全部色 token」——门行为与文档论据不再逐字吻合（origin/main `66f4f489` 实测，句子在 150 行）。

**根因**：门行为演进时改动面未含 references/08，论据句未同步；论据句由建仓初始提交 `f418950`（2026-09-21）引入，初衷是为「面色常量放模块内、绝不进 theme.ts」行政约束提供门禁论据，行政约束本身自洽，仅全称论据在豁免扩面后失实。

**定性**：非阻断改进（文档与已落地门行为不符的事实性文档债，T1——captured T2 经 Steward＋Verifier 双重复核降级）。

**处理方式**：references/08:150 论据从句改为「只对未豁免的色 token 做 vs-bg 配对（容器/描边与表面绑定色豁免，清单以 qa_frames.py `check_theme` 为准）」——真实辖域表述＋口径 SSOT 指针、不枚举豁免模式清单（枚举即第二事实源，豁免面演进即再漂移）；行政指令句与后果句逐字保留。PR [#60](https://github.com/ThreeFish-AI/vibe-video/pull/60)（分支 ThreeFish-AI/rsi-075-theme-gate-doc-sync）。

**后续防范**：改 `check_theme` 辖域（扩/缩豁免面、调阈值）时，references/08 论据句随动核对——文档只留语义类别与 SSOT 指针的式样使常规演进不再强制改文档，仅当语义类别本身变化时须同步。

**同类问题影响**：check-theme 辖域的其余文档面无同型漂移——[PIPELINE](../../references/PIPELINE.md) 工具表与 [09](../../references/09-render-qa.md) FAIL 表只述用途与阈值、不述扫描辖域；qa_frames.py FAIL 消息内嵌「references/08 视觉契约：概念色须 ≥4.5:1」指称与模块 docstring 豁免口径（I-073 已同步）在新表述下均仍成立。

<a id="I-076"></a>
## I-076：改图重录指引与齐备跳过行为自相矛盾——「产物已齐」判定不感知内容漂移，缺省静默跳过致 draft 假绿

**表因**：媒体面收敛轮实录——分集改 views json note 并重出 HTML（mp4/png 未删）后，按 [PIPELINE.md §五](../../references/PIPELINE.md) 图示链指引跑 `record_archify_all.py --project $P`（无 `--force`），干跑与实跑均按「产物已齐」逐图跳过（12/12、mp4 为旧录），下游 build/check/qa 全绿而 draft 吸收的仍是旧素材（静默假绿）。

**根因**：图示链句（I-074/PR #59 引入）写了三步指引但未写齐备判定的存在性前提；`record_archify_all.py` 的齐备判定（`stale_reason`）只查产物 mtime vs sidecar mtime 与 views 章节集对齐两道，不感知 HTML/candidate/views note 内容漂移，且 `--help`（:251）自述「缺省跳过已齐的图」——两处文本对「图已改、产物未删」场景指令相反。

**定性**：T1（规约自相矛盾，免盲评；净增 0 行）。`--force` 与缺省跳过自 PR #16（d02992d）即有，脚本侧自洽，缺陷纯在规约侧。

**处理方式**：[PIPELINE.md](../../references/PIPELINE.md) 图示链句原句全文保留、段内追加从句——改图/改 views 后旧产物未删时，重录必须加 `--force`（或 `--only <slug> --force` 定点）；齐备判定只看产物文件是否齐，不感知 HTML/candidate 内容漂移。新增回归测试 `test_pipeline_diagram_chain_carries_force_anchor` 双锚存在性断言（红绿对拍：origin/main 两锚串 0 必红）。四案比选（改脚本感知 HTML mtime＝行为变更 T2 级且 gitignored 本地产 mtime 易误报／`--force` 缺省 True＝回退 I-031/033 增量录制成本设计／另开新节＝第二定义处，均不取）。PR [#61](https://github.com/ThreeFish-AI/vibe-video/pull/61)（分支 ThreeFish-AI/rsi-076-rerun-force-skip-drift，commit 7e922e6＋763e539）。

**后续防范**：媒体面改稿重录（改 candidate/HTML/views）时按新前提从句执行——产物未删一律 `--force`；引用本条锚点判据的测试已钉住指引句，删改即红。

**同类问题影响**：媒体面重录指引的其余文档面无同型漂移——[SKILL.md](../../SKILL.md) 图示资产句为路由指针非命令副本（详细前提归 §五），[10](../../references/10-final-render.md) 定点重录本就在用 `--only <slug> --force` 形态，[PIPELINE](../../references/PIPELINE.md) 工具表只述用途不述缺省跳过语义；录制器侧 `--help` 自述与 `stale_reason` 实现自 PR #16 起自洽，缺陷纯在规约侧，脚本零改动。

<a id="I-078"></a>
## I-078：归属句模板与示例文本仍示范上游已整改的「拆过/失效形态」旧句式

**表因**：上游内容仓完成「拆/失效」词族整改（2026-10-22）后回扫 skill 文本面：[references/01](../../references/01-source-extraction.md) 三级证据【三】归属句模板（:112「作者拆过源码，他说…」）、[check_series.py](../../scripts/check_series.py) 规则 7 改写示例（:35 两处「课程作者拆过源码…」「有人拆过它的源码…」）、[PIPELINE](../../references/PIPELINE.md) :92 与三份包装器 docstring（assets/video-skeleton/scripts/{qa_frames,tts,build_narration}.py:8）的同款句「静默跳过是被禁止的失效形态」共三簇旧句式仍在示范位——新分集照模板起草会复写已整改用词（origin/main `58f45a4` 现文实测）。

**根因**：示例句式由 `d02992d`（PR #16，2.0.0 全新维护重构）一次性引入，当时无词族口径约束；上游内容仓完成词族整改后 skill 侧未随动。非刻意坚持的措辞决策（`git log -S` 证明相关字符串自引入后零改动），无历史决策冲突。

**定性**：T2（模板缺位的口径分叉类，盲评三子代理结构 specB 胜出）。

**处理方式**：7 文件 +10/−10 纯等量替换——归属句模板改「作者拆解过源码，他说…」（SSOT 定义处）；规则 7 示例两处与 [test_check_series.py](../../tests/test_check_series.py) 4 处 fixture/docstring 逐字同步（断言信号是「课程」标识与标题/顺序词，改字面不影响判定）；PIPELINE:92 与三包装器 :8「失效形态」→「问题形态」四处同改保持口径一致。触碰不变量 3（frozen Remotion skeleton）带权衡：改的是模板侧 SSOT 定义处非任何集的复制件，工作区既有集副本按包装器 docstring「修缺陷 = 改模板 + 全集同步」整组拷齐三份包装器（纯 docstring 改动、行为零风险；暂不同步的集按 skeleton.toml 口径登记 `[[skeleton.generation]]` 代际滞后，不走 `[[skeleton.drift]]`——drift 只收该集特有偏离），本仓机器执法为模板↔副本动态比对、无字节硬锚定（machine_checks 全绿实证）。全仓另 6 处「失效形态」工程注释位（scripts/pipeline.py:654/1078、check_archify_coverage.py:51、tests/test_stages.py:174、tests/test_paths.py:97、tests/test_wrapper_resolver.py:3，ISSUE-168 对账/failure mode 名词）刻意不改——非给起草者的示范位，超出最小干预面。PR [#62](https://github.com/ThreeFish-AI/vibe-video/pull/62)（分支 rsi/attribution-template-term-sweep，commit 1b3506c）。

**后续防范**：上游内容仓做词族/口径类整改后，回扫 skill 文本面（references/ 示例句、scripts/ docstring 示例、assets/ 模板注释）核对示范位是否随动——示范位是口径的放大器，漏一处即新分集复写一处。本条合并后，下游内容仓须把三份包装器整组同步到全部既有集（否则 `verify_skeleton --strict` 每系列各报 3 处 STALE）。

**同类问题影响**：全仓示范位孪生已尽——「拆过」示范位零残留（台账与 CHANGELOG 的 A→B 引文除外）、「失效形态」仅存上述申报 6 处工程注释位；「拆解过」6 行、「问题形态」4 处逐字同款到位；钉词形回归测试经裁决不加（规则 7 执法词面为站点标识、与「拆」字无关，改示例字面不影响判定方向）。

<a id="I-079"></a>
## I-079：版本号放弃 semver major 口径：历史 1.0.0/2.0.0 与未发版预埋的 3.0.0 整体归一为 0.0.x patch 递增

**表因**：用户决策（2026-10-22）放弃 semver major 口径；SKILL.md 的 `3.0.0` 是 PR #39（更名 vibe-video）在 Unreleased 批次预埋的建议发版号，尚未发版。

**根因**：1.0.0（2026-09-21）与 2.0.0（2026-09-25）两次破坏性变更均按 semver major 升号，但本仓无 git tag、无外部依赖方，版本号唯一载体是 SKILL.md + CHANGELOG——major 号对个人 skill 仓无「不兼容承诺」的消费者收益，只剩编号虚高与认知摩擦。

**定性**：口径决策（非缺陷）；纯编号归一，行为与机制零改动。

**处理方式**：映射 `1.0.0 → 0.0.1`、`2.0.0 → 0.0.2`——CHANGELOG 两节节名与节内自指（「0.0.2 模板」两处、「在 0.0.2 一并移除」、「旧版 1.x（现 0.0.1）」）同步；[SKILL.md](../../SKILL.md) `metadata.version` 由 `3.0.0` 归一为 `0.0.2`；Unreleased 批次「建议发版 3.0.0」改「建议发版 0.0.3」，此后发版一律 patch 递增；[test_docs_paths.py](../../tests/test_docs_paths.py) docstring「2.0.0 起」→「0.0.2 起」。外部版本号（archify CLI 3.0.0、docs/research 外部仓）与本台账既有历史条目（历史记录面，不在 test_docs_paths 现行文案面内）刻意不改。

**后续防范**：发版只升 patch 位（0.0.3、0.0.4…），不再升 minor/major；引用历史 commit/PR 标题中的旧版本号按数字对应翻译（1.0.0↔0.0.1、2.0.0↔0.0.2、原 3.0.0 批次↔0.0.3）。

<a id="I-080"></a>
## I-080：规则 7 观众层无署源豁免：用户审批的「首尾署源」设计与全量匿名门正面冲突

**表因**：claude-code-chapters ep1 文案审批（2026-10-29）用户指令——除首尾部的既定署源位（说明源信息来自 Learn Claude Code 及其相关信息）外，观众层其余位置不得提及信源任何信息。落地即撞门：`check_series.py` 规则 7 将 `learn.shareai` / `Learn Claude Code` / `shareAI` / `课程` / 章号 `s01–s20` 列为**全系列强标识禁词**，观众可见层（narration 口播行+画面备注 / storyboard / scenes 字符串）没有任何署源豁免位——片尾署源句「改编自开源课程 Learn Claude Code」必 FAIL，制片门被审批稿自身堵死。

**根因**：规则 7 的设计前提是 2026-08-23 的「观众层匿名化」系列定位决策（站点只作组织骨架、观众不得感知其存在，署名义务在仓库层履行）。该前提被用户 2026-10-29 的新政策部分推翻——归属义务上移到「片头署源角标 + 片尾署源句」两个既定位置——但门禁没有配套的按位豁免机制，内容政策演进无落地通道；`course_series_ids` / `next_card_series_ids` 已是「内容策略住工作区配置」的先例，署源位却无同构入口。

**定性**：阻断性缺陷（对当前制片：审批稿无法过 `check` 门；机制面：内容政策演进缺执法通道）。

**处理方式**：[PR #64](https://github.com/ThreeFish-AI/vibe-video/pull/64)（分支 ThreeFish-AI/rsi-080-source-credit-exemption：2232a96 实施与测试 → dc14cc1 台账/CHANGELOG/PIPELINE → 86095a9 references/08 过期断言改写）；独立核验子代理 G0–G4 全 ✅（/tmp mini 工作区正反例实测 + 全量 pytest 两跑 rc=0）

**后续防范**：署源位一律白名单制——句 id + 场景 stem 双键显式登记进工作区 `vibe-video.toml` `[check_series.source_credit."<slug>"]`，未登记位置仍全量执法；配置引用该集不存在的句 id / stem 直接 FAIL（防 typo 静默空转）；豁免面只覆盖口播句行、其所属 beat 的画面备注、storyboard 同 id 行、具名场景文件四处，不做全文豁免。

**同类问题影响**：规则 8（下期卡）已是「装置落地才执法」的按系列分级先例；本条为规则 7 补同构的按位分级，不改变其余观众层的匿名执法强度。

<a id="I-081"></a>
## I-081：episodes 系列子文件夹布局扫描盲区：check_series/verify_skeleton 单层假设致嵌套集零扫描与指纹误报

**表因**：用户要求把一个 20 集系列挪入 `episodes/<系列组>/<集目录>` 子文件夹（一级嵌套，series.json 以 `path` 字段登记落点），现机制三处单层假设同时失守：①`check_series.py` 规则 7 受检面（AUDIENCE_GLOBS）与规则 1 组件容器（SPOKEN_CONTAINER_GLOBS）只枚举 `episodes/*/…` 一级模式——嵌套集零扫描，站点标识违规**静默假绿**（比 FAIL 更危险）；②规则 7 归因 `parts[1]` 对嵌套文件取到组名——署源豁免（source_credit，I-080）与 is_course 判定全部错位；③`verify_skeleton.py` 集工程根直拼 `episodes/<slug>`（嵌套集全数落空、28 个受门文件齐刷 STALE 假报），两门孤儿发现均只 iterdir 一级（组目录被当孤儿假报、组内未登记集不可见）。

**根因**：机制写作时（PR #16 2.0 重构引入 glob 与直拼、PR #42 扩面引入容器 glob）episodes 为单层平面布局，无嵌套需求也无「拒绝嵌套」的显式决策——单层是**偶然事实**被编码进了三处独立实现（glob 模式 / 归因段取 / 路径直拼），而 series.json 的 `path` 字段本就是落点 SSOT（规则 1/4/6/8 均按它拼接、天然兼容嵌套），三处实现却各自绕开了它。

**定性**：阻断性缺陷（嵌套布局下制片门假绿放行违规内容、漂移门假红阻塞提交）；静默盲区形态优先级高于误报。

**处理方式**：[PR #65](https://github.com/ThreeFish-AI/vibe-video/pull/65)（分支 ThreeFish-AI/rsi-081-episodes-subfolder-layout：649b877 实施与测试 → 70e3e4a 索引行预合并态修正 → 评审追加 19ad502 build_narration 嵌套修复 / 9e5082e SKILL.md 嵌套口径与 I-082 登记）；核验：作者 G0–G4 全 ✅、Context-Reviewer 复审「可合并」、评审端三维对抗复核零确认 finding、machine_checks 1059 passed / 21 skipped RC=0——glob 双档枚举（每模式补 `episodes/*/*/…` 变体，刻意不用 `**`：pathlib 语义匹配任意深度，多级嵌套是非目标形态却会隐性获得执法面、零层误匹配让归因错乱）；规则 7 归因改 `path` 建表 + 文件前缀最长匹配（未登记文件回退单层段取，孤儿语义不变）；`verify_skeleton` 集工程根按 `path` 解析（缺省回退平面惯例）；两门孤儿发现下探组目录一层（含 `video/` 或 `script/` 判集目录，组目录自身不点名、组内未登记集照常点名）；评审追加 build_narration.py `emit_series_layers` 嵌套修复——series.json 锚定改 `paths.find_upward` 哨兵搜索（无哨兵独立工程回退旧平铺锚，行为不变）、本集归属按登记 `path` 解析比对（旧 `root.parent.parent` 锚与 `episodes/{root.name}` 字面比对让嵌套集 series-layers.json 静默不刷新，P6 身份卡/下期卡数据面陈旧）。测试 +8 例（嵌套布局全绿 / 规则 7 嵌套标识 FAIL / 署源豁免归因生效 / 嵌套孤儿点名 / 组件容器第二档 / 指纹经 path 解析 / 孤儿点名不点组目录 / build 嵌套派生 series-layers）。

**后续防范**：布局类假设不允许绕过 series.json `path` 字段自行拼路径——凡按集定位的代码一律经 `path` 解析（本次三处中两处是绕开 SSOT 的直拼）；glob 受检面新增布局形态时同步补双档枚举并用「干净嵌套布局全绿」负控钉住（无假报）与「嵌套违规仍 FAIL」正控钉住（无盲区）。

**同类问题影响**：规则 1 主体（narration 反串线）/ 规则 4 正向 / 规则 6 / 规则 8 均按 `path` 拼接、本就兼容嵌套（复现实证）；scaffold 建集仍落单层（挪入子文件夹 = mv 后同步 `path`，见 PIPELINE.md 工作区布局节），多级嵌套与迁移工具非目标不做。

<a id="I-082"></a>
## I-082：episodes 嵌套布局在制片工具与分发模板的残余单层假设（record_archify 定位器、gitignore/README 模板）

**表因**：I-081 让执法门（check_series/verify_skeleton）与 build 链（build_narration）支持一级系列子文件夹后，同源单层假设在其余按集定位处仍有三处残余：①`scripts/record_archify.py` 的 `find_remotion` 以 `episodes/*/video` 一层 glob 定位已装好的 remotion CLI——全嵌套工作区下 cdp 采集预检误报「未找到任何集的 node_modules」（装了也找不到）、`probe_dims` 静默降级（仅提示不阻塞）；②`assets/workspace/gitignore.tmpl` 的 audio/ 与 archify 派生物 ignore 行是 `episodes/*/…` 单星——嵌套集的大件派生物不被 ignore（mp4/mp3/wav 三行走 `episodes/**` 已覆盖嵌套），纯嵌套工作区 git status 被污染；③`assets/workspace/README.md.tmpl` 与 `assets/video-skeleton/README.md.tmpl` 的目录树 / `$P` 展开式 / 命令示例仍单层表述。

**根因**：与 I-081 同根——episodes 单层是历史偶然事实，被编码进 glob 与 scaffold 分发模板；I-081 按「执法门受检面 + build 链派生」划定修复白名单，制片工具与分发模板不在门禁路径上、未随动。

**定性**：非阻断改进。无执法盲区（执法门已全覆盖嵌套）；record_archify 是 best-effort 定位器且当前真实工作区仍有平铺集可命中，gitignore/README 只影响全量嵌套工作区的仓库卫生与新人可读性。

**处理方式**：分支 ThreeFish-AI/rsi-082-nested-residuals（[PR #68](https://github.com/ThreeFish-AI/vibe-video/pull/68)：8f60519 实施 → f572f7b 合并前 Review&Fix 修复轮）：①`find_remotion` 补双档 glob（`*/*/video` 第二档，沿 I-081 比选结论不用 `**`——任意深度匹配让多级嵌套这个非目标形态隐性获得支持面；比 series.json `path` 建表更小干预：这是「任一集装好即可用」的能力探测而非按集归因，无需注册表）；②`gitignore.tmpl` audio/ 与 archify 派生物四行统一 `episodes/**`（与既有 mp4/mp3/wav 三行同口径；`**` 匹配零层故平面布局同盖，不改第二行枚举——gitignore 语义下两案等价、双行徒增行数）；③两份 README 模板目录树 / `$P` 展开式 / 命令示例补嵌套从句（口径同 SKILL.md `$P` 行「嵌套看`path`」）——video-skeleton README 属 skeleton.toml `seeded` 档（复制后自由、不设门，verify_skeleton `GATED_CLASSES` 不含 seeded），改模板不触发「改=模板+全集同步」义务与漂移，既有集零 STALE；随带 workspace README 四处 `<slug>-video` 中性化（`<slug>` + 兼容口径一句，I-083 ledger 移交）。溯源：三处残余同由 d02992d（PR #16，2026-09-25 的 2.0.0 规范重构）一次性引入，I-081/I-083（PR #65/#66）未触碰此四文件、非回退。复现对照（demo-group/ep-n1 合成 fixture）：改前 `find_remotion` 对嵌套集返回 None（cdp 预检误报根）、真 `git check-ignore` 下嵌套 audio/ 目录与 webm/end.png 派生物不被盖、README 模板含 `-video` 示范且锚无嵌套注；改后全绿；合并前 Review&Fix 补修 gitignore 测试隔离缺口（GIT_CONFIG_*/dev/null 不屏蔽默认 XDG ignore，check-ignore 改 -c core.excludesFile 置空——反证：XDG ignore=`*` 下 BASE 模板原测试假绿、修复后变红、HEAD 模板仍绿）。核验：作者 G0–G4 全 ✅；五维对抗复核 3 raw → 2 确认（缺台账回填、测试 excludesFile 隔离缺口）+ 1 驳回（CHANGELOG 自适配说明）；修复后盲审 0 确认；machine_checks 1067 passed / 21 skipped RC=0 对拍基线净增 +6 零回归；ruff==0.14.5 零告警。回归测试 +6（嵌套命中 / 平面向后兼容 / 多级嵌套非目标——最小 playwright stub 令 machine_checks 无 playwright 环境真跑而非跳过；git check-ignore 功能钉 / README 布局中性；$P 锚嵌套注）。

**后续防范**：同 I-081 防范条——凡按集定位的代码一律经 series.json `path` 解析；scaffold 分发模板（gitignore/README）属布局表述的第三事实源，布局形态演进时随 PIPELINE.md 同步。

**同类问题影响**：deliver.py / pipeline.py / tts 族 / qa_frames / captions 等经 `--project` 入参或 `ep["path"]` 定位，不受影响（I-081 评审期逐一核验，见 PR #65 评审记录）。

<a id="I-083"></a>
## I-083：scaffold 建集 -video 后缀硬校验与已废除的集目录命名约定冲突——按现行约定新建集被拒

**表因**：上游内容工作区已按用户决策全面废除集目录 `-video` 后缀（35 集改名、全门禁全绿，series.json slug 即目录名），而 [scripts/scaffold.py](../../scripts/scaffold.py) 建集仍硬校验 `slug.endswith("-video")`——按现行约定新建无后缀集直接被拒（复现：`scaffold.py demo-ep --title x` → `slug 须以 -video 结尾` rc=1）。SKILL.md `$P` 变量行与建集用法行、PIPELINE.md 变量定义 / 目录树 / 建集节、references/08 实例化命令、evals.json 断言串的 `<slug>-video` 表述同源滞后。

**根因**：校验由仓库早期提交（f418950，2026-09-21；随 PR #16 规范重构迁至 scripts/ 不改行为）引入，报错文案「与既有四集一致」自证初衷——把当时「工作区仅有四集且全带 -video」的**存量现状**固化为建集硬约束。命名约定属内容侧决策（series.json slug 即目录名，机制无后缀假设：check_series / verify_skeleton 均按 `path` 字段定位），存量现状翻转后校验失去事实锚点，从「固化约定」变成「与现行约定正面冲突」；scaffold 是模板实例化器，slug 本就是自由字符串，该校验是多余的一层约定耦合。

**定性**：阻断性缺陷（按现行约定无法新建集）；配套表述漂移非阻断但同源。

**处理方式**：分支 ThreeFish-AI/rsi-083-scaffold-suffix-relax（[PR #66](https://github.com/ThreeFish-AI/vibe-video/pull/66)：364980f 实施 → c7e06b1 Context-Reviewer 补登 → 4fcc6cb / 22a1430 Review&Fix 修复轮）：删除硬校验两行——比选三案取直接删除（WARN 降级 / 新 flag 均以「后缀仍是值得提示的常态」为前提，该前提已假：WARN 对正常态必为噪声、flag 把现行默认约定做成 opt-in 例外语义颠倒，均违 YAGNI 与最小干预）；scaffold.py docstring / init 结尾提示 / `--help` / 缺参报错四处与 SKILL.md `$P` 行、PIPELINE.md 三处、references/08 命令示例、evals.json 断言串同步中性化为 `<slug>`，兼容口径「既有集可带 -video 后缀（历史命名形态）」在 docstring / `--help` / PIPELINE 建集节各一句；测试 `test_scaffold_rejects_bad_slug_and_existing_dir` 按新语义拆为 `test_scaffold_accepts_suffix_free_slug`（无后缀建集正例）+ `test_scaffold_rejects_existing_dir`（重名拒绝，顺带以 demo 词替换原用例里的真实系列名），既有带 -video 建集用例全数保留证向后兼容。复现对照：改前 demo-ep 拒绝 rc=1 / 改后建成 rc=0；demo-ep-video 改前后均 rc=0。评审修复轮（五维对抗复核 1 确认 finding + 用户确认补防）：① slug 补非空单段目录名守卫（拒含 `/` 与 `.`/`..`/空串，防 `../x`、`a/b`、`/abs` 写出 episodes/ 外——存量缺陷、旧 -video 校验本就不防穿越，恰在删码位顺手补齐；属文件系统安全不变量而非命名约定，目录名本就不含 `/`，与「机制面只认自由字符串」不冲突），新增 `test_scaffold_rejects_path_segment_slug` 钉住（五反例全拒 + 零落盘断言）；② PIPELINE.md 首行范例指针 `self-improving-agents-video` → `self-evolution/self-improving-agents`（上游 negentropy 1358bd467 去后缀 + 390c4fd9a 五系列分组后旧路径双重失效的清扫遗漏，经仓树取证钉定新落点）。核验：作者 G0–G4 全 ✅、Context-Reviewer 复审「可合并」；合并前 Review&Fix 五维对抗复核 3 raw → 1 确认（PIPELINE 范例指针）+ 2 驳回（references/01、08 的上游钉分支深链——目标分支上今日仍解析、改名仅存未合入分支，非本 diff 引入或暴露）；machine_checks 本机口径 1061 passed / 19 skipped RC=0（同环境基线对拍 main 1059/19：+1 用例拆 2、+1 守卫测试）；ruff==0.14.5 lint/format 零告警；冒烟 9 例对照（无后缀/带后缀建集 rc=0、穿越段/空串/./.. 全拒 rc=1、重名拒绝、零逃逸落盘）。

**后续防范**：命名 / 布局类约定不得编码进 scaffold 校验——约定住 series.json（slug / path 字段）与文档表述，机制面只认自由字符串 + SSOT 字段定位（与 I-081「凡按集定位一律经 `path` 解析」同向）；既有集的历史命名形态一律向后兼容不破坏。

**同类问题影响**：根 README quickstart `hello-video` 是 evals fixture 依赖的实例化示例（test_docs_paths 显式豁免），保留；`assets/workspace/README.md.tmpl` 的 4 处 `<slug>-video` 表述属 init-workspace 分发模板面（本条非目标「不动 init-workspace」），与 I-082 表因③的 README 模板残余同位，留 I-082 随带或另行处理；[build_narration.py](../../scripts/build_narration.py) 文件头 docstring 的 `episodes/*-video/` 纯表述滞后（行为已按 series.json `path` 解析，I-081），随下次触碰该文件捎带；video-skeleton frozen 模板零 -video 表述，frozen 面零触碰。

<a id="I-084"></a>
## I-084：文档死链两处——B 型「首次实践」外链宿主文件已随上游换代删除（master 404）+ I-009 详情内 I-010 旧 slug 锚点失配

**表因**：① [references/01](../../references/01-source-extraction.md) B 型节「首次实践」外链指向上游内容仓 master 的 `apps/negentropy-influence/episodes/claude-code-explained-video/research/source-notes.md`——该文件已随上游换代删除（negentropy PR #1189，提交 10cfdc0285），gh api 与 HTML 双口径实测 404；② 本台账 I-009 详情 A5 行的 I-010 链接写的是旧 slug 锚 `#rsi-010-骨架合法偏离登记面在-skill-侧工作区无登记入口`（PR #58 双层结构重构前的形态），重构后详情块统一 `<a id="I-NNN">` 形锚，旧 href 跳转落空（全文件 href×锚 id 机器对账：唯一失配即此一处）。

**根因**：① 例证链把「会变」的上游内容仓具体文件钉在浮动 ref（master）上——B 型信源分类本自承认「会变」（01 的全部增量纪律正由此推出），上游换代删除存量产物是常态演化，浮动深链必然周期性断；且上游集目录改名（去 -video 后缀 + 五系列分组）已在未合入分支排队，任何指向 episodes/ 深处的 master 路径（含集目录本身）近期还会再断一次——现存等价物与集目录都不是稳定锚。② 台账重构（PR #58）迁移了条目锚与索引行，但嵌在 I-009 详情表格内的第二引用面（叙述行内 href）未随动，且锚点命中性无机器门（href 是否命中 `<a id=>` 无执法，失配静默）。

**定性**：非阻断文档缺陷（例证链断 = 读者无法核验「首次实践」证据；锚失配 = 台账内跳转落空）；零行为影响。

**处理方式**：分支 ThreeFish-AI/rsi-084-doc-deadlinks（[PR #67](https://github.com/ThreeFish-AI/vibe-video/pull/67)：10e7098 实施 → 07eda0b / 925dda2 合并前 Review&Fix 修复轮）：① 首次实践外链三案比选取钉 commit 深链——ref 段 master → `1998183a7a23e32f9ae69d1ef392f0e7e66309ef`（文件删除前最后存在点 = 删除提交 10cfdc0285 的父提交）：(a) 改指现存等价物（该集 research/ 现行 `sources.toml` / `gl-notes.md`）语义错位——本句例证的产出物按规格就是 source-notes.md（同块下文「产出文件名用 `research/source-notes.md`」与 01 全文 B 型产出锚自洽），改指台账化后的 sources.toml 会让例证与规格自相矛盾，且 episodes 深路径在上游改名合入后必再断；(b) 去外链改描述式引用——长期稳定但句子手术大、丢失可核验的证据链；(c) 钉 commit——句法零变化仅换 URL ref、commit 不可变永久可达（api/html 双 200 复核）、语义保真（41KB 例证文件原样可读——删除前最后版本，即 2026-09-30 重调研版，信源分层登记与现行 01 规格一致），与 sources 锚行钉定 revision、PIPELINE「永久链」同纪律，采纳。② I-010 href 改 `#I-010`（现行锚）。修后复验：钉定 URL gh api 200、锚对账零失配。③ 同类面全量核查：全仓 grep `blob/master` 提取 15 个净 URL 逐条核验——5 可达（negentropy 台账、source-map 目录与首例、动效调研文档、本仓 PR #42）不动（I-083 评审裁定「目标分支上解析」非缺陷）；1 处即缺陷①已修；另发现 9 处确证死链（三图族资产，见同类问题影响）经主 Agent 核准扩圈随本条修复（涉圈两个 references 文件同步入白名单）；合并前评审补扫非 master 非 SHA 的浮动分支深链（`blob|tree/<branch>`）6 处——`feature/1.x.x` 5 处（台账 4 + references/08 1）可达不动，I-050 表因的上游台账链钉在已删分支 `claude-code-video-opening`（404）随本条改钉 commit + `#I-208`；另按读者实际点击的 GFM 渲染 href 复核，查出裸 URL 紧贴全角字符被扩展自动链接吞字（渲染 href 带中文尾巴 → 404，目标本身 200）14 处（台账 7，含上述 feature/1.x.x 4 处与 I-050 新钉链；docs/research 三文件 7），统一改 `<url>` 尖括号自动链接，渲染复验全 200。合计修复死链 12 处 + 渲染吞字 14 处；台账锚对账零失配、触碰文件相对链接全解析、渲染后 href 复验全 200。核验：作者 G0–G4 全 ✅；合并前 Review&Fix 五维对抗复核 5 raw → 2 确认（I-050 钉已删分支死链、缺台账回填）+ 3 驳回/降级（钉定版本取舍、标题「两处」口径、mmd 差异表述仅 PR 正文），修复后盲审 3 raw → 1 确认（裸 URL 渲染吞字）另案已修（925dda2）；machine_checks 1061 passed / 21 skipped RC=0 同环境对拍基线零回归；ruff==0.14.5 对触碰 py 文件零告警。

**后续防范**：skill 文档新增对「会变」上游内容仓的例证 / 证据外链一律钉 commit（或 tag 等不可变 ref），不裸用浮动分支深链；存量「目标分支上解析」的链不强制回改（I-083 裁定口径维持），断链一经发现即修。裸 URL 后紧跟非 ASCII 字符（全角标点 / 中文）一律以 `<url>` 包裹——GFM 扩展自动链接延伸到下一个 ASCII 空白，链接核验以渲染后 href 为准，不以源码正则提取的 URL 为准。台账锚点命中性入机器门：href×`<a id=>` 全文件对账失配即红（本条复现所用对账脚本可直接转正为 test_docs_paths 用例）。

**同类问题影响**：[INDEXTTS-2.5-ADVANCED.md](../../references/INDEXTTS-2.5-ADVANCED.md)（58 / 60 / 171 / 173 行）与 [VOICE-CLONING.md](../../references/VOICE-CLONING.md)（25 / 27 行）共 9 个资产外链同因 404——negentropy master `docs/assets/architecture|mermaid/apps/` 下 indextts--synthesis-flow / indextts--reference-audio / voice-cloning--architecture 三图族（png + html + mmd）已随 negentropy PR #1160（aaa7c81dc，流水线机制外置为技能时删除管线侧图资产）删除，而三图族四件套（dark/light png + html + mmd）早已随「架构图源入库对齐全局 Archify 规范」迁移现存本仓 `docs/diagrams/<slug>/`（该迁移当时刻意保留的 negentropy 外链在源仓删除后腐烂）——已随本条经主 Agent 核准扩圈修复：9 链接改指本仓相对路径（PIPELINE.md 图源行同款惯例，「存于源仓」尾注随迁去除），四件套 12 文件在场核验、相对链接从 references/ 位置解析可达；negentropy 台账 / source-map / 调研文档各 master 链今日全 200 不动；I-050 表因上游台账链同因（浮动分支随上游合并删除）已随本条改钉 commit。

<a id="I-085"></a>
## I-085：qa_frames 冻帧指纹对「装置静持+仅字幕在换」形态系统性误报

**表因**：16×16 mean_hash 的 cell 均值+单一全局阈值吞掉字幕带稀疏笔画重排（同带相邻帧必碰撞）；claude-code-chapters 四集 ≥8 处该 WARN 逐处人工 PIL diff 全证误报（diff max 196–253，实变落字幕带）。

**根因**：mean_hash 自 f418950 初始迁入即为单级判据；同一初始迁入已为 `--beat-heads` 头帧关冻帧判定（「静止 beat 的头帧指纹相同是合法态」——同判先例，PR #34 的过渡/loop 抽帧沿用 `freeze_check=False`）而常规相邻句帧路径漏同款形态。运行时证据：门禁无法判定（该形态 WARN 误报率 100%）。

**定性**：误报（判据粒度不足，非回退）。

**处理方式**：指纹相同帧对追加全帧 frame_diff（--compare 的 SSOT 判据，JND=12 抗 jpeg 噪声）二次复核：有实差降 INFO（含 bbox 定位、仅打印不进 WARN/FAIL 计数）；两帧全同维持 WARN（真冻帧不漏）；亚 JND 噪声不误判「实差」。references/09-render-qa.md 判据表冻帧行同步两段式判据与双处置（Split-Brain 消除）。落地 [PR #69](https://github.com/ThreeFish-AI/vibe-video/pull/69)：6c9180f 实施 → 14851b5 合并前上下文审阅订正轮。核验：作者 G0–G4 全 ✅（Verifier 终态 ready）；上下文审阅 2 发现（F1 beat 头帧关判归属订正、F2 台账六段式体例 + I-029 交叉引用）全数落地；主 Agent 合并前对抗复核（独立 worktree 全量 machine_checks + ruff 双门 + frame_diff JND 边界实证 |Δ|=12 属「无实差」）零 blocker；machine_checks 1070 passed / 21 skipped RC=0 对拍基线 1067 净增 +3 零回归；ruff==0.14.5 零告警。

**后续防范**：判据修改须同步 references/09 判据表指针；「裁字幕带」方向不可行（内容区静持是误报本体、裁带后必报且丢字幕敏感度）。盲评：内容维新版胜出（场景 1+2 双贡献——零人工排查 vs 旧版空手后人工兜底）、结构维平局。

**同类问题影响**：任何用 mean_hash/降采样指纹做冻帧或重复帧判定的管线（静持幕、片尾卡、loading 循环段同族形态）。[I-029](#I-029)（⏸，草渲半分辨率指纹假阳挂起条目）的候选「像素级对账指引」由本条全帧复核机械化覆盖——合并后宜在 I-029 追加带日期复盘点回指本条（同一问题只维护一处）。

**复盘（2026-11-02，I-088/PR #72）**：表因括注「实变落字幕带」系语义实变（换字）的落位表述，非全部像素差异的落位——I-088 亲历重检（四集误报帧非字幕区 extrema 196/196/226/226 全 >0）与 PR #72 评审真实语料只读复跑（章条系列 11 集共 15 对指纹碰撞帧对）均证误报帧对同时携带字幕带外差异（ChapterProgress 顶带前沿推进，bbox 纵贯全帧 y0≈0–1），I-088 三态判别下 15/15 仍全数 INFO、零命中新 WARN——本条误报族不重刷，I-085 修复语义保持。

<a id="I-086"></a>
## I-086：accents 可达性门执法点滞后于建档，登记层零预检

**表因**：check_series 规则 4 只查 accents「theme.ts 存在+系列内不撞色」；对比度 ≥4.5:1 契约（references/08）由 qa_frames --check-theme 在 QA 末端（依赖渲染产物）才执法。实案：20 集系列 ep20 #8260E8 对 bg 4.31:1 在 QA 末端卡门，色值已在 series.json accents/theme.ts/storyboard/planning/series.md 五处登记，修复牵连五处同步。

**根因**：两门分离系 f418950 泛化抽取时的先天形态（一管登记一致性、一管 QA 末端可达性）；对比度契约句同随 f418950 迁入（I-013 插入 ⑤ 时随规格文件顺移改名为 references/08）；scaffold 提示语一直口头提示 ≥4.5 但无机器执法。运行时证据：规约自相矛盾。

**定性**：门禁执法点错位（登记期防护缺位）。

**处理方式**：规则 4 内嵌 WCAG 对比度预检：from qa_frames import CONTRAST_MIN/THEME_COLOR_RE/wcag_ratio 三连同源（算法/阈值/基准单一事实源），accents 各色对该集 theme.ts bg <4.5:1 即 FAIL（错误信息含现值/比值/阈值/建议）；无 bg 令牌 WARN 跳过（对齐规则 4 分级哲学，末端 sys.exit 仍兜底）；不复制 I-073 豁免面（accents=登记语义）。存量核验：$B 版跑真实工作区 5 系列 35 集 FAIL 0 零命中（纯增量防护）。落地 [PR #70](https://github.com/ThreeFish-AI/vibe-video/pull/70)：fc638f8 实施 → 74599b3 合并前上下文审阅订正轮（台账溯源订正 + RSI- 旧前缀 token 清理 + ruff format 归位）。核验：作者 G0–G4a 全 ✅（盲评全门通过）；上下文审阅 3 发现（F1 legacy id 真红、F2 溯源事实错误、F3 format 漂移）全数落地；主 Agent 合并前对抗复核（独立 worktree 全量 machine_checks + ruff 双门 + bare env 零依赖 import 实测 + THEME_COLOR_RE 对 seeded 模板逐令牌对拍 + WCAG 数值复算）零 blocker；machine_checks 修复后复跑 1070 passed / 21 skipped RC=0 对拍基线 1067 净增 +3 零回归；ruff==0.14.5 零告警。

**后续防范**：色值可达性执法与登记一致性应同点；新门上线先跑存量对账；算法 import 单源防两套漂移。盲评：内容维新版胜出（场景 1+2 双贡献、answer 自报 WCAG 数值经复算全准）、结构维平局。

**同类问题影响**：任何「登记面与执法面分离」的视觉契约（字号、行高、色板族同族风险）。

<a id="I-087"></a>
## I-087：tts_resume 报错路径无透传用法提示，参数面与 pipeline.py tts 不一致

**表因**：顶层误放 --project 等 tts.py 旗标时只输出「error: unrecognized arguments」不给正确用法（--project 须放 -- 之后）；正确用法仅存 docstring、报错时刻不可见；与 pipeline.py tts 子命令顶层 --project 参数面不一致，首次调用即失败。

**根因**：argparse error() 只 print_usage、epilog 不进报错输出（实测证伪「加 epilog 即可」候选）；报错提示面自 PR #25 初建以来从未实现；两入口参数面差异系历史演化自然结果非回退。运行时证据：模板缺位。

**定性**：CLI 可用性缺陷（报错不自愈）。

**处理方式**：模块级常量 PASSTHROUGH_USAGE 单一事实源双路径消费：--help 走 epilog+RawDescriptionHelpFormatter、报错路径走 ArgumentParser 子类覆写 error()（仅公开 API）；docstring↔常量同源由规范化比对测试钉死；EXIT=2 参数语义零变化。4 新回归用例（base 全 FAILED 钉住失败形态）。落地 [PR #71](https://github.com/ThreeFish-AI/vibe-video/pull/71)：7ef9f35 实施 → 01ae012 合并前上下文审阅订正轮（旧前缀 token ×3 改 I-087 + ruff format 归位）。核验：作者 G1–G4a 全绿（T1 常规 PR 流程）；上下文审阅 4 发现（F1 legacy id 真红、F2 format 漂移、F3 rsi 适配档案漂移留痕、F4 `.temp` 假绿披露）处置齐；主 Agent 合并前对抗复核（独立 worktree 全量 machine_checks + ruff 双门 + error() 覆写四路径进程内实测与原生 argparse 逐字同构）零 blocker；machine_checks 1071 passed / 21 skipped RC=0 对拍基线 1067 净增 +4 零回归；ruff==0.14.5 零告警。

**后续防范**：argparse 双路径提示须显式实现（epilog 只覆盖 help）；CLI 用法示例单源化防 docstring 漂移。

**同类问题影响**：一切带 `--` 透传边界的编排器 CLI（子命令参数面与透传参数面分裂同族）。

<a id="I-088"></a>
## I-088：I-085 合并后冻帧 WARN 执法面收窄，beat 错位形态降 INFO 免追漏检

**表因**：两态收窄（6c9180f/PR #69 人工知情接受）后，「装置区全同、仅字幕带差」的 beat 错位形态（句子未被分镜覆盖/采样窗错位）降 INFO 免追——烧录字幕层+ChapterProgress 推进使相邻句帧几乎必有实差，两态版对该签名零信号（Context-Reviewer PR #69 合成 stuck-beat 实验留痕）。

**根因**：I-085 修误报（装置区有差→INFO）与 beat 错位检出在纯像素层需分带判别——两态化把两者混入同一「有实差」桶。运行时证据：门禁无法判定（方向级缺口）。

**定性**：门禁执法面缺口（方向级收窄的副作用）。

**处理方式**：冻帧判定三态：frame_diff 差异摘要新增 shape 键，freeze 层以 bbox.y0 ≥ h−band_px（SUBTITLE_BAND_PX SSOT 同口径）判「差异全落字幕带=装置区零差」→ 恢复 WARN「装置区冻结仅字幕推进——beat 错位嫌疑：查分镜覆盖/采样窗」；涉及装置区仍 INFO（I-085 不重刷——四集真实误报非字幕区 extrema 196–226 全 >0 亲历裁决，表因括注口径订正见 [I-085 复盘点](#I-085)）；全同仍 WARN；references/09 判据表三态同步；新测试 origin/main 必败钉住。落地 [PR #72](https://github.com/ThreeFish-AI/vibe-video/pull/72)：5f3f1de 实施 → 05a4139 台账登记 → bb033da 合并前上下文审阅订正轮（台账段落体归位 + I-085 复盘点订正 + PR 正文锚点订正 + ruff format 归位）。核验：作者 G0–G4a 全绿（T2，Verifier 终态 ready）；上下文审阅回执「可合并」（F1 正文锚点笔误已修、F2 交接块已落正文尾部）；主 Agent 合并前对抗复核（四维 finder × 逐 finding 三票反驳验证，3 确认项全处置，真实语料只读复跑章条系列 11 集 15 对指纹碰撞帧对 15/15 全 INFO、零命中新 WARN——I-085 误报族不重刷实证落账）；machine_checks 1078 passed / 21 skipped RC=0 对拍基线 1077 净增 +1 零回归；ruff==0.14.5 check/format 双门零告警。

**后续防范**：判据三态修改须同步 references/09；候选「beat 归属判别」在 --check 调用面不可行（两处 freeze_check=False、timeline 可选）；残余边界（无 ChapterProgress+纯静止装置+跨句采样→新 WARN）系保守取舍不影响退出码，随 PR 披露。盲评：内容维胜出双贡献/结构平局。

**同类问题影响**：任何静持装置+烧录字幕层管线的采样帧判别（片尾卡、loading 循环、无章节导航系列同族）。

<a id="I-089"></a>
## I-089：check_series 规则 5 死链判据补盲：裸相对链接（仅 .md）+ git 感知留盘假绿 WARN

**表因**：REL_LINK_RE 只认 `./`、`../` 前缀，无前缀裸相对链接（`](docs/...)`、`](series.json)`）整体漏检；rule_dead_links 以磁盘存在性判定，目标被忽略/未跟踪但留盘时作者本地 FAIL 0 假绿、净 clone 同链接即死链。宿主 #1220 分集两级化中被剥 `../` 的 287 条裸链接整体漏检、「死链 312→0」假绿过闸即两盲区叠加实证。

**根因**：规则 5 诞生于 video-package 类残留形态（天然带 `./ ../` 前缀），前缀正则是对当时唯一失败形态的编码（f418950 引入、d02992d 随迁）；磁盘存在性判定默认「工作树文件=入库文件」，无 git 跟踪态概念。

**定性**：skill 执法门判据盲区（门禁无法判定类）；宿主仓 negentropy #1220 迁移审计 fallout（宿主 I-246 审计 REF-9/LOST-7）。

**处理方式**：新增 BARE_LINK_RE（仅 .md、负向环视防双报、EXTERNAL_LINK_RE 后滤；.ts/.tsx 不放宽防调用形状误报）；匹配前剥围栏与行内 code span（附带修掉码面示例误报；剥除限单行——跨段落孤立反引号非 code span、其间真链接保守受检，评审二轮订正）；单次 git ls-files -z --cached 建跟踪集，目标存在但未跟踪/被忽略报 WARN「留盘假绿：净 clone 即死链」（不改退出码；不可判态四类跳过）；回归测试 ×8（4 条 BASE 必败 + 跨行吞链订正钉：BASE 与修前分支双必败）。落地 [PR #75](https://github.com/ThreeFish-AI/vibe-video/pull/75)：1068a71 实施 → b1c5e24 台账转写 → 合并前上下文审阅订正轮 → 合并前评审二轮（code span 剥除限单行 + 订正钉，本轮）。核验：合并前评审（finder + 逐 finding 对抗核验）分支 machine_checks 1086 passed / 21 skipped RC=0（较基线净 +8 = 回归钉全量）、预合 main 后合并态 1091 passed RC=0、ruff==0.14.5 check/format 双门零告警、5 条 BASE 必败钉实证（4 原钉 + 跨行订正钉）；时序约束已满足（宿主 negentropy PR #1226 于 2026-11-03 06:54 先行合并）。**合并时序硬约束：本 PR 须晚于宿主 negentropy PR #1226 合并，否则宿主工作区立即 287 条裸链接 FAIL。**

**后续防范**：链接死链判据的辖域（前缀形态×文件族）与存在性口径（磁盘 vs git 跟踪）变更时须对齐净 clone 语义；「本地留盘文件」不等于「读者可见文件」。

**同类问题影响**：一切以磁盘存在性判定「已交付」的门禁，对 gitignored/未跟踪目标都有同构假绿面。

<a id="I-090"></a>
## I-090：孤儿发现遇同名系列组目录不下钻：_orphan_dirs 与 verify_skeleton 判型先行

**表因**：check_series `_orphan_dirs` 与 verify_skeleton 孤儿发现先按 `p.name in seen_slugs/registered_slugs` 判重再 continue，未先判是否组目录——系列组目录与已登记 slug 同名（如组 `episodes/<组>/` 下恰有同名集 slug）时，整组被当作集目录跳过，其下未登记新集逃过规则 4 FAIL 与孤儿清单（合成 fixture：`episodes/ctx/ctx/`（slug=ctx 已登记）下 new-unreg 零报、对照 `episodes/infra/new-unreg2` 正常报出）。

**根因**：两处孤儿下探均由 649b877（I-081 / PR #65）引入，初衷是嵌套布局下组目录下探一层、组自身不点名；引入时「名字判重先于组目录判型」的判序留下缺口。非 I-081/I-082 已修缺陷的回退，属其引入代码的新缺口。

**定性**：skill 执法脚本自身缺陷（门禁无法判定类运行时证据）；宿主仓 negentropy #1220 分集两级化迁移的审计 fallout（宿主 I-246 审计 CFG missed#1）。

**处理方式**：判型先行——`is_dir` 后先按既有契约判据（`video/` 或 `script/` 直接在场）判是否集目录，集目录按名字豁免、非集目录一律下探；verify_skeleton 沿用既有 `_looks_like_episode`、check_series 沿用其内联判据（无第二判据源）。新增两条回归测试（缺陷版必败/修复版通过双态实证）。[PR #73](https://github.com/ThreeFish-AI/vibe-video/pull/73)。核验：合并前评审（finder + 逐 finding 对抗核验）machine_checks 1080 passed / 21 skipped RC=0（较 I-088 基线 1078 净 +2 = 新增回归钉）、ruff==0.14.5 零告警、两条回归钉 BASE 必败实证；唯一 finding 为与 PR #75 的 CHANGELOG/台账合并冲突预警（非缺陷，后合并方机械解冲突）。

**后续防范**：布局判型先于名字判重；新增布局形态时孤儿发现的判型契约（scaffold 必落 video/ 或 script/ 之一）须同步入测试。

**同类问题影响**：任何「按名字豁免目录」的扫描逻辑在名字空间与 slug 空间重叠时都会出现同类逃逸。

<a id="I-091"></a>
## I-091：source-archive 测试 glob 单层假绿：双档枚举 + 零归档显式 skip + 离线回归钉

**表因**：tests/test_source_map.py 的 source-archive glob 只匹配一层（`episodes/*/research/source-archive`），两级布局工作区命中 0 目录，test_every_source_archive_carries_upstream_license 与 test_source_archive_license_is_nonempty_text 空集通过（vacuous pass 假绿）；且该文件在 skill 仓自跑 machine_checks 环境整文件 env-gate skip，分支在声明门禁中零可执行差异。

**根因**：glob 诞生于平面布局时代（b89bc466，2026-09-21），d02992d（PR #16）随迁原样保留；I-081（649b877）引入两级布局支持时未同步本测试，I-082（PR #68）嵌套残余清扫漏网——其回执「第五处单层假设漏网=无」的漏网实证。

**定性**：skill 执法测试自身的门禁无法判定类缺陷；宿主仓 negentropy #1220 分集两级化迁移审计 fallout（宿主 I-246 审计 CFG missed#2）。

**处理方式**：双档枚举（`_ARCHIVE_GLOBS` 常量 + `_archives_or_skip()` 复用，同 check_series 双档风格；弃 `episodes/**` 防多级隐性执法面）；零归档改 SKIPPED 带理由（弃 fail-on-empty——references/01 §多章批量取证 4 明文零归档合法）；首轮 Verifier G3 ❌ 后补 env-gate 门外独立回归钉 tests/test_source_map_globs.py（双档全枚举双向钉 + 空集 skip 钉，machine_checks 计数恰 +2 passed）。连带红披露：修后真实两级工作区必然转红（宿主 26 归档中 25 缺 LICENSE），属作业对象缺陷按 references/01 §多章批量取证 4 补件转绿。PR #74。核验：合并前评审 machine_checks 1080 passed / 21 skipped RC=0（较基线净 +2 = 门外回归钉 ×2）、ruff==0.14.5 零告警、双钉 BASE 必败实证（单层 glob 漏嵌套档实锤）；评审订正：CHANGELOG 排版归位（Fixed 标题后空行恢复）与台账尾链补齐。

**后续防范**：测试的 glob 辖域须与其执法对象的布局契约同步；env-gate 门内的测试族补钉时须落门外独立文件，否则修复在声明门禁中不可观测。

**同类问题影响**：一切「按模块级 env-gate skip」的测试族，其修复若无门外回归钉都会复现「合并后零可执行差异、回退不可检出」形态。

<a id="I-092"></a>
## I-092：tts-store 键与集目录改名迁移指引缺位：改名后旧 take 孤立且注释过度承诺

**表因**：tts-store 以集目录叶名为键（scripts/tts.py `slug = root.name`），集目录改名/归组后新键零命中、旧 take 全部孤立，触发克隆声重合成（受人工闸）；`:409` 注释「库根整体搬迁零失效（mv 即迁移）」以偏概全，未覆盖集改名；两系列同叶名集共用同一 store 目录。

**根因**：store 键取叶名系初始设计（f418950，与 scaffold/deliver 的叶名身份约定一致），非缺陷；缺的是改名迁移指引与键语义成文——改名即换键无任何文档与恢复路径（宿主能力不符且无降级路径）。

**定性**：文档缺位类 T2；宿主仓 negentropy #1220 分集两级化迁移审计 fallout（宿主 I-246 审计 TRK-3，宿主曾以 13 个软链临时止血、ep1 57/57 命中）。

**处理方式**：references/07-tts-voice.md 新增「tts-store 键与集目录改名迁移」段（mv 改键 / 软链过渡兼容未拉取改名的旧 checkout / 迁移后 `--plan` 应回零待合成 / 同叶名共用属良性去重——digest 覆盖文本与全部合成参数）；tts.py:409 原句逐字保留 + 追加键语义与指针；回归测试钉失败形态与两条迁移路径。比选否决按 series.json slug 取键（存量集目录名≠slug、键面全变全失配）与 store 别名表（须改 vibe-tts 超界）。落地 [PR #76](https://github.com/ThreeFish-AI/vibe-video/pull/76)：71abd82 实施 → bd418d7 台账转写 → e490f18 CHANGELOG 回填。核验：合并前评审 machine_checks 1079 passed / 21 skipped RC=0（较基线净 +1 = 改名迁移回归钉）、ruff==0.14.5 零告警；评审订正：CHANGELOG 台账尾链补齐（Direct Hyperlinking 同批口径）。

**后续防范**：以叶名为键的存储，改名/归组迁移须有成文路径与零待合成对账判据；注释承诺「零失效」时须限定搬迁类型。

**同类问题影响**：一切以目录名/叶名寻址的缓存与版本库，在重命名后都有同构孤立面；软链过渡是兼容未同步 checkout 的通用止血式样。

<a id="I-093"></a>
## I-093：核心目标重审与可评测改进调研存证：阈值依据、实测基线、缺口映射与评测设计入仓

**表因**：（2026-11-25，用户点名）用户要求完整扫描本仓、重新审视 skill 的核心目标，对最新权威理论与行业实践做调研并沉淀入仓，据此做可评测的改进。盘点发现：规格里的阈值与口径散在各文件，依据有无、数值多少都要现查；④⑤ 两道质量门只有 LLM 自述；evals 只量过程合规；仓内没有一份把核心目标、规格依据、实测基线与评测设计放在一处的存证。

**根因**：此前没有做过一轮覆盖全仓的目标重审；评估类产出按 RSI.md 第四节自查项落 docs/research/ 并登记索引，缺位不是写错。

**定性**：非阻断改进 · T2（评估类，沿用 [RSI.md](../../RSI.md) 第四节所列 I-060 与 PR #50 两个先例）。

**处理方式**：PR：[#81](https://github.com/ThreeFish-AI/vibe-video/pull/81)（分支 `ThreeFish-AI/rsi-093-skill-core-goal-research`，squash 前的分支 commit 依次 9856526 → 2ef44d0）。新增[研究文档](../research/core-goal-and-evaluability.md)（十节，119 条 IEEE 引用）：核心目标重述与度量原则、理论与行业实践证据、现状盘点（门禁与执法分布、故障史、评测资产、仓外实测基线、阈值依据类型）、缺口映射、候选改进的分波计划与裁决记录、以客观端点为主的评测设计、不做与待信号、撤销条件；[知识索引](knowledge-map.md) 登记一行。文档只含聚合数，不含分集名、工作区名与本机路径；不改任何规格、脚本与评测文件。核验：Verifier G1 至 G4a 全过，machine_checks 1091 passed / 21 skipped；盲评回放 3 名判定员 2 名成立（content 6 胜 2 负 1 平，structure 2 胜 4 负 3 平；structure 合并计分净负，靠预登记的按判定员净额计不退步规则通过）。合并前上下文审阅：可合并（八镜头全查；追加 commit f8189a7、d1b0d46、728f470，订正研究文档 4 处与 CHANGELOG 1 处；回执见 PR 评论）。

**后续防范**：评估类产出只落聚合数与有出处的结论；引用实测基线时注明测量时点；新增或改动阈值前先查该文档的阈值依据类型表；Skill 工程文件不因调研文档改变行为，待信号项只在本条登记。

**同类问题影响**：同批口径订正（I-094 至 I-096）、执法指针回填（I-097）与评测量具的候选方案都以该文档为依据来源；该文档合并前其他分支不链接它。

**待信号与暂缓项**（RSI.md 第四节评估类自查项，只登记不立项；括号内为触发条件与预期落位，触发条件成立时走 RSI 立项）：① 改「这是 XXX」钩子句式（积累引子作答闭合率与启动率数据之后；[02](../../references/02-planning.md) 与 [03](../../references/03-narration.md)）；② 改写稿语速 254 与 280 字每分（新配音档位首轮实测后回写；[scripts/config.py](../../scripts/config.py) 的 `STYLE_CHARS_PER_MIN` 与 [07](../../references/07-tts-voice.md)）；③ 收紧或放宽术语密度与 beat 句数（真实语料分布出来之后；[03](../../references/03-narration.md) 与 [05](../../references/05-prose-refinement.md)）；④ 用检测器或中文标志词阈值做门（不评估；[05](../../references/05-prose-refinement.md) 不加此类门）；⑤ 给 ⑤ 加句长门（不评估；[scripts/check_script.py](../../scripts/check_script.py) 不加）；⑥ 改烧录字幕几何（字幕每秒字数与行长分布出来之后；工作区 frozen 模板的字幕组件）；⑦ 把 −14 LUFS 或任何平台值写成交付目标（取得平台官方口径之后；[10](../../references/10-final-render.md)）；⑧ 把 ITU-R BT.1359 的毫秒值当旁白音画同步硬门（词级时间戳可得之后；[导演手艺](../../references/DIRECTING-CRAFT.md)）；⑨ 引入 pixelmatch、FLIP、Playwright 视觉回归（不评估）；⑩ 改 frozen 运动层与 token（出现组合约定失真事故；不变量 3 与 4）；⑪ 拆分 [PIPELINE.md](../../references/PIPELINE.md) 与两份克隆手册（用会话转录量出读取量之后）；⑫ 改 SKILL.md description（只读 runner 入仓之后；[SKILL.md](../../SKILL.md) frontmatter 与 [evals](../../evals/README.md)）；⑬ 批量替换全仓中文破折号（新增文本零增量即可）；⑭ 机械门族（节奏、焦点位移、pacing；至少 2 集实际使用镜头语言标注；[scripts/qa_frames.py](../../scripts/qa_frames.py)）；⑮ SKILL.md 软余量闸与段落下沉（仓外读取量数据显示确有需要时；[tests/test_skill_spec.py](../../tests/test_skill_spec.py) 与 [SKILL.md](../../SKILL.md)）；⑯ 六处新门：响度、全句字错率、交付前三项检查、改动表机器校验、软余量闸、n-gram 重叠扫描（各自的基线出来之后；依次 [10](../../references/10-final-render.md)、[07](../../references/07-tts-voice.md)、[PIPELINE.md](../../references/PIPELINE.md) 的 deliver 段、[05](../../references/05-prose-refinement.md)、[tests/test_skill_spec.py](../../tests/test_skill_spec.py)、[scripts/check_script.py](../../scripts/check_script.py)）；⑰ 背景音乐与音效、信源间接提示注入、图形诚信（调研未覆盖，另行立项）。条件项（待基线与裁决后立项）：响度归一化与门、合规清单（维护者按主要发布平台定档并取得官方口径之后；[10](../../references/10-final-render.md)）；字幕时间轴机检、门输出稳定码（字幕时间轴基线出来之后；[scripts/qa_frames.py](../../scripts/qa_frames.py)）；deliver 前程序化检查（交付前三项检查的基线出来之后；[PIPELINE.md](../../references/PIPELINE.md) 的 deliver 段）；全句 ASR 忠实度复核（配音基线出来之后；[07](../../references/07-tts-voice.md)）；覆盖率口径并入 machine_checks（裁决后；[RSI.md](../../RSI.md) 第四节的命令）；只读 runner、配音听感评测资产（手工或仓外跑过两轮后三条并一个入仓；[evals](../../evals/README.md)）；同级规则优先级登记（裁决后；[05](../../references/05-prose-refinement.md)）。维护者未裁决、裁决前不动作的事项：「3 至 5 秒」在 [04](../../references/04-verification.md) 判据句与 SKILL.md 不变量句是否同改；Hook 选定口径（[04](../../references/04-verification.md) 与 [02](../../references/02-planning.md)）；克隆手册勘误块与进阶篇旧结论（[VOICE-CLONING.md](../../references/VOICE-CLONING.md) 与 [INDEXTTS-2.5-ADVANCED.md](../../references/INDEXTTS-2.5-ADVANCED.md)）；7 条假绿积压（对应测试文件）；是否引入 CI；台账与 CHANGELOG 瘦身（本文件与 [CHANGELOG](../../CHANGELOG.md)）。

<a id="I-094"></a>
## I-094：规格事实订正：经验规则、未实现能力与混排口径各归其位

**表因**：（2026-11-26，用户点名后的规格依据核对）8 处表述把经验规则、尚未实现的能力和不同口径的数字写成了事实或同一个量：02 与 04 的「前 3–5 秒决定完播率」「黄金 3–5 秒留存」；03 的 story 档「默认配音」与句均 1.9 秒；01 的归属语检查「可机械检查」；07 与 09 的两个语速口径混排；研究文档 opus5 的两个响度等价关系。

**根因**：写规格时没有区分有出处的结论与经验规则；03 的括注在 PR #29 把新集缺省引擎改成 edge 后没有同步；「可机械检查」是设计意图，实现里没有对应检查。

**定性**：非阻断改进 · T1（事实订正，带回归锚）。

**处理方式**：PR：[#78](https://github.com/ThreeFish-AI/vibe-video/pull/78)（分支 `ThreeFish-AI/rsi-094-spec-fact-corrections`，squash 前的分支 commit 依次 0a94a3f → 2b23917 → f8400fc → cc27ea7 → 0b3f0c4）。① [02](../../references/02-planning.md) 与 [04](../../references/04-verification.md) 把开篇秒数标为经验规则并写明实证边界（前 3 至 10 秒的留存没有可靠实证，平台官方留存口径只到前 30 秒；判据句不动）；② [03](../../references/03-narration.md) 的 story 档改述为克隆升档引擎的默认风格档，句均秒数改为公式加非排他指针；③ [01](../../references/01-source-extraction.md) 的归属语检查改述为「由验收抽查确认，见本文件七、验收」；④ [07](../../references/07-tts-voice.md) 与 [09](../../references/09-render-qa.md) 把含停顿的等效语速与纯语音速率分开命名，09 指向 07 完成门；⑤ [研究文档](../research/opus5-video-techniques.md) 的两个约等号标为未核实线索；⑥ [tests/test_skill_spec.py](../../tests/test_skill_spec.py) 新增回归锚钉住五处不回退。核验：Verifier 三轮后 G1 至 G4a 全过（首轮订正新加的两句一句没有出处、一句是排他指针，均已订正），machine_checks 1092 passed / 21 skipped。合并前上下文审阅：可合并（八镜头全查；追加 commit 8aedbc5、d0d5f86、436f92c，均为 CHANGELOG 与台账的登记文字订正；回执见 PR 评论）。

**后续防范**：订正类条目只写仓内有明文依据的现状，不顺手写启用条件，不写「只住某处」的排他指针；事实表述的依据类型（有实证、经验值、未核实）随数值同行标注。

**同类问题影响**：04:45、07:96 与研究文档 opus5:96 三条订正没有回归锚；docs/research/prose-refinement.md 第 84 行的同一句由 I-095（PR #79）订正；「3 至 5 秒」在 04 判据句与 SKILL.md 不变量句是否同改仍未裁决。

<a id="I-095"></a>
## I-095：成文规格的依据分层与事实表述订正

**表因**：（2026-11-26，用户点名后的规格依据核对）成文优化规格把经验值、英文从业者文章的结论和单一实验的结论写成了普遍事实：句长 8–35 字没有依据标注；「广播写作规范高度一致」所引为英文从业者文章；「讲得清楚流畅的科普视频反而没有学习增益」超出原文献的实验条件；story 档「新集终声档默认」与现行两档生命周期不符；13 CPS 的屏幕阅读速度常数没有标校准状态；研究文档的检查表计数停在 Z1–Z13。

**根因**：依据列只放文献编号，不区分来源性质；两处 story 档括注在 PR #33 与 #37 把 edge 定为全程缺省引擎后没有同步；Z14 由 PR #31 增补时计数指针没有跟着改。

**定性**：非阻断改进 · T1（事实订正与依据标注，带回归锚）。

**处理方式**：PR：[#79](https://github.com/ThreeFish-AI/vibe-video/pull/79)（分支 `ThreeFish-AI/rsi-095-evidence-tier-labeling`，squash 前的分支 commit 依次 0c940d0 → c04ffcb → 17a1bbb）。① [05](../../references/05-prose-refinement.md) 新增「依据按来源性质分层」一段，句长标为经验值并指向字幕单行宽度门，「研究表明」一句收窄为该文实验条件下的结论，story 档两处括注随现行规格同步；② [导演手艺](../../references/DIRECTING-CRAFT.md) 的 13 CPS 标为未校准的屏幕阅读速度估值，并区分屏幕阅读速度、字幕阅读速度与口播语速；③ [研究文档](../research/prose-refinement.md) 的计数指针改 Z1–Z14，陈旧的 story 档表述同步；④ 新增 [tests/test_prose_refinement_spec.py](../../tests/test_prose_refinement_spec.py) 钉住五处事实订正与分层段。核验：Verifier G1 至 G4a 全过，machine_checks 1092 passed / 21 skipped。合并前上下文审阅：可合并（两轮：第 1 轮追加 commit 1cb4b60、b4667e7、acef1e3，修复横跨 3 个文件触发第 2 轮新实例窄审，第 2 轮无追加；回执见 PR 评论）。

**后续防范**：一个规格文件引用多种性质的来源时，集中写明每类来源是什么、能支撑什么；引用的实验结论按原文献的实验条件收窄；数值常数标校准状态。

**同类问题影响**：仓内其余 story 档表述已复核。[03](../../references/03-narration.md) 第 83 行的「story 档（默认配音）」是同源残留，由 I-094（PR [#78](https://github.com/ThreeFish-AI/vibe-video/pull/78)）订正为同一口径，本条的回归锚只守 05、03 那处靠 I-094 自己的锚；[scripts/tts_sample.py](../../scripts/tts_sample.py) 第 13 行的用法注释写「story＝新集终声档默认」，说的是终声档（克隆升档引擎）的默认风格，与订正后的口径一致，不属残留。

<a id="I-096"></a>
## I-096：音画落点口径拆成三个量：「画面先行 0–0.5s」不再与 BT.1359 毫秒阈并写

**表因**：（2026-11-26，用户点名后的规格依据核对）音画落点规则把三个量级不同的量写在一处：「画面先行 0–0.5s 最稳」与 ITU-R BT.1359 的 +45 与 −125 ms 毫秒阈并列，并把 0–0.5 s 归到 BT.1359 名下；规格 06 与研究文档各有一处同源复述。

**根因**：PR #41 融入导演手艺知识库时，把画面提前量的经验值与唇音同步实验的可察觉限写进了同一句；毫秒阈出自唇动实验，0–0.5 s 是经验值，两者量级差一个数量级。

**定性**：非阻断改进 · T1（表述拆分，带回归锚）。

**处理方式**：PR：[#80](https://github.com/ThreeFish-AI/vibe-video/pull/80)（分支 `ThreeFish-AI/rsi-096-av-landing-criteria-split`，squash 前的分支 commit 依次 9e3945d → f06484d）。① [导演手艺 §5.1](../../references/DIRECTING-CRAFT.md) 把一句拆成启动提前量、落定同步带、剧透带三条，毫秒阈标为只作类比、不是本仓数值门，判据数值与原则不动；② 导演手艺的节奏行改为指向 §5.1 的指针，[06](../../references/06-storyboard.md) 的复述删去混写串、保留判据数值与指针；③ [研究文档](../research/directing-craft.md) 的落位映射表同步；④ [tests/test_directing_craft.py](../../tests/test_directing_craft.py) 扩充回归锚。核验：Verifier 取 BT.1359-1 原文核实原句互斥，G1 至 G4a 全过，machine_checks 1092 passed / 21 skipped。合并前上下文审阅：可合并（八镜头全查；追加 commit 870c753、31cc60a，均为 CHANGELOG 与台账的登记文字订正；回执见 PR 评论）。

**后续防范**：一句话里出现量级不同的两个数时拆条，并写明各自的来源与适用对象；实验阈值只作类比时写明对象（唇动实验不等同旁白音画同步）。

**同类问题影响**：落定同步带只写「到位偏差以帧计」，没有帧数容差；要立可核对的帧容差须另立条目。

<a id="I-097"></a>
## I-097：RSI.md 不变量索引回填执法测试指针并补统一分级指针

**表因**：（2026-11-26，用户点名后的规格依据核对）RSI.md 第九节不变量清单是 G3 勾验面，16 条里只有 6 条标了执法测试，其余要靠维护者逐条去 tests/ 里找；第二节对 T1 至 T3 分级只有旁提，没有指向分级表的指针。

**根因**：「执法：」标记是测试落地时逐条追加的，最初清单里的 8 条在测试后来落地时没有回填索引；分级表与 G2 盲评回放定义住统一协议，仓内没有指针。

**定性**：触碰不变量清单本体（只追加指针、判由不动）· T3 制度变更，仅 Draft PR。

**处理方式**：PR：[#82](https://github.com/ThreeFish-AI/vibe-video/pull/82)（分支 `ThreeFish-AI/rsi-097-rsi-invariant-enforcement-pointers`，squash 前的分支 commit 依次 4f5b1f1 实施、1adf1c5 按维护者裁决撤下第 5 条指针）。① [RSI.md](../../RSI.md) 第九节第 3、4、6、7、9、12、14 条句末追加能解析到在位测试的「执法：」指针，第 2、5、13 条保持原样；② 第二节补统一协议分级表与 G2 盲评回放定义的指针。核验：Verifier G1 至 G4a 全过，machine_checks 1091 passed / 21 skipped。盲评回放 3 名判定员、4 个场景：content 维 11 平 1 负，新版 0 胜，落死区；预登记软指标（作答里给出可核对测试名的不变量条数）旧版 16、新版 23（按回填 8 条时的文本测得，撤下第 5 条指针后未重跑）；按死区豁免申报，2026-11-27 经维护者裁决确认。合并前上下文审阅：第 1 轮「需人工裁决」（第 5 条的执法指针不钉判由），维护者裁决后以追加 commit 1adf1c5 落实；第 2 轮窄幅复审结论「可合并」（追加 commit 2f4504b、873b02e，均为台账登记文字订正；回执见 PR 评论）。

**后续防范**：补测试时同步回填索引指针；指针只放能解析到在位测试的文件与测试名，不断言「无执法」（会随补测试过期）；索引补全型改动的收益用客观指标量，成对盲判对它不敏感。

**同类问题影响**：第 3、6、14 条的指针只钉该条判由的一部分（第 14 条只钉 pyproject 无 `[project]`）；第 5 条的两个候选测试都不钉这条判由（`test_load_constants_missing_exits` 只钉缺少 timing.json 时退出，`test_golden_frames` 用测试内联的常数钉公式同构），且 [scripts/tts.py](../../scripts/tts.py) 第 639、1429 行在 Python 侧内联了 0.32 回退值，[tests/test_tts_blocks.py](../../tests/test_tts_blocks.py) 有一处存量断言（无 timing.json 时回退默认值）与第 5 条的字面有张力；维护者 2026-11-27 裁决第 5 条暂不挂指针，扫描测试另立条目。

<a id="I-098"></a>
## I-098：④⑤ 质量门的评测量具：记分口径、Fixture、schema 与预登记模板

**表因**：（2026-11-25，用户要求以业内认可的方式评估改进效果；2026-12-01 维护者点名继续）evals/ 只量过程合规：output eval 三条、trigger eval 一组。④ 真实性与易懂性校验、⑤ 成文优化两道质量门没有可复跑的量具：没有带答案键的合成稿，没有「什么算检出、什么算误报」的记分口径，没有预登记模板与结果格式。改规格后只能靠自述判断有没有变好，两次评测的结果也无法汇总比较。I-093（PR #81）把评测设计写进了研究文档第七节并列出落地物，执行细则与资产一直没有落地。

**根因**：evals/ 由 d02992d（PR #16）建立，初衷是量 skill 带来的产出增益与 description 的触发准确率；量具缺位不是写错，是当时没有把「质量门能不能量」当成一条要求。第一轮量具（2026-11-25）把评测协议写成了与研究文档第七节重复的全文：当时研究文档还在途，规格明令禁止链接它；两轮盲评都没有通过，只有一个场景有区分度。

**定性**：非阻断改进 · T2（评估类，零代码：只改 Markdown、JSON 与 TXT，不改规格、脚本与测试）。2026-11-26 与 11-27 两轮盲评未通过，按统一协议 §9 待议；2026-12-01 再启后量具收窄为执行细则加指针，第三轮盲评通过。

**处理方式**：PR：[#92](https://github.com/ThreeFish-AI/vibe-video/pull/92)（分支 `ThreeFish-AI/rsi-098-eval-instrument-kit`，squash 前的分支 commit 依次 acac0ee 第一轮量具 → c791fdc 合入 main → 9d3cf39 收窄与补缺 → bf89523 台账与 CHANGELOG 转写 → b4fe5c2 台账 commit 列表补齐转写提交 → 45f7d02 S0 冻结记录一格事实订正 → d7550f1 台账索引行翻转已完成并回填审阅结论）。① [evals/README.md](../../evals/README.md) 新增「植入缺陷评测（④⑤ 量具）」一节，是 ④⑤ 跑法与记分口径的事实源：校验子代理 fresh context、只读规格与稿件、不知有植入，答案键只交记分员；④ 按 A 报告的判级与 B 报告的点名理由分检出、部分检出、漏检，干净句被标记的逐条裁定为误报或素材瑕疵；⑤ 报病灶清除率、事实冻结、改动表合规、计划外改动与误改率；每轮报评审员可靠性四项。② 新增 [PROTOCOL.md](../../evals/PROTOCOL.md)，研究文档第七节的执行细则，只写怎么做：指针表、对照与运行、Fixture 的位置与现状、植入稿的写法与缺陷类型词表、记分卡与量具自检清单。③ 新增 ④ 的合成稿 V1（容易档）与 V2（困难档），各含答案键与[出处声明](../../evals/fixtures/verification/PROVENANCE.md)；新增 ⑤ 的带病灶初稿 D1、D2 与干净对照稿 C1，含病灶 ledger 与[出处声明](../../evals/fixtures/prose/PROVENANCE.md)；全部是虚构素材。④ 新增三份 JSON Schema：④ 校验报告、⑤ 改动表、[评测结果记录](../../evals/schemas/eval-result.schema.json)。⑤ 新增[评分表与人工操作步骤](../../evals/rubrics/README.md)、[预登记模板](../../evals/prereg/PREREG-TEMPLATE.md)与参照臂冻结记录、[人工成本记录模板](../../evals/MANUAL-COST-LOG.md)。⑥ [trigger-evals.json](../../evals/trigger-evals.json) 由 24 条补到 30 条，每条带 `category`。⑦ [知识索引](knowledge-map.md) 登记六行。收益按盲评回放证明（第三轮，取文 9d3cf39，5 个场景，两臂都持有研究文档、只有新版持有量具）：3/3 席 content 净胜且 structure 不退步，content 均值 3.98 到 4.62；参考要点命中中位数在 ④ 记分、⑤ 记分、评审员可靠性、写预登记四个场景上旧 2、3、3、3，新 4、4、4、4；无关的例行校验场景上有一席新版 content 低 1 分，未到预登记的不通过线；编造 0 处。预登记的主指标跨执行者一致性读数不成立：新版在 ⑤ 记分场景上三份作答算出不同的数，量具记分节有四处计数口径没写死，所以本条不主张「不同执行者算出的主指标一致」，只主张持有量具的执行者把主指标字段全部报出（旧 36/48、新 48/48），并在写死口径的字段上数值一致。核验：第二轮 Verifier G1 至 G4a 全过（不看参考要点、只拿 README 记分节与预登记模板重推五个场景的参考要点，结论无错；席位矩阵与客观读数逐格复算一致）；machine_checks 两侧 1105 passed / 21 skipped；本条不新增测试。

**后续防范**：评测的设计与理由只住研究文档，执行细则只写怎么做并用带锚点的指针引用，不在仓内出现第二套门禁级参数；记分节给每个指标写明计数单位与缺项怎么计（没有规则编号的行、ledger 之外的改动）；预登记的客观读数要事先写成可机械判定的形式；盲评结束后不回改被评文本，评出来的缺口另记条目；答案键在首次用来出数之前先做独立裁定。

**同类问题影响**：区分度来自题面对口：参考要点取自量具自己的记分口径与预登记模板，盲评量的是持有量具的执行者能否按统一口径记分并写全预登记，不说明量具口径优于执行者自定的口径，也不涉及成片质量；两臂并不盲，旧版也不是空白对照（它持有研究文档第七节，在三个场景上命中 3 条要点）；软指标旧版 16 高于预登记上限 12，未落死区、不用于豁免；量具记分节四处计数口径没写死（改动表里没有规则编号的行、计划外改动的单位、每百句误报的合并方式、人判抽样「条」的单位），PROTOCOL.md 还留有参数级的复述（Fixture 表 F5 一格与研究文档 7.4 不一致），另登记待议；答案键的独立裁定尚未做。

补充（合并前，2026-12-01）：第二轮 Verifier G1 至 G4a 全 ✅，判定自足性双遍收敛；它不看参考要点、只拿 README 记分节与预登记模板重推五个场景的参考要点，结论无错，席位矩阵、均值与客观读数逐格复算一致，护栏按预登记线与协议的席位多数规则两种判法都未触发。第三轮盲评预登记的主指标跨执行者一致性读数不成立（新版 5/18、9/18、2/12，要求每场景不低于 5/6；旧版合计 7/48），读数的比较规则有缺陷，量具也有四处计数口径没写死，已另记 RSI-I-115，PR 只主张字段全部报出与写死口径的字段一致；软指标旧 16 高于预登记上限 12，未落死区，不用于豁免。合并前上下文审阅「可合并」（F×5：修×1，留痕×4）：追加 commit 45f7d02，只改 evals/prereg/S0-FREEZE.md「含义」行一格，「量具落地前」改为「量具动工前（2026-11-25）」，因为合并后 a7debf9 之后 main 已有 14 个提交；PROTOCOL.md 残留的参数级复述与规则句缺少条件和坑位（F2、F3）并入 RSI-I-115，研究文档 4.3 盘点表的 trigger-evals 条数过期（F4）并入 RSI-I-114，PR 正文的文件数是写作时点的值（F5）留痕。这个文件在盲评新版臂持有的文件里，30 份作答里引用它的 6 处都不涉及被改的措辞，盲评结论不受影响，PR 正文局限 ⑫ 与补记已如实披露。Context-Reviewer 子代理在发评论前遇 API 400 失败，回执与 commit 已落盘，评论由主 Agent 补发。合并前干净副本 machine_checks 1105 passed / 21 skipped。

<a id="I-099"></a>
## I-099：RSI.md 执法指针里的测试名加存在性护栏

**表因**：（2026-11-27，PR #82 合并前上下文审阅的发现）RSI.md 第九节不变量清单的「执法：」段用反引号点名执法测试，但没有测试检查这些名字是否存在：把被点名的测试改名或删除后，全量套件照样全绿，索引会静默失效。现值 13 段、18 个名字（17 个测试函数名、1 个测试文件名），在 main 上全部存在。

**根因**：[tests/test_docs_paths.py](../../tests/test_docs_paths.py) 的 test_relative_links_resolve 只校验 `](tests/*.py)` 这类文件链接，从未覆盖反引号里的测试名；I-097（PR #82）回填执法指针后，测试名成了索引事实，但没有配套护栏。不是回退。

**定性**：新增执法面（只改测试文件）· T2 判据增补。

**处理方式**：PR：[#85](https://github.com/ThreeFish-AI/vibe-video/pull/85)（分支 `ThreeFish-AI/rsi-099-enforcement-name-guard`，squash 前的分支 commit 依次 27a78ca → 0d775c3 → 40ce95c）。[tests/test_docs_paths.py](../../tests/test_docs_paths.py) 新增「判据 3d」test_rsi_enforcement_pointers_resolve：以 RSI.md 第九节为界解析「执法：」段，测试函数名须在 tests/ 下有同名的模块级或类内 def（嵌套 def 不算），段内带文件链接时只在所链文件里找，反引号里的测试文件名须存在；`__module__` 与他仓路径式指名按设计跳过；解析出零个名字时直接红。收益按变异检出率证明：测试名失效类新测试检出分支 8/8、main 0/8，6 个应绿对照全绿（测试文件改名一类由原有文件链接护栏抓到，已披露）；Verifier 自设 12 个变异体与探针与其预期一致。核验：Verifier G1 至 G4a 全过，machine_checks 1098 passed / 21 skipped，ruff 0.14.5 通过。

**后续防范**：改名、删除或移动被 RSI.md 点名的测试时，同步改第九节的执法段；执法段写在一行内、用全角括号收尾、名字用反引号。

**同类问题影响**：辖域局限（RSI.md 现值零命中）：书名号或半角括号写法、段内嵌套全角括号之后的名字、折行的执法段不在检查面内；被点名测试移进非 Test 前缀的类时本测试仍计为存在；包在 if 块里时会误红。第九节第 5 条的执法指针在本条合并后可以挂上（指向 I-100 的扫描测试），由新测试守住。

补充（合并前，2026-11-29）：合并前上下文审阅「可合并」，追加 commit 40ce95c（CHANGELOG 的检出率口径补注测试文件改名一类由原有文件链接护栏抓到，与本块和 PR 正文对齐）；修复只触碰 1 个文件，不需要第 2 轮复审。审阅另提示一处辖域局限：段内文件链接写成带行号锚点或 `./` 前缀时匹配不到，会退回在全部 tests/ 里找（现值零命中），已补进 PR 正文的已知局限。修复后 machine_checks 1098 passed / 21 skipped，ruff 0.14.5 通过。

<a id="I-100"></a>
## I-100：新增时序常数内联扫描测试，钉住第九节第 5 条

**表因**：（2026-11-27，PR #82 合并前上下文审阅的发现）RSI.md 第九节第 5 条写明不得在任何一侧内联时序常数，但没有测试直接钉它：[tests/test_timeline.py](../../tests/test_timeline.py) 的两条 load_constants 测试只钉缺少 timing.json 或缺键时退出，test_golden_frames 用测试里内联的常数钉公式同构。在 8 个时间轴相关脚本里新增一个等于模板默认值的 float 字面量，全量套件照样全绿。

**根因**：判由句出自 e199079（PR #8），成文时没有配套测试。[scripts/tts.py](../../scripts/tts.py) 的两处 0.32 回退值出自 PR #17（I-011），受 paths.py 的导入边界所迫；维护者裁决第 5 条暂不在 PR #82 里挂执法指针，另立本条目补一个真正的扫描测试。

**定性**：给只有判由的不变量补执法面（只新增测试文件）· T3 制度变更，仅 Draft PR。

**处理方式**：PR：[#83](https://github.com/ThreeFish-AI/vibe-video/pull/83)（分支 `ThreeFish-AI/rsi-100-timing-constants-scan`，squash 前的分支 commit 依次 bc99f84 → 047803d → 136f569 → 249362a → 30956ca → eefea76 → 85915bd）。新增 [tests/test_timing_constants_scan.py](../../tests/test_timing_constants_scan.py)，三条测试：8 个时间轴相关脚本里不得有等于模板默认值的 float 字面量（容许清单钉住现存 4 处，增减都红）；模板键集、REQUIRED_KEYS、timing.ts 消费的键三处相等且夹具与模板逐字节相同；容许清单里的镜像值等于模板当前默认值。核验：Verifier G1 至 G4a 全过，machine_checks 1097 passed / 21 skipped。盲评回放两轮（场景相同，每轮 4 个场景）：第一轮每臂每场景 1 份作答，护栏场景上不通过；维护者裁决复评一次，第二轮每臂每场景 3 份作答、按中位数比较，通过（3 个判定席里 2 席成立）。盲评的已知局限：客观端点两臂全部满分，量不出差别，新版的优势只体现在判定员对「机械核对是否落到仓内现有测试」的评价上；三个相关场景里新版作答都引用了新增的测试文件，判定员可以据此认出是哪一臂，只有无关场景 S4 的判定是盲的；第二轮的取样与聚合规则是在看到第一轮结果之后、经维护者授权复评时定下的，四个场景文本与第一轮逐字相同。变异基准（事后补的机械证据，不是预登记端点）：50 个变异体与事先预期逐条一致，名单内 float 字面量违规 16 个全红、接线与回退值漂移 10 个全红；基线 origin/main 全量套件对这两类的检出分别是 0/16 与 0/7，接线类另 3 个基线已由既有测试抓到。

**后续防范**：新增时序常数一律经 timeline.load_constants 读取，容许清单只收与时序无关的巧合和已在案的现存回退值；模板默认值改了，容许清单里的数值与 scripts/tts.py 的回退值要一起改；数值相等的巧合会红，核实后登记清单。

**同类问题影响**：本测试不覆盖的漏报面：int 字面量（模板里是 int 的只有 fps 的 30）、注释与字符串里的数值、以表达式给出的数值、TS 侧与分集场景代码、扫描名单之外的脚本（新增的时间轴相关脚本要手动加进 `SCANNED_SCRIPTS`）。scripts/tts.py 两处 0.32 回退值登记为现存例外，行为没改。tests/test_timeline.py 的常数字典 C 手抄模板默认值且无测试绑定，另立条目处理。

补充（合并前，2026-11-28）：两轮修复对测试文件只动了 docstring 与容许清单的理由字符串，抹平后三版的 AST 相同，断言与扫描逻辑未动；同一套 50 个变异体在终版尖端 85915bd 上复跑结果逐条相同。盲评没有按终版文本重跑。合并前上下文审阅：第 1 轮「可合并」，追加 commit 249362a、30956ca、eefea76（测试 docstring 与容许清单理由的事实订正、台账口径对齐、CHANGELOG 去掉重复的 PR 链接）；修复横跨 3 个文件，第 2 轮窄幅复审结论「可合并」（追加 commit 85915bd，给 docstring 补衍生帧数的取整口径；回执见 PR 评论）。

<a id="I-101"></a>
## I-101：「落定同步带」补可核对的达标带口径与字数比例定锚

**表因**：（2026-11-27，PR #80 合并前上下文审阅的发现；2026-11-29 维护者点名继续）导演手艺 §5.1 的「落定同步带」只写「到位偏差以帧计」，没有口径也没有数值，判不了达标与否，§六 却把它列在「帧上可核对」下；同节「启动提前量」写「关键词音前 4–6 帧启动、词音落下时到位」，两句对多数动画时长对不上。仓外实测（2026-11-29 至 11-30，三集成片，65 个分镜声明的落点，36 个进主统计）：现行做法是动画跟着关键词起音启动（中位晚 4 帧）、关键词说完时到位（中位晚 2 帧），提前量落在 4 至 6 帧的是 0%。

**根因**：I-096（PR #80）拆出三个量时判据数值不动，一直没有数值是因为没人量过真实分布；制片时也拿不到词级时间，场景代码里的词落位锚点一律是「句首 + round(句长 × 比例)」，实测手取的比例中位偏 9.5 帧、P90 31 帧。

**定性**：非阻断改进 · T2（给判据补口径与做法，带回归锚与实测基线）。达标带取「关键词发声区间」是实测后的推荐方案，维护者 2026-11-30 确认；实测前预登记的结论规则原结论是不设数值。

**处理方式**：PR：[#88](https://github.com/ThreeFish-AI/vibe-video/pull/88)（分支 `ThreeFish-AI/rsi-101-land-sync-band`，squash 前的分支 commit 依次 134d44c → 7ff9f3c → 0300366 → 888ddf9 → 39ca88c → 26a3084 → c5b83cb → 41a1b0c → a0013c5）。① [导演手艺 §5.1](../../references/DIRECTING-CRAFT.md)「落定同步带」补口径（到位偏差 = 元素到位帧 − 关键词起音帧）与达标带（关键词起音前 3 帧至结束后 6 帧，30 fps），写明是抽帧加听感核对的判据、不是机器门；「启动提前量」改成与达标带一致的说法，提前量约等于动画时长减半个关键词时长；新增「定锚」一条，拿不到实测词窗、只有句级时间时按句内字数比例估（句首与句长取人声的起点与时长，误差中位 2 帧、P90 9 帧）；§六 节奏行追加一句核对办法。② [06](../../references/06-storyboard.md) 的成对复述同步。③ [研究文档](../research/directing-craft.md) 新增「落定同步带基线」一节，只有汇总数。④ [tests/test_directing_craft.py](../../tests/test_directing_craft.py) 新增两条行锚。核验：Verifier 第二轮 G1 至 G4a 全过（第一轮 G2 不过，原因是 06 的复述没同步）；machine_checks 1100 passed / 21 skipped。盲评回放 4 个场景、3 个判定席：3/3 席 content 净胜且 structure 不退步，content 均值 3.22→5.00，structure 4.31→4.97，护栏场景持平；新版 content 触顶，量到的是持有新文本的执行者能按新判据作答。

**后续防范**：判据里写「以某单位计」时同时给口径与可核对的数值；数值容差窄于判读分辨率时不设；一句里出现两个互相依赖的量（提前量与到位时刻）时按实测检查能否同时成立；给判据补口径时白名单带上它的成对复述处。

**同类问题影响**：制片时从哪里拿到人声起点与人声时长，规格没有写（TTS manifest 只给配音片段的量，要按静音检测去掉首尾静音）；盲评里「定锚」那一条量不出收益（只读旧版文本的作答者同样会按字数比例估）；研究文档「结论 ①」复述了达标带定义；建模手册 M-005（试行）的「非」句没有给「只有句级时间」留例外，走建模经验分支通道，本条未改；样本三集同源、配音未提速。

补充（合并前，2026-11-30）：合并前上下文审阅「可合并」，追加 commit c5b83cb（「定锚」行锚的钉子由泛词「人声」收紧为「人声的起点」「人声时长」，反证两组各自只红这一条）；修复只触碰回归测试文件，不需要第 2 轮复审。41a1b0c 合入 origin/main（I-102，PR #87），台账索引行与详情块按 ID 升序并存。本提交另在研究文档 §4.1 的两处正文写明判读分辨率的来历（到位帧盲读与检测器的中位差是 3.5 帧，按整帧记 4 帧），数字不变。导演手艺、06 与回归测试未动。合并后 machine_checks 1101 passed / 21 skipped。

<a id="I-102"></a>
## I-102：研究文档 13 CPS 来源口径与规格统一

**表因**：（2026-11-27，PR #79 合并前上下文审阅的发现；2026-11-29 维护者点名继续）研究文档「已知局限」把 read-time 公式的三个常数并列写成「来自文献」，但它的 References 里没有一条支撑 13 CPS；规格里 I-095 写的是 13 CPS「未校准、暂无核实来源」并链接回这一行，两处说法矛盾。

**根因**：研究文档那句由 83d0ce1（PR #41）引入，当时给三个常数统一标注局限，没有给 13 CPS 附文献；898faeb（PR #79，I-095）只订正了规格一侧，没有同步研究文档。两处成文时间不同，后一次订正漏了一侧。

**定性**：非阻断改进 · T1（事实订正，带回归锚）。

**处理方式**：PR：[#87](https://github.com/ThreeFish-AI/vibe-video/pull/87)（分支 `ThreeFish-AI/rsi-102-cps-source-unify`，squash 前的分支 commit 依次 83215a2 → becda6f → ec2ce80 → 19dd88a → 0764379 → 639e507 → becf005）。[研究文档](../research/directing-craft.md) 第 96 行「已知局限」②：1.5s 基线与 0.8–1.2s/元素保留「来自文献」与 [3]，13 CPS 改记「来源未核实」并收窄为屏幕文字的通用阅读速度估值；「三者均未经本仓校准，仅作人工判据参考」不变；规格不动。出处核查没有找到能核对的一手出处：平台字幕规范按字符/秒给的是字幕阅读速度上限，与屏幕文字阅读速度不是同一个量，不采信；阅读速率综述给的是词每分钟。[tests/test_prose_refinement_spec.py](../../tests/test_prose_refinement_spec.py) 新增行锚 test_read_time_constants_cps_source_unverified。核验：Verifier G1 至 G4a 全过（首轮 G3 不过，补行锚后解决），machine_checks 1099 passed / 21 skipped。

**后续防范**：事实订正两侧都有复述时（规格与研究文档），一次订正要同步全部复述处；数值常数的出处标注不得与有出处的常数并列笼统写成「来自文献」。

**同类问题影响**：测试的规格侧断言钉了「暂无核实来源」这个措辞，日后找到一手出处改写规格时需同步改测试；规格写「屏幕阅读速度的估值」、研究文档写「屏幕文字的通用阅读速度估值」，口径一致、措辞略异，本条未统一。

补充（合并前，2026-11-30）：合并前上下文审阅「可合并」，追加 commit 639e507（CHANGELOG 与本块「处理方式」里平台字幕规范的数字口径：13 字符/秒只是 Netflix 部分语种指南的儿童节目上限，英文美国现行指南是成人 20、儿童 17，两处改成不带具体数值的口径）；修复只触碰 2 个登记类文件，不需要第 2 轮复审。研究文档与回归测试未动。修复后 machine_checks 1099 passed / 21 skipped。

<a id="I-104"></a>
## I-104：两份手抄时序常数字典与夹具绑定，补上小于取整余量的漂移漏报

**表因**：（2026-11-28，I-100 盲评顺带发现，I-100 的台账点名为另立条目；2026-11-30 维护者裁决后重做）tests/test_timeline.py 与 tests/test_captions.py 各有一份手抄的常数字典 C（fps 30、sentenceGapSec 0.32、sceneGapSec 0.9、leadInSec 0.6、tailSec 2.0），是黄金帧号与黄金字幕时间戳的计算输入，没有测试把它们与模板或夹具绑定。C 自身的小误写全量漏报；模板默认值的小漂移，对 sceneGapSec 这类在 scripts/ 里没有同值字面量的键同样漏报（帧号按取整计算，取整后帧号不变）。

**根因**：两份字典都出自 f418950（流水线机制抽取时期），随 d02992d 迁入 tests/，初衷是用显式常量手推黄金值。tests/helpers.py 的 timing_constants() 由 d74a389（PR #38）引入，把各测试里写 timing.json 的常数收敛到一处；C 是计算输入而不是写文件用的常数，当时没有接入。I-100 的辖域裁决定下 tests/ 不进时序常数扫描，这两份字典一直在所有执法面之外。

**定性**：新增执法面（只改测试文件）· T2 判据增补。第一轮（2026-11-29）因预登记变异体全是大幅改值、全量口径下基线 7/7 对分支 7/7 而收益不足；维护者 2026-11-30 裁决诊断质量收益不计入变异检出率通道、协议不动，按真检出增量重做。

**处理方式**：PR：[#91](https://github.com/ThreeFish-AI/vibe-video/pull/91)（分支 `ThreeFish-AI/rsi-104-timeline-constants-binding`，squash 前的分支 commit 依次 65d2eec → fc2108f → bcd66ba → ccdda1a → 06316a6 → 5bf0e2f → 9e63dad）。[tests/test_captions.py](../../tests/test_captions.py) 新增 test_constants_match_timing_fixture，断言 C 的每个键等于 helpers.timing_constants() 的同名值，失败信息点名漂移的键与两边的值；[tests/test_timeline.py](../../tests/test_timeline.py) 的同名用例是第一轮的提交，docstring 补一行限定。两份字典保留字面量，黄金值的手推依据留在各自文件里；不动夹具、模板、scripts/ 与运行行为。收益按变异检出率证明（全量口径；预登记后运行，22 个变异体两侧共 44 次全量）：C 自身的小误写 4 个，基线 0/4、分支 4/4；模板与夹具小于取整余量的漂移 6 个，基线 3/6、分支 6/6；只算基线真漏报的 7 个，两侧 0/7 对 7/7；第一轮的 7 个大幅改值变异体单列保留，两侧 7/7，不计收益；应绿对照 5 个，4 个两侧全绿，另 1 个因出题漏抄而无效、两侧同红但绑定测试不红。核验：第二轮 Verifier G1 至 G4a 全过，G2 附条件；machine_checks 基线 1103 passed / 21 skipped，分支 1105 passed / 21 skipped；Verifier 自设 11 个变异体对拍一致。

**后续防范**：手抄的时序常数若作为计算输入，须有一条测试把它与单一事实源绑定；出变异检测出的题前，先把基线里所有依赖这组值的路径列全（帧号取整、扫描测试的容许清单、回退值镜像、原始浮点比较），再按每个键的真实漏报面出题；预登记写「收益不成立」的触发条件时要与检出率判据对齐，免得两处按字面互相矛盾；改写旧变异体时逐处核对编辑清单。

**同类问题影响**：真正的漏报面比预登记窄：模板漂移只有 sceneGapSec 一类键是基线全量漏报的，sentenceGapSec、tailSec、leadInSec 的模板漂移基线本就变红，本条只多出点名，属诊断质量，不计收益；「小于半帧」是概括说法，精确界是该键的取整余量（sceneGapSec 向上 +0.014 已让帧号翻转）；绑定测试只遍历 C 的键，删除一个键不被覆盖；预登记对照 N02 因出题漏抄 timing.ts 而无效，按预登记如实报告不重跑，Verifier 裁定附条件通过，处置经维护者确认；tests/test_check_script.py::test_fade_invariant 第 206 行内联写死六键 timing.json，是 tests/ 里第三处手抄时序常数，另登记待议。

补充（合并前，2026-12-01）：第二轮 Verifier 的 G2 为附条件通过。预登记判据有三处按字面未满足：对照 N02 无效（出题时漏抄 timing.ts 的同步改动，两侧同红、绑定测试不红）；预登记里「主类 D 上基线有任何一条变红即收益不成立」一句被 D04 至 D06 触发；4 个变异体的变红集合与预期不符。按预登记不追加变异体、不改判据、不重跑；Verifier 以修正写法独立对拍后裁定 N02 不属于应绿对照，维护者 2026-12-01 确认接受这个处置。合并前上下文审阅「可合并」，追加 commit 5bf0e2f（两份绑定测试 docstring 的「小于半帧」改为「小于取整余量」口径，并写明只有 sceneGapSec 一类键此前全量漏报；只改 docstring，断言与运行行为不动）；修复只触碰 2 个测试文件的 docstring，不需要第 2 轮复审。合并后 machine_checks 1105 passed / 21 skipped。

<a id="I-105"></a>
## I-105：时序常数扫描加扫等于模板 int 默认值的 int 字面量

**表因**：（2026-11-28，PR #83 合并前上下文审阅与 Steward 回执的遗留事项）I-100 的扫描测试只把 float 字面量算作命中，模板 timing.json 里类型是 int 的默认值只有 fps 的 30，在 8 个时间轴相关脚本里写 `FPS = 30` 或传 `fps=30`，三条测试与全量套件都是绿的。

**根因**：I-100 的规格把判据限定为 float 字面量，理由是 int 噪声大；核对后噪声来自帧数、毫秒数这类派生值与 int 2 这类通用整数，不来自模板 int 默认值本身。维护者 2026-11-28 裁决「加扫等于模板 int 默认值的 int 字面量」，其余扩辖域不做。

**定性**：收严既有执法测试（只改测试文件）· T3 判据变更，仅 Draft PR。

**处理方式**：PR：[#84](https://github.com/ThreeFish-AI/vibe-video/pull/84)（分支 `ThreeFish-AI/rsi-105-int-literal-scan`，squash 前的分支 commit 依次 e70cc22 → a522fe9 → 0c23cf5 → 0624215）。[tests/test_timing_constants_scan.py](../../tests/test_timing_constants_scan.py) 的字面量收集改收 int 与 float（bool 按类型精确排除）：float 字面量照旧对模板全部默认值判，int 字面量只对模板里类型是 int 的默认值判（现只有 fps 的 30，名单内 0 处）；三条测试的断言与容许清单不变。口径与规格字面不同：按数值对全部默认值判会让名单内 36 处 int 2 变红，按维护者裁决原话落成「int 只对 int 类型默认值判」。收益证明：第 1 轮盲评回放落死区（预登记软指标两臂都满分）；第 2 轮按 rsi 协议新增的变异检出率通道（ThreeFish-AI/rsi#62），预登记 29 个变异体两侧都与预期一致，int 形态违规分支检出 10/10、main 0/10，13 个应绿对照全绿；Verifier 自设 11 个变异体两侧 22/22 与其预期一致。核验：Verifier G1 至 G4a 全过，machine_checks 1097 passed / 21 skipped，ruff 0.14.5 通过。

**后续防范**：模板新增 int 型默认值时，名单内等于它的 int 字面量会成为新命中；与时序无关的巧合（如 `range(30)`）核实后登记容许清单。

**同类问题影响**：口径代价：模板把 fps 写成 float（如 30.0）后，int 字面量 30 不再被判；漏报面其余不变（注释与字符串、表达式、TS 侧与分集场景代码、扫描名单外的脚本）。第九节第 5 条的执法指针仍等 I-099 落地后再挂。

补充（合并前，2026-11-29）：合并前上下文审阅「可合并」，追加 commit 0c23cf5（测试 ALLOWED 上方注释与扫描测试 docstring 两处自述对齐「int 只对 int 类型默认值判」的口径，断言与扫描逻辑未动）、0624215（本块补全 squash 前的 commit 列表）；修复只触碰 2 个文件，按协议不需要第 2 轮复审。修复后 machine_checks 1097 passed / 21 skipped，扫描测试单跑 3 passed，ruff 0.14.5 通过。变异检出率结果在 e70cc22 上测得，两处修复只改注释与 docstring。

<a id="I-106"></a>
## I-106：RSI.md 第九节第 5 条时序 SSOT 挂执法指针

**表因**：（2026-11-29，维护者点名）第九节第 5 条（timing.json 时序 SSOT，不得在任何一侧内联时序常数）是唯一一条已有执法测试却没挂执法指针的不变量：I-100、I-105 的扫描测试已钉住它，但在 G3 勾验面上看不到，I-099 的存在性护栏也不检查它。

**根因**：I-097（PR #82）回填执法指针时，第 5 条原拟挂的两条测试不钉这条判由，维护者 2026-11-27 裁决撤下、另立 I-100 补扫描测试；2026-11-28 裁决「第 5 条的执法指针等 I-099 落地后再挂」。I-099（PR #85）已合并，前提满足。

**定性**：触碰不变量清单本体（只追加指针、判由不动）· T3 制度变更，仅 Draft PR。

**处理方式**：PR：[#86](https://github.com/ThreeFish-AI/vibe-video/pull/86)（分支 `ThreeFish-AI/rsi-106-invariant5-pointer`，squash 前的分支 commit 依次 50038e4 → 08eeef2 → aea3ab3 → f964370 → 3600ed7）。[RSI.md](../../RSI.md) 第九节第 5 条判由原句全文保留，句末追加执法括注，指向 [tests/test_timing_constants_scan.py](../../tests/test_timing_constants_scan.py) 的 test_no_inline_timing_constants_in_timeline_scripts（钉「不得内联」）与 test_timing_template_wiring_is_consistent（钉「双语共读」）；守已登记例外漂移的 test_tts_block_fallback_matches_template 不列进执法面。盲评回放 4 个场景、每臂每场景 3 份作答、3 个判定席：3/3 席同时得出 content 净胜且 structure 不退步，content 均值 3.00 对 4.92，客观端点（给出第 5 条执法测试名）旧版中位数 2、新版 4，无关场景持平。核验：Verifier G1 至 G4a 全过，machine_checks 1098 passed / 21 skipped。

**后续防范**：补执法测试时同步回填第九节指针，指针只挂直接钉判由的测试；新挂的名字由 test_rsi_enforcement_pointers_resolve 守住。

**同类问题影响**：指针只钉判由的一部分：TS 侧内联、分集场景代码、扫描名单外的脚本、注释与字符串、表达式、派生值不在扫描面内，int 字面量只对模板里 int 型默认值判，与 float 默认值数值相等的 int（如 tailSec 2.0 对应的 2）不判（以扫描测试 docstring 为准）；执法括注整段删除时没有测试会变红（与 I-097 同类索引补全先例一致）。

补充（合并前，2026-11-29）：合并前上下文审阅「可合并」，追加 commit aea3ab3（CHANGELOG 的护栏口径收窄到新挂的两个名字，台账「同类问题影响」补上 int 字面量判据的未覆盖项）、f964370（本块补全 squash 前的 commit 列表）；修复只触碰 2 个登记类文件，不需要第 2 轮复审。RSI.md 与执法测试名未动。修复后 machine_checks 1098 passed / 21 skipped。

<a id="I-107"></a>
## I-107：旧编号扫描门的目录跳过判定改用相对 skill 根的分量，加非空转自证

**表因**：（2026-11-29，I-102 Verifier 第二轮回执的偏离披露；2026-11-30 维护者点名派发）[tests/test_docs_paths.py](../../tests/test_docs_paths.py) 的 test_no_legacy_ledger_ids 用绝对路径的分量判定要不要跳过某个文件。克隆落在名为 .temp、.git、.context、.venv、node_modules 的目录下时，每个文件都被判跳过，测试零扫描而通过；RSI 回路的隔离克隆一律在 .temp/ 下，所以这条门在本回路里恒为空转，在仓内写回旧格式编号不会变红。同文件另两处是同一类写法：执法指针测试名查找排除 fixtures（克隆路径含 fixtures 时误红），用户面文案清单排除 node_modules（克隆路径含 node_modules 时模板静默少扫）。

**根因**：三处分别由 03575b6（PR #58）、53ec1a3（PR #85，I-099）、d6f8530（PR #14）引入，初衷都是排除 skill 根内的特定目录，写的时候取了绝对路径分量，克隆所在的位置混进了判定。仓内 tests/test_skill_spec.py 早有相对写法 p.relative_to(SKILL_ROOT).parts。不是回退。

**定性**：门禁自身缺陷（只改测试文件）· T2，收益走变异检出率通道。

**处理方式**：PR：[#89](https://github.com/ThreeFish-AI/vibe-video/pull/89)（分支 `ThreeFish-AI/rsi-107-relative-skip-dirs`，squash 前的分支 commit 依次 85a589f → 82220b2 → c4065be → 519f77e → 7d96bf2）。[tests/test_docs_paths.py](../../tests/test_docs_paths.py) 新增 relative_parts 与 scan_text_files，三处站点的跳过判定改用相对 skill 根的分量；跳过集 5 项与后缀集 12 项逐项不变，skill 根内的同名目录照旧跳过。test_no_legacy_ledger_ids 加非空转自证：扫描面非空，且 SKILL.md、RSI.md 与本测试文件都在扫描面内。新增回归测试 test_scan_skip_dirs_judged_relative_to_root，把临时目录树分别放在含 .temp 与 node_modules 分量的路径下跑同一套扫描。收益按变异检出率证明（预登记后运行）：7 个应红变异体（旧编号写进 7 类文本文件）在含 .temp 的路径下 main 检出 0/7、分支 7/7，普通路径两侧都是 7/7；7 个应绿对照全绿；Verifier 独立复算一致，并自设 5 个变异体对拍一致。核验：Verifier G1 至 G4a 全过；分支合入 main（PR #87、#88 之后）后，machine_checks 在两种路径下都是 1103 passed / 21 skipped，ruff 0.14.5 通过。

**后续防范**：全仓扫描类测试判定「跳过某目录」时取相对扫描根的路径分量，不取绝对路径分量；扫描类门加非空转自证（扫描面非空且含已知文件），环境导致零扫描时直接变红。

**同类问题影响**：另两处站点没有各自的回归测试，只经共用的 relative_parts 间接钉住，日后单独把某一处改回绝对分量时没有测试会红；非空转自证的已知文件清单硬编码三个文件名，改名时要同步；.pytest_cache、__pycache__ 这类本地产物目录不在跳过集里，扫描数会随本地缓存浮动，目前无害。同一写法在 scripts/check_series.py 的 covered_files 里还有一处（node_modules 分量判定，路径来自绝对路径的 glob；工作区位于 node_modules 目录下时受检文件集为空），属运行脚本、不在本条范围，另行评估；同文件另有 3 处 set(f.parts) 是按集目录名判归属、不是跳过判定，本条未评估。此前在 .temp 路径下跑出的 machine_checks 对这条门是空转结果；本条分支合入 main 后在两种路径下全量通过，说明 main 上没有遗留旧编号。

补充（合并前，2026-11-30）：合并前上下文审阅「可合并」，追加 commit 7d96bf2（本块「同类问题影响」补记 scripts/check_series.py 的 covered_files 里同写法的另一处，注明属运行脚本、不在本条范围，另行评估）；修复只触碰 1 个登记类文件，不需要第 2 轮复审。测试文件与 CHANGELOG 未动；上方 commit 列表补到 7d96bf2，补列表的本次提交不再入列。修复后 machine_checks 1103 passed / 21 skipped。

补充（合并前，2026-11-30，第二次）：Context-Reviewer 另提 3 项均已处理：PR 正文的关联条目由 I-078 订正为 PR #58（台账双层结构与编号更名），变异检出率节末条的双重列表标记改为单个，交接块里 #87、#88 的过时说法改为已合入 main；这三项只改 PR 正文，不动文件。同写法的另一处（scripts/check_series.py）已登记为待议条目，由维护者 2026-11-30 裁决保持待议，不在本条范围。本提交只翻转索引行并回填本段，不再入上方 commit 列表。合并后 machine_checks 1103 passed / 21 skipped，两种克隆路径结果相同。

<a id="I-109"></a>
## I-109：研究文档新增本批实测效果一节

**表因**：（2026-11-30，用户点名「沉淀进研究文档」）研究文档的 7.7 定义了提升指数口径，但文档里没有这一批改动的任何实测结果：7.7 示例表的三个端点属系统级 Fixture 运行，本批没有测，仍是待测；已合并的 12 条条目（PR #78 至 #89）各有预登记的结果，散在仓外存档里，仓内只有各条目的台账块。读者从研究文档查不到这一批改动有没有用、证据多强、哪些不能说。

**根因**：研究文档由 31bfc8f（PR #81，I-093）入仓，7.7 与 7.12 是当时对如何量化这一轮增量的设计与第一个基线试点；本批各条目在它之后才合并，没有人把读数回写进去。评估类产出按 RSI.md 第四节落 docs/research/ 并登记索引，缺位不是写错。

**定性**：非阻断改进 · T2（评估类，只改文档；先例 I-060、PR #50、I-093）。

**处理方式**：PR：[#90](https://github.com/ThreeFish-AI/vibe-video/pull/90)（分支 `ThreeFish-AI/rsi-109-batch-effect-research-doc`，squash 前的分支 commit 依次 203ddc2 → 3b47f20 → 6f57032 → 276a995 → d32850b → 61d06f2 → 3c4f057）。[研究文档](../research/core-goal-and-evaluability.md) 在 7.12 之后新增 7.13「本批实测效果」共 52 行：导语、一句话概括、三张表（盲评通道 5 行、变异检出通道 3 行、T1 订正 4 行）、能说明什么、不能说明什么、未量化部分；按 7.7 口径逐条目列端点，不做合成分，只放聚合数。7.7 末尾加一句指针（示例表的三个端点属系统级运行，本批未测，不在此回填）；结论段末句的范围措辞随新增一节订正；[知识索引](knowledge-map.md) 该文档一行补「本批实测效果」。§6.4、第八节、第十节不动。收益按盲评回放证明（三轮）：第一轮通过但缺异源场景，不作依据；第二轮为主端点轮（取文 6f57032，5 个场景，3/3 席 content 净胜且 structure 不退步，content 均值 2.56 到 4.98）；确认轮在合入尖端上重跑受文本订正影响的两个场景，预登记的确认判据 3/3 席成立。核验：Verifier 四轮，G1 至 G4a 全过；7.13 里 40 余个数字逐个对原始结果文件吻合；machine_checks 两侧 1103 passed / 21 skipped；本条不新增测试，与 I-093 先例一致。

**后续防范**：新增一节汇总已有读数时，逐句限定读数的含义：不把盲评分说成成片质量，不把条件下的基线说成对所有环境成立，不把落死区的条目算作已证实提升；订正 Verifier 指出的问题时，替换措辞也要对着原始文件核；声称某处改动不在盲评参考要点里时，被替换的旧串与新增的串都要查。

**同类问题影响**：盲评量的是持有新增一节的执行者能否据此答对，不是汇总本身对不对，后者由数字核对负责；区分度来自题面对口，两臂并不盲；异源场景 S4 成立但偏弱；I-096 的逐处覆盖清单与断言条数在回执原文里没有，文中如实写未找到；I-097 台账块里软指标的时点说明是该条目遗留，不在本条范围。

补充（合并前，2026-11-30）：合并前上下文审阅「可合并」（八镜头全查；追加 commit 3c4f057，知识索引该行把补入的「本批实测效果」归到 I-109，对齐 directing-craft.md 行按条目标注补入内容的式样；另两项仅提示留痕，见 PR 评论回执）；修复只触碰登记类文件，不需要第 2 轮复审。上方 commit 列表补到 3c4f057，补列表的本次提交不再入列。修复后 machine_checks 1103 passed / 21 skipped。

补充（合并前，2026-11-30）：合并前上下文审阅「可合并」，追加 commit 3c4f057（知识索引该文档一行把补入的「本批实测效果」标到 I-109，对齐仓内按条目标注补入内容的先例）与 28212ec（本块补审阅记录与 commit 列表）；修复只触碰 2 个登记类文件，不需要第 2 轮复审。研究文档自盲评与确认轮取文的提交起未改。审阅另提示 7.13 用到的「落死区」「豁免申报」在研究文档正文没有定义，留到下次扩写 7.13 时在导语补一句；它报的 CHANGELOG 失效链接经核对是行内代码里的示例文本，属假阳性，已驳回。合并后 machine_checks 1103 passed / 21 skipped。

<a id="I-115"></a>
## I-115：评测量具记分节写死四项计数口径与植入查全率的分母，PROTOCOL 的参数复述改成指针

**表因**：（2026-12-01，I-098 第三轮盲评与 Verifier 核验；同日维护者点名继续）量具入仓后第一轮使用就出现记分不一致：三名持有同一份 README 的执行者给同一批素材记分，改动表「对应」的行数算出 3、4、3，计划外改动算出 2、4、4，人判抽样一份算成 48 条、另两份是 24 条。记分节只写了「量什么」，没写计数单位与缺项怎么处理：没有规则编号的行、ledger 里没有登记病灶的句怎么计，计划外改动按句还是按处，每百句误报按单次运行报还是合并报，人判抽样的「条」按什么计，植入查全率的分母含不含幕级缺陷。PROTOCOL.md 另有三行复述研究文档的参数，Fixture 表的「端点」列与研究文档 7.4 重复，F5 一格还写错。

**根因**：记分节按指标罗列写成，每项没有逐条写计数单位与缺项的处理；量具的盲评场景没有把缺项情形摆到执行者面前，缺口到合并后的复核里才暴露。PROTOCOL 的参数级复述是 I-098 把全文协议收窄为执行细则时的残留，那一轮的 Verifier 已逐行点名并判为不阻断，留待本条补完。

**定性**：非阻断改进 · T2（评估类，零代码：只改 evals/README.md 与 evals/PROTOCOL.md）。收益按盲评回放证明，三轮盲评加一轮归因诊断；两轮预登记的护栏都不过，Verifier 的 G2 记 ❌（其余收益面成立），维护者人工接受后提交，经过写在「同类问题影响」里。

**处理方式**：PR：[#94](https://github.com/ThreeFish-AI/vibe-video/pull/94)（分支 `ThreeFish-AI/rsi-115-eval-scoring-counting-rules`，squash 前的分支 commit 依次 38f9506 计数口径与指针化 → b805d72 措辞订正 → ee4a837 台账与 CHANGELOG 转写 → 55f71c6 commit 列表补齐转写提交 → 402dddf CHANGELOG 补写护栏结论与人工接受 → ae0d4ce 台账补 commit 列表与合并前审阅记录 → 68ee20a 台账索引行翻转已完成并回填审阅结论）。① [evals/README.md](../../evals/README.md) 记分节写死五处：改动表合规的计数单位是「行 × 句 id」，每个单位先看这个句 id 有没有病灶、再看填没填编号，落入对应、不对应、未填、计划外四类；计划外改动按句计，同一句 id 在改动表里出现几行只计 1 句；每百句误报每次运行单独出一个数，同一干净句被两份报告同时标记只计 1 次，分母取答案键的 clean_sentences；人判抽样一条是一个（运行，句），被标记的句子含植入缺陷句，一份稿两次运行最多 2n 条，补足先取本稿再并同批；植入查全率的分母是 defects 加 act_level，另列句级小计；「怎么跑」第 1 条保留每臂 2 次并注明来源。② [PROTOCOL.md](../../evals/PROTOCOL.md) 把三行里复述研究文档的参数改成带锚点的指针，Fixture 表删去「端点」列（F5 一格的不一致随列消失），删去三场景括注。不改 Fixture、答案键、ledger、schema、研究文档与任何规格文件。盲评读数：主端点 3 个判定席里 2 席成立，结构维 18 格无负项；持有新版的执行者在改动表场景上算出的五个关键字段六份完全相同并等于参考值，旧版的共同报出一致率是 76% 与 70%；Verifier 独立重推参考值、独立复算三轮读数，与主 Agent 的聚合一致。

**后续防范**：记分节给每个指标写明计数单位与缺项怎么计；执行细则只写怎么做，参数一律指向研究文档；盲评结束后不回改被评文本，评出来的缺口另记条目；预登记的护栏不过时，加样与归因诊断各自预登记，诊断的分辨率（检出功效与差值区间）随结论披露；零结果只写「未检出」，不写「无关」；维护者越过预登记限制时，在 PR 正文与台账写明是人工接受。

**同类问题影响**：两轮预登记的护栏都不过：在例行校验这个无关场景上，持有新版文本的执行者把一句丢了前提的句子判成 VERIFIED 的更多（第一轮新版 3 份里 1 份、旧版 0 份；加到每臂 9 份后新版 5 份、旧版 1 份），判定员的分数几乎只由这一句的判级决定。随后的四臂归因诊断（都旧、只换 README、只换 PROTOCOL、都换，每臂 9 份）在原护栏题上四臂都是 2/9，没有检出文本带来的差别；但每臂 9 份对确认轮那个量级的检出功效只有 39%，差值区间约 ±0.36，四个同批比较里新文本都没有低于旧文本，所以结论是「未检出」而不是「无关」。根因是 04 规格没有写死「可回溯但丢了前提的句子」的判级，另立条目处理。Verifier 的 G2 记 ❌，G1、G3、G4a 通过；维护者以合并决策者身份人工接受护栏不过后提交，条目不记 ready。已知局限：区分度来自题面对口，量的是持有量具的执行者能否按口径算出同一个数，不涉及成片质量；两臂并不盲，旧版也不是空白对照；每百句误报分运行、人判抽样单位、查全率分母三处在关键字段上量不出数值差别，量出差别的是改动表合规与计划外改动两处；软指标预登记的读数不成立。后续条目：量具记分口径的残余歧义（策划案的改动表行只有自由文本位置、没有句 id；两处旧称「行」；人判抽样里 ④B 点名的判据；幕级缺陷的类名）；04 规格对丢前提句的判级；研究文档 7.2 的 E6 两处成本清单不一致并入既有待议条目。

补充（合并前，2026-12-02）：合并前上下文审阅「可合并」（八镜头全查；追加 commit 402dddf，CHANGELOG 条目补写「盲评主端点成立、护栏场景按预登记规则不过，经维护者人工接受后提交」，对齐 I-097 条目披露盲评结果的式样；另 4 项仅提示留痕，见 PR 评论回执）；修复只触碰 2 个登记类文件，不需要第 2 轮复审。量具两份文件自盲评取文的提交 b805d72 起未改；追加 commit 的机械门与 machine_checks 读数记在 PR 评论回执。

补充（合并前，2026-12-02，第二次）：Verifier 的 G1、G3、G4a 通过，G2 记 ❌：无关场景的护栏按两轮预登记规则不过，其余收益面成立；归因诊断同批四臂在原护栏题上都是 2/9，没有检出文本带来的差别，但每臂 9 份的检出功效只有 39%，结论只到「未检出」。维护者在 Verifier 回执之后以合并决策者身份人工接受护栏不过并确认推送，条目不记 ready。合并前干净副本 machine_checks 1105 passed / 21 skipped。上下文审阅的 4 项仅提示：PR 正文的文件数是量具改动的口径；PROTOCOL.md 难度分层一行的指针写「研究文档 7.12 末条」，容易档的条件在相邻的上一条，README 每百句误报一行没有带坑位，两处并入 RSI-I-125；研究文档 7.4 的 F4 行写 2 个用例而 evals.json 有 3 个，并入 RSI-I-114。

<a id="I-116"></a>
## I-116：MoneyPrinterTurbo 精读机制映射评估：需引入的机制为零，净增量收敛于六处仓内执法残差的登记与两处事实订正

**表因**：用户点名评估开源短视频工具 MoneyPrinterTurbo（harry0703/MoneyPrinterTurbo，commit 86f89116，MIT）精读笔记里的机制五与底层规律、核心争议能否被本仓借鉴，若可经 RSI 沉淀进本仓。

**根因**：外部工具的机制层与本仓「SSOT + 机器门 + 失败沉淀」的范式大面积同构，印象式借鉴会重复引入已有等价物（[I-068](#I-068)、[I-071](#I-071) 两次实证）；更需要的是把它的规则当量尺，逐条去量本仓的执法路径。

**定性**：非阻断改进 · T2（评估类）。

**处理方式**：PR [#93](https://github.com/ThreeFish-AI/vibe-video/pull/93)（分支 `ThreeFish-AI/rsi-116-moneyprinterturbo-mapping`，squash 前的分支 commit 依次 ab1b94a → d1439e3 → e67dd98 → ec48a19 → db184b1 → 7e46d21 → 05ebd46 → 34efa5c → 77822c1 → b46e5ce → 5edd42d → 72818e7）。[moneyprinterturbo-mapping.md](../research/moneyprinterturbo-mapping.md) 新建：13 个机制点的映射总表与逐条说明，7 条已对齐、3 条只差本仓自身的执法残差、3 条不可迁移，需要引入的机制为零。净增量三类：① 六处仓内残差各立一条待修条目 [I-118](#I-118) 至 [I-123](#I-123)，均实跑复现，状态 ⏸，修复另行派发；② 两处事实订正并钉回归锚（`tests/test_skill_spec.py`）：opus5 §五 cue 路线输入的词级时间戳表述、[10-final-render.md](../../references/10-final-render.md) 的终渲中断残留描述；③ [I-071](#I-071) 暂缓跟踪表 W6 补来源指针、新增 W13。I-054 与 I-061 不追加：成片的原子落位已由钉版依赖承接，MoneyPrinterTurbo 对 I-061 的修复方向零新增。评估流程：映射员逐条查锚，两名核验员分别从「已有覆盖」与「可迁移性」反驳，分歧交终裁；首版映射稿据此修订，撤回了往 I-054、I-061 追加的路线输入。盲评（T2）：7 个场景 × 2 臂 × 3 份作答，3 个判定席；三席 content 各 6 胜 0 负、structure 均无负场，护栏场景 content 持平（第三席 structure 新版低 1，记提示）；客观端点 12 项预登记读数 11 项符合，S1 旧臂 3 高于预登记上限 2；软指标旧 16.0、新 63.0（满分 63）。前两轮 b1、b2 作废（b1 基于首版稿，b2 的工作区因所持文档文件名只差大小写而互相覆盖、缺规格正文），产出不采用；第三轮把所持文件按仓库相对路径落位后重建。

补充（合并前，2026-12-02）：合并前上下文审阅「可合并」（八镜头全查；追加 commit 7e46d21，CHANGELOG 条目补映射报告与两处订正文件的链接、补 W6；05ebd46，I-031 块指向 10 规格的行号锚点随本条压行上移 3 行；34efa5c，回归锚 docstring 的形态计数与正文对齐。三处修复都不在盲评取文面内，映射文档、opus5 第 94 行、10 规格订正段、知识索引行与 I-118 至 I-123、W6、W13 未动；修复横跨 3 个文件，命中升级条件，第 2 轮复审或合并前人工复核这三个 commit 由主 Agent 决定，见 PR 评论回执）。上方 commit 列表补到 34efa5c，补列表的本次提交不再入列。修复后 machine_checks 1105 passed / 21 skipped。第 2 轮增量审阅（2026-12-02）复核了上述三个 commit：05ebd46 的上移 3 行落在「TTS 恢复」两条上（该段落在 I-031 写成后已被 I-040 等改动下移，基线位于 97-99 行），追加 b46e5ce 把 I-031 块的锚点改指现行段落 94-96；docs/research/core-goal-and-evaluability.md 第 417 行的「10-final-render.md 第 71 行」随本条压行失准（现为 68 行），该文件在修复白名单外，由主 Agent 按 protocol §4 授权例外纳入白名单，追加 72818e7 订正为 68 行。本轮追加修复未经独立复审，仅过机械门禁；上方 commit 列表补到 72818e7（补上前两次漏列的 77822c1、5edd42d），补列表的本次提交不再入列。

**后续防范**：外部工具借鉴的评估一律设对抗核验，专门去推翻「已有等价物、净增量为零」这类全称判断；判定定稿前不落台账、不起盲评（本次基于首版稿的盲评在产出阶段停止，不作数）。「已有等价物」的锚点要量到执法路径上（失败路径、新放行的合法拼写、规格与工具的取数源），不能只找到同名机制就算对齐。

**同类问题影响**：六条新登记条目共用一个教训：规则本身早已采纳，缺口都在执法没覆盖到的路径；修复任一条时按这个形态复查同族路径。

<a id="I-118"></a>
## I-118：逐字稿近失句行被 build 静默丢弃：写法差一点就整句消失，build 仍退出 0

**表因**（I-116 评估对抗核验发现，2026-12-02）：以 MoneyPrinterTurbo 底层规律 2「规定输出格式并逐项校验」为量尺复核逐字稿边界，发现 narration.md → narration.json 这条 SSOT 边界对行级写法偏差零校验。合成 Fixture（预先构造的固定输入集）实跑：`script/narration.md` 写 `- [p0-02]第二句。`（`]` 后无空格），`build_narration.py --project <工程>` rc=0、无 FAIL 无 WARN，narration.json 只剩 p0-01 与 p0-03；星号项目符号 `* [p0-02] 第二句。`、大写 id `- [P0-02] 第二句。` 同形；长句折行、续行不带前缀时只丢后半句。四种形态对一组全部合规的对照（三句都在）。按改稿流（[SKILL.md](../../SKILL.md) 速查表「改稿迭代」行：`narration.md` → `build` → `check` → `tts` → `render`），这些写法一路零 FAIL：pre-TTS 各门只读已被筛过的句集，被丢的句不进配音、不出字幕，覆盖门只对分镜写到的端点 id 查存在性。修复时（2026-12-04）在 `f111043` 上复跑四种形态读数不变；存量普查按内容去重为 35 份（全部是主稿，en 0 份），新判据下零新增报错。

**根因**（行号为修复前位置）：`parse_md` 的循环（[build_narration.py:110-156](../../scripts/build_narration.py)）只有幕标题、空行、句行三条分支，没有 else；`LINE_RE`（同文件 64 行）只认列 0 的半角 `- `、全小写 id 与 `]` 后空白，其余非空行直接落空且没有返回通道。硬失败只覆盖 struct_errors 与 mark_errors（同文件 499-514 行），③ 的通过门只看 build 退出码；全仓没有一处把 md 的句行数与 items 数对账，下游对账都是派生物对派生物（[check_script.py:306](../../scripts/check_script.py)）。规格侧 [03-narration.md:30](../../references/03-narration.md) 与 [05-prose-refinement.md:91-92](../../references/05-prose-refinement.md) 只写了空行与 `>` 备注的跳过语义，其余非句行如何处置没有落笔。

**定性**：非阻断改进 · T2（判据增补：build 对未识别的非空行新增硬失败，只收严、不加豁免；收益走统一协议 §5 G2(b) 的变异检出率通道）。

**处理方式**：PR：[#120](https://github.com/ThreeFish-AI/vibe-video/pull/120)（分支 `ThreeFish-AI/rsi-118-narration-near-miss-lines`）。① [scripts/build_narration.py](../../scripts/build_narration.py) 的 `parse_md` 逐行判定由三步增为七步：幕标题、空行断 beat、句行（均现行）之后，ATX 标题与 `>` 备注识别后跳过且不碰 beat，其余非空行记 `struct_error` 硬失败，文案分三类（像句行却不合文法、紧跟句行的无前缀续行、无法识别的非空行；半角与全角方括号都认，首行未识别的行不落续行类），都点名 `文件:行号` 并给修法；`LINE_RE`、`SCENE_RE`、函数签名与三个调用点未动。② [scripts/check_series.py](../../scripts/check_series.py) 的 `SPOKEN_LINE_RE` 改借 `LINE_RE.pattern`，句行文法只留一份。③ 回归测试 9 个函数 21 例加 1 条扫描测试，基线 20 红 2 绿、分支全绿；存量 35 份唯一逐字稿结构错 0、逐文件产出与基线一致。④ 收益按变异检出率证明（预登记后运行）：29 份数据侧样本里应红 17 例，基线检出 2 例（都是 en 的硬对齐门，文案是「缺句 / 多句」且不点名行号），分支 17 例且全部点名行号，应绿 12 例两臂全绿；14 个代码侧变异体在分支上全部检出（其中 3 个是合并前核验提示后追加的）。核验：Verifier G1 至 G4a 全过（第 3 轮，修订后的尖端）；machine_checks 1211 passed / 21 skipped。

**后续防范**：SSOT → 派生物的解析边界，未识别行不得静默落空（[PIPELINE.md:92](../../references/PIPELINE.md) 已把「静默跳过」列为被禁止的问题形态）；行文法只保留一份，第二份文法正则一律借单一事实源的 pattern，并用扫描测试钉住；坑位是两份正则各自演化时没有测试会红，规则 1 的口播扫描、规则 7 的署源回溯会和 build 的读法分叉（本条之前 `check_series.py` 的 `SPOKEN_LINE_RE` 就是一份手抄副本）。解析边界上的每一行只有两种结局，识别后跳过（并写明是哪几类行）或报错点名行号；给解析器放行一类新的行形态时，同步改跳过清单并补负例，坑位是新跳过的那一类行没有用例钉上界时，多放行几级也不会有测试变红（本条合并时五、六级标题的跳过即无用例钉住）。

**同类问题影响**：句行文法的第二份副本（[check_series.py:182](../../scripts/check_series.py) 的 `SPOKEN_LINE_RE`）已随本条改为借 `LINE_RE.pattern`，[storyboard.py:3-7](../../scripts/storyboard.py) 为分镜行立下的「不得写第二行文法」纪律在这里落实；分镜行解析对句区间失配的行仍直接跳过（[storyboard.py:40-42](../../scripts/storyboard.py)），不同文件不同文法，未并入本条，另行登记。规格正文（03:30、05:91、PIPELINE.md:95）对「其余非空行如何处置」仍无文字，由报错文案兜底，一句话同步另行登记。en 译稿含近失行时 zh 构建打 WARN 且 chapters.json 暂不带 i18n，与 `collect_scene_i18n` 的既有契约一致。游离行的文案类别取决于位置：紧跟句行的报续行类，其余（含首行）报未识别类。

补充（合并前，2026-12-05）：合并前上下文审阅结论「可合并」，八镜头全查，无必须修项；审阅方追加 commit `81fdbdd`（台账「后续防范」两条新规约句各补一处坑位、「处理方式」段末补句号，只动本台账文件），追加后的尖端上 machine_checks 1211 passed / 21 skipped。留痕未修的提示：CHANGELOG 条目未带 en 译稿近失时 zh 构建的行为（主 Agent 已在本提交补上）；报错文案里的「顶格」与「其余非空行报错」在规格正文查不到，规格补句另行登记；图示源里指向 `build_narration.py` 的一处行号锚点是基线既有漂移，本条不动。
<a id="I-119"></a>
## I-119：check_archify 的 rate 预演对求和扩窗 cue 按首段句窗算倍率：显式 stretch 误拦，hold 冻结漏报

**表因**（I-116 评估对抗核验发现，2026-12-02）：以 MoneyPrinterTurbo 机制五「切片与速度」的规则（读长按真实窗口与速度反推）复核 rate 预演门，发现它对覆盖门认可的求和扩窗拼写 `dur('a') + dur('b')` 只取首段句长当窗长。合成 Fixture 实跑（照 [test_check_archify.py](../../tests/test_check_archify.py) 的 `build()` 铺最小工程，补 `tests/fixtures/manifest.json` 与 `timing.json`；p0-01 为 103 帧、p0-02 为 98 帧，求和窗 6.700 秒）：章 storySec 3.0、不写 fit，门报「变速铺满 1 · 冻结补足 0」，按求和窗算倍率是 0.45，低于下限 0.7，按 fit 三档规格组件会走 hold，门的冻结清单却不列这条；章 storySec 6.7、显式 `fit: 'stretch'`，门 FAIL「playbackRate 1.95 越界 [0.7, 1.35]；该句需落在 5.0–9.6s」，按求和窗算倍率是 1.00、在带内。单句窗对照两例与手算一致。修复时（2026-12-05）在 `f111043` 上复跑四例读数不变；存量普查：内容仓被跟踪的 30 个集目录、501 条 cue 里只有 1 集 2 条用求和拼写（都不写 fit），全集显式 `stretch` 为 0，修后没有集由通过变 FAIL。

**根因**（行号为修复前位置）：[I-023](#I-023) 放行求和拼写时只改了覆盖门的文案与首段对账：`CUE_DUR_RE` 只捕获 `durationInFrames:` 后的第一段（[check_archify_coverage.py:76](../../scripts/check_archify_coverage.py)），`extract_cues` 只返回锚句 id；兄弟门 check_archify 的 rate 预演以锚句时长为窗（[check_archify.py:184](../../scripts/check_archify.py)），FAIL 建议文案（同文件 191 行）与 `--stills` 的 K4 退场帧（同文件 72 行）是同根因的另两处消费者。I-023 登记的已知留白只覆盖第二段句 id 的存在性与重叠审计，rate 维度未登记；rate 预演分支在仓内没有直接测试。

**定性**：非阻断改进 · T2（判据增补：门误报与漏报，不影响成片；修后只收严，不加豁免；收益走统一协议 §5 G2(b) 的变异检出率通道）。

**处理方式**：PR：[#122](https://github.com/ThreeFish-AI/vibe-video/pull/122)（分支 `ThreeFish-AI/rsi-119-archify-rate-sum-window`）。① [check_archify_coverage.py](../../scripts/check_archify_coverage.py) 的 `Cue` 元组末位加窗内全部 dur 段句 id，`CUE_DUR_RE` 加续段捕获组（只认 ` + dur('句id')`，首段语义不变），新增 `cue_window_frames` 供两道门共用，14 处位置解包同步；覆盖门的全部断言与输出不变。② [check_archify.py](../../scripts/check_archify.py) 的 rate 预演、越界建议文案、冻结与裁切清单、`--stills` 的 K4 退场帧按各段之和取窗；求和窗有段不在 audio manifest 时 rate 预演报 FAIL 点名、`--stills` 打 WARN 并跳过；单句窗与带常数偏移写法的输出逐字节不变。③ 回归测试 17 例：PR 前的 15 例基线 9 红、分支全绿；上下文审阅补 2 例（PR #122），钉住裁切清单行的窗秒数与三段窗缺中间段时的段序号点名，两支探针变异体由存活变检出。④ 收益按变异检出率证明（预登记后运行）：11 份数据侧样本里应红 4 例，基线检出 3 例、分支 4 例，应绿 7 例基线误拦 1 例、分支全绿；12 个代码侧变异体在分支上全部检出、与预登记逐名相符。核验：Verifier G1 至 G4a 全过（第 1 轮）；machine_checks 1204 passed / 21 skipped，上下文审阅补测后分支上 1206 passed。

**后续防范**：放行一种新的合法拼写时，逐个核对消费同一数据的兄弟门与派生输出，不只在放行的那道门里自洽。同一份数据的多个消费者经同一个取数函数拿值（本条的 `cue_window_frames`），缺数据时点名而不回落到近似值。

**同类问题影响**：`check_archify.py` 的 `--stills` 边界帧建议已随本条按整窗取帧。仍未修、另行登记：带常数减法的窗（`dur('句') - 常数`，存量 9 条）仍按完整首段句窗算倍率；组件一个变体对末 cue 补 tailFrames 后重选 fit，rate 预演不知道这个窗；I-023 的留白（求和窗第二段及以后的句 id 不在覆盖门的存在性与重叠审计内）；[09-render-qa.md](../../references/09-render-qa.md) 第 86 行「playbackRate = 章时长 ÷ 锚句时长」对求和窗失真。与 [I-061](#I-061) 不重叠，分开处理。

<a id="I-120"></a>
## I-120：edge 配音重写中断留下半截 mp3 而 .sha 仍匹配：续跑判成缓存命中，不再合成

**表因**（I-116 评估对抗核验发现，2026-12-02）：以 MoneyPrinterTurbo 底层规律 3「返回空结果不写缓存」与规律 4「中断留下的半个文件会被当成品」复核缓存提交协议，发现默认引擎 edge 的失败路径缺一道守卫。合成 Fixture 实跑（`edge_tts` 换成假模块，全程无网络；音频用 soundfile 现生成 4 秒正弦波）：首次合成成功落 7056 字节与 `.sha`；同参数 `force=True` 重写、假模块写入前一半（3528 字节）后抛错、重试耗尽，`synth_edge` 抛 RuntimeError，mp3 为 3528 字节，`.sha` 不变；随后不带 force 重跑，`synth_edge` 正常返回且没有调用合成。重写任务在写入中途被取消同形。两个场景。修复时又确认了一种更宽的触发面：并发配音里只要一句重试耗尽抛错，`asyncio.gather` 收尾时取消所有在写的兄弟句，`CONCURRENCY_EDGE=6` 内多句可能同时留下半截文件，各自的 `.sha` 都匹配。

**根因**：修复前的 `synth_edge` 把 edge-tts 的流式输出直写终名 mp3（修复前 [tts.py:391](../../scripts/tts.py)），只在写完后拦 0 字节（同文件 392-393 行），重写前不删旧 `.sha`，重试耗尽直接抛错不清残留（399-400 行）；缓存命中判据只看 mp3 非空与 `.sha` 等于摘要（修复前 375-381 行，修复后在 373-379 行），`.sha` 只证明「这一句用这组参数合成过」，不证明文件完整。机制 SSOT vibe-tts 的 `synth_text` 早有守卫（先写 `.part`、成功后 `replace`、失败 `unlink`，文件头点名「save() 失败残留半文件」），但合成本体在本仓仍是内联的一份，没有委托它。

**定性**：非阻断改进 · T1（登记时记 T2，修复时改判：缺陷在 origin/main 可复现、修后消失，回归测试基线全红、分支全绿，入口文件净增 0 行；统一协议分级表的 T1 范围列只写了文档面四类，运行时代码缺陷按类推适用，本仓先例 I-083、I-091 同样记 T1；规约文本只动排障表一格，盲评回放对这个 diff 没有区分面）。

**处理方式**：PR：[#106](https://github.com/ThreeFish-AI/vibe-video/pull/106)（分支 `ThreeFish-AI/rsi-120-edge-synth-atomic-write`）。① [scripts/tts.py](../../scripts/tts.py) 的 `synth_edge` 把内联重试循环换成委托 vibe-tts 的 `synth_text`（先写 `.part`、成功才 `replace` 成终名、失败 `unlink`），失败包回带句 id 的 RuntimeError；函数签名、命中判据、digest 取值、`durationSec` 与 manifest 行不变。② 新增 [tests/test_tts_edge_atomic.py](../../tests/test_tts_edge_atomic.py)：假 `edge_tts` 模块钉四种形态（force 重写中断、中断后重跑、写入中途被取消、一句失败不拖倒在写的兄弟句），共 5 例，origin/main 上全红、修后全绿。③ [test_vibe_tts_delegation.py](../../tests/test_vibe_tts_delegation.py) 的 `MOVED_CALLABLES` 增 `synth_text`。④ [VOICE-CLONING.md](../../references/VOICE-CLONING.md) 排障表「edge 模式失败」一格按实际行为订正。核验：G1 至 G4a 由 Verifier 第三轮在合并尖端 efe77cf 上独立核验通过（基线 faf71ce：缺陷在基线复现、分支消失，回归测试基线 5 例全红、分支全绿，machine_checks 1133 passed / 21 skipped，反刷分与隐私扫描无命中）；分级由 T2 改判 T1，Steward 与 Verifier 独立判定一致。

**后续防范**：「先写临时文件、成功才落终名」是缓存提交类写路径的默认形态，新写路径一律复用既有机制原语，不内联第二份。

**同类问题影响**：indextts 逐句与 story 块两条路径用 `write_bytes` 整段写入（[tts.py:516-522](../../scripts/tts.py)、[785-789](../../scripts/tts.py)），没有流式中途残留的形态；[I-054](#I-054) 的「产物完整性预检」是成片侧的同族项，各自跟踪。委托后的行为差异：报错文案带「edge 合成失败（已重试 4 次）」与 403 提示，重试耗尽前的总等待从 15 秒变成 9 秒，空文本直接拒绝，纯缓存命中的重跑不再导入 edge_tts，写 `.sha` 失败直接抛 OSError；全仓没有解析这些文案的消费者。修复前已经落在终名上的半截文件不会被自动识别，对相应集 `--force` 重录一次才清掉。vibe-tts 侧两项另记在该仓：`synth_text` 被取消时不清 `.part` 中转文件（隐藏点文件，无消费者，下次成功合成同句时被清掉）；`synth_text` 在该仓没有直接测试，本仓这组回归测试目前是这条原子落盘承诺唯一的执法。

<a id="I-121"></a>
## I-121：分幕复检排期器只读收尾才写的 manifest：克隆长跑中途按上一版时长出帧

**表因**（I-116 评估对抗核验发现，2026-12-02）：以 MoneyPrinterTurbo 底层规律 1「先量真实长度」复核分幕复检，发现规格步骤 1 与它的机械化实现取数源不一致。合成 Fixture 实跑（`tests/fixtures` 的 storyboard.md、narration.json 与 timing.json；四句 mp3 均为 6.0 秒，冒充克隆声；manifest.json 仍是上一版 3.10、2.05、4.77、1.02）：`qa_frames.py --stills-plan` 打印「实测 4/4 句」，两镜帧号 69 与 295；manifest 与 mp3 一致（均 6.0 秒）时帧号为 113 与 520。manifest 缺失而 mp3 已落盘时打印「实测 0/4 句」，帧号 44 与 175。修复时（2026-12-05）在 `f111043` 上复跑三组读数不变；本机两处音频目录的 mp3 与 manifest 新旧一致，没有在跑或半成品的集，修后读数不变。

**根因**（行号为修复前位置）：[09-render-qa.md:151](../../references/09-render-qa.md) 的步骤 1 写的是「已合成句用 mutagen 读实测时长，未合成句外推」，并称「步骤 1–3 已机械化」（同文件 159 行）；机械化工具的实测口径却只读 `manifest.json`（[qa_frames.py:130-133](../../scripts/qa_frames.py)），而 `tts.py` 只在整集收尾写一次 manifest（[tts.py:1717-1720](../../scripts/tts.py)），mp3 是逐句覆盖的。克隆长跑中途 manifest 要么是上一版、要么不存在，「实测 N/N 句」的声明因此不成立。

**定性**：错误修正 · T1（规格写「已合成句用 mutagen 读实测时长」「步骤 1–3 已机械化」，工具实际只读收尾才写的 manifest，属文档承诺与实际行为相反；登记时记 T2，修复时改判，本仓脚本级 T1 先例见 I-120、I-083、I-091）。

**处理方式**：PR：[#121](https://github.com/ThreeFish-AI/vibe-video/pull/121)（分支 `ThreeFish-AI/rsi-121-stills-mp3-duration`）。① [scripts/qa_frames.py](../../scripts/qa_frames.py) 的 `--stills-plan` 实测口径改读逐句 mp3（mutagen 在函数内惰性导入，缺则点名退出），mp3 缺失或读不出时长的句回落 manifest 的同句时长，再缺才外推；表头写明来源并点名回落句与外推句；`manifest.json` 缺失时提示 `remotion still` 会拒渲，mp3 与 manifest 不一致时提示渲染侧仍按 manifest 排轴、帧号按盘上音频实测（mp3 缺失的句仍是估计值）。② [09-render-qa.md](../../references/09-render-qa.md) 分幕复检一节三处按事实订正：取数源、命令行补 `--with mutagen`、依赖与可执行性的表述及限制说明。③ 回归测试 10 条（9 条用 soundfile 现场编码的真 MP3 字节，1 条钉「只有 manifest 时不依赖 mutagen」），其中 9 条基线红、分支全绿；黄金输出 `test_stills_plan_golden_output` 一个字节不变；变异矩阵 17 条，应红 14 全红、应绿 3 全绿。核验：Verifier G1 至 G4a 全过（第 2 轮，修订后的尖端）；machine_checks 1199 passed / 21 skipped

**后续防范**：规格声称「已机械化」的步骤，实现须与规格步骤取同一个数据源；改规格时点名机械化工具。工具的自述（依赖、可执行条件）随实现同步改，排期器这类只打印计划的工具也要在输出里说明渲染侧的前提。

**同类问题影响**：渲染侧（`Root.tsx` 的 `calculateMetadata`，见 [Root.tsx:22-34](../../assets/video-skeleton/video/src/Root.tsx)，与 `check_archify.py` 的 `emit_stills`）仍只认 manifest，`remotion still` 的画面位置只取决于盘上 manifest，manifest 是上一版时按真实时长算出的帧号落在旧时间轴之外、缺失时拒渲，本条不动，另行登记（候选方向要么让 tts 逐句落 manifest，要么给排期器加混合 manifest 的显式写出开关，都要回答外推值进了 manifest 会不会被预算门当成实测）。半截 mp3 识别不了（VBR 截断后仍报全长、CBR 按剩余字节报短）；三位小数取整无刀锋用例。

<a id="I-122"></a>
## I-122：pipeline tts 的 pre-TTS 前置门带着句 id 集校验：改稿增删一句后，重跑 tts 被自己拦下

**表因**（I-116 评估对抗核验发现，2026-12-02）：以 MoneyPrinterTurbo 底层规律 5「失败要早、要具体」复核入口预检，发现 `tts` 的前置门会拦住它本该放行的再生路径。合成 Fixture 实跑（`tests/fixtures` 的 narration.md 与 manifest.json，同为四句，加 timing.json；`run` 被替换，`check_script.py` 真跑，`tts.py` 只记录不执行）：对照（稿与 manifest 同为四句）pre-TTS 门通过，下达 `tts.py` 命令；改稿在末尾新增一句并重跑 build 后，pre-TTS 门报「FAIL manifest 与 narration.json 的句 id 集不一致——改稿后未重跑 tts」，`cmd_tts` rc=1，没有下达 `tts.py` 命令；编排层提示「pre-TTS 前置门未过——预算超窗/读法陷阱/非法标注任一命中都会在此拦截…修复 narration.md 后重跑 build，或确认无误后加 --skip-pre-tts」。加 `--skip-pre-tts` 后下达 `tts.py` 命令。修复时（2026-12-04）又确认两点：只改措辞（句 id 集不变）同形，门拿旧音频的时长报「实测时长超预算」，而把句子改短正是改稿最常见的原因；zh 与 en 同一调用点，两路同锁。门级六个变体里，增句、删句、只改措辞三种过期状态在窄窗下全部 rc=1。

**根因**（行号为修复前位置）：句 id 集一致是「合成之后」才该成立的事实，`check_budget` 把它带进了 pre-TTS 门集（[check_script.py:265-267](../../scripts/check_script.py) 的校验，经同文件 1204 行进入 `_collect_gates_pre_tts`）；`cmd_tts` 先跑这道门、非零即返回（[pipeline.py:673-693](../../scripts/pipeline.py)），而重跑 `tts` 正是让两者重新一致的动作。编排层失败文案是手抄的成因清单（同文件 690-691 行），漏了这一条，处方「修复 narration.md 后重跑 build」对这种失败无效；`--skip-pre-tts` 能绕过，但会把预算、读法陷阱、标注合法性一并跳过。规格写的再生路径是「build → tts → render」（[PIPELINE.md:214](../../references/PIPELINE.md)），没有提这道门。更深一层：`check_budget` 为全量 `check` 而写，pre-TTS 门集整体复用了它，实测窗与句 id 集校验随之进入合成前，这个组合从未被单独设计；拿待刷新的旧产物执法，等于用产物拦住刷新它的那一步。

**定性**：非阻断改进 · T3（门禁放宽：pre-TTS 位新增点名跳过分支，命中统一协议 G3(b) 的「新增豁免出口」与「收窄判据辖域」；仅 Draft PR，人工合并、单独确认。登记时记 T2，修复时改判，本仓先例 I-073 同型）。

**处理方式**：PR [#117](https://github.com/ThreeFish-AI/vibe-video/pull/117)（分支 `ThreeFish-AI/rsi-122-pretts-manifest-drift`，squash 合并，合并前的分支提交清单见合并提交正文）。① [scripts/check_script.py](../../scripts/check_script.py) 新增纯函数 `manifest_drift`（比较键取送合成文本，分「现稿新增、manifest 多出、改写」三张表）；`check_budget` 增 keyword-only 形参 `pre_tts`，只在 `--pre-tts` 位且 drift 非空时点名跳过实测口径并返回，估算口径照常执法。② [scripts/pipeline.py](../../scripts/pipeline.py) 的 `cmd_tts` 门调用改走 `run_capture`，失败文案逐条列出门的实际失败项，解析不出 JSON 时回落到「未产出失败项清单」；`--skip-pre-tts` 的 help 括注改为指向 `check_script.py --pre-tts`。③ 回归测试 21 条（`tests/test_check_script.py` 13 条、`tests/test_stages.py` 8 条），基线上 13 条必红、8 条对照两侧恒绿，Steward 七个与 Verifier r1 自设六个共 13 个变异体全部被咬住；既有三处 all 链用例与 `tests/test_tts_stale_guard.py` 的 Fixture 补 `run_capture` 桩，断言不动。④ 合并前按用户确认加固：过期面的比较只在 pre-TTS 位计算，全量 `check` 不调用 `manifest_drift`，对缺 `text` 字段的 manifest 行照常执法（此前会由通过变成报 KeyError）；合成前检查遇到这种 manifest 报错退出，方向是收严。⑤ 入口路由 `SKILL.md:25` 没有换序（量具 `evals/evals.json` id=2 的断言钉住旧顺序，改路由须做 evals 新旧对拍），另立条目；全量 `check` 一字不改。溯源：被推翻的唯一明文决定是 `94f948e`（PR #29，台账 I-034）的「句 id 集一致性照常执法」，其理由以稿没改为前提，覆盖不到改稿漂移；没有任何记录支持这道门应拦下改稿后的 tts 重跑。核验：Verifier r1 PASS（G1 至 G4a；G2 附「上下文依赖」，PR 正文已补入压缩版候选比选）；盲评 b1 三席 content 均在 S1、S2、S4 胜 0 负，structure 0 负，护栏 S5 通过；Verifier 第 2 轮（只核加固提交）PASS；上下文审阅两轮均「可合并」；I-120（PR #106）合并后合入 main，合并尖端 machine_checks 1189 passed / 21 skipped；用户 2026-12-04 当轮逐条确认合并。

**后续防范**：前置门的每一项校验都要回答「它失败时，规定的下一步是什么」；失败文案从门的输出派生，不手抄。为一个模式位整体复用另一模式位的检查函数时，逐项回答同一个问题；坑位是被复用的函数会带着为原模式位写的校验过来，合成后才成立的不变式就此进了合成前（本条即此形态）。

**同类问题影响**：`all` 一键链改稿后仍止于 `check`，那条 FAIL 的处方是准的，先跑一次 `tts` 再重跑 `all` 即走通；`tts_resume.py` 与薄包装直调 `tts.py` 不经这道门，属导入边界设计。入口路由 `SKILL.md:25` 仍写 `build → check → tts`，增删句后照它先吃到一条全量 `check` 的 FAIL，照提示重跑 `tts` 即通；换序须同步量具断言，另立条目。en 路径与 zh 同一调用点，同锁同修。全量位的句 id 集校验、新增的 `manifest_drift` 与 en 渲染前的句 id 预检三处同义比较各管一段（合成前内容级、合成后句集级、渲染前句集级），本条不合并。内容仓 negentropy 台账 I-226、I-217 的「改稿重配走分集薄包装而非编排入口」在本修法合并后前提不再成立，待内容仓回写。只改措辞的过期 manifest 在全量 `check` 预算窗内静默放行，按用户裁决不立项。

<a id="I-123"></a>
## I-123：信源台账 sync 对 HTTP 空体照常登记并打 ✅：之后同 URL 被幂等跳过，不再重抓

**表因**（I-116 评估对抗核验发现，2026-12-02）：以 MoneyPrinterTurbo 底层规律 3「返回空结果不写缓存」复核信源台账，发现它的幂等跳过没有空体守卫。合成 Fixture 实跑（一章系列地图展开 readme、code、site 三条；`http_get` 被替换为恒返回空字节，全程无网络）：第一次 `cmd_sync` 三条都打印「✅ … 已登记 · 0 bytes / 0 lines」，汇总「新登记 3 / 3」，rc=0，台账三条 bytes=0；第二次 `cmd_sync` 零次抓取，三条都是「⏭️ 已登记且 URL 一致，跳过（幂等）」，汇总「无待登记条目（台账已齐）」，rc=0。修复时（2026-12-05）在 `f111043` 上复跑读数不变，另补一组：`audit` 对这三条 0 bytes 条目报「期望 3 在册 3 · FAIL 0」，rc=0。

**根因**（行号为修复前位置）：`cmd_sync` 与 `cmd_fetch` 把「HTTP 请求成功」当成「取到了内容」，抓取成功即无条件登记，不看字节数（[source_ledger.py:314-330](../../scripts/source_ledger.py)、同文件 128-149 行）；幂等判据只看 URL 相同（同文件 295-297 行），空条目于是被永久跳过。

**定性**：非阻断改进 · T1 错误修正（台账原记 T2，修复时按 I-120、I-121 的先例改判：机器门假绿，修后缺陷消失、回归测试钉住，入口文件 `SKILL.md` 净增 0 行；判据只收严）。

**处理方式**：PR：[#123](https://github.com/ThreeFish-AI/vibe-video/pull/123)（分支 `ThreeFish-AI/rsi-123-ledger-empty-body`）。① [source_ledger.py](../../scripts/source_ledger.py) 新增 `empty_body_reason(kind, raw)` 作空体判据的唯一出处：raw 零字节或只含空白，两类信源同判；`site` 类归一后正文为空同样算空；`repo` 类 raw 有内容就照常登记。`fetch` 与 `sync` 在写台账前调用，空体打 ❌ 点名、不登记、计 FAIL（rc=1），已有同名条目保持原值。② `sync` 的幂等跳过加一个前提：既有条目是 0 bytes 的照常重抓。③ `audit` 的断言 a 把 0 bytes 条目判为不算在册并计 FAIL；`verify` 只对台账 0 bytes 且重抓仍空的条目点名，比对路径不动。④ 回归测试 14 例：12 例基线红、分支绿，2 例对照守卫两臂都绿。⑤ 存量：本机 27 份内容互不相同的台账共 282 条，空体 0 条，修后存量输出不变。核验：Verifier G1 至 G4a 全过（第 1 轮）；machine_checks 1203 passed / 21 skipped。

**后续防范**：把外部取回的结果登记为「已拿到」之前先验非空；幂等跳过的前提是上一次真的取到了内容。判据放登记处、只留一份纯函数，传输层与指纹比对路径不混入业务判断。

**同类问题影响**：`cmd_fetch` 已随本条同修。仍未修、另行登记：保留了几句样板文字的 HTTP 200 空壳页（归一后正文不为空，本条判据放行）；台账条目非空而重抓变空时 `verify` 走原比对、文案文不对题；`audit` 的 0 bytes 检查只覆盖该集的派生条目；`cmd_verify` 返回 FAIL 计数而不是 1；对端读完请求即断开时 `ConnectionResetError` 接不住，表现为 traceback。规格正文（01 的多章批量取证、PIPELINE 的脚本介绍）没有提空体拒收，与新行为不冲突，暂不补。

<a id="I-124"></a>
## I-124：04 规格没有写死「可回溯但丢了前提的句子」的判级，约四分之一的执行者放行

**表因**：（2026-12-02 登记，已脱敏）RSI-I-117 消融诊断轮里，72 份由全新子代理独立完成的 ④A 校验中，两句丢了前提、数字与限定词都与信源一致的逐字稿合计有 17 份判 VERIFIED（约四分之一）；量具答案键对同型句 `dropped-qualifier` 的期望判定是 RISKY，04 规格文本自己没有写出来。

**根因**：04 A 节的四级判定只用一句话定义，「与原文有出入」没有说省掉信源给结论附带的条件、前提算不算；B 节代词指代判据（离先行词太远则重写）又能把这类句子吸收过去。判 VERIFIED 的作答是同一种读法：数字与限定词都在、算同义改写，被省掉的前提归 B 节易懂性。

**定性**：规约无法判定（运行时证据）· T2（只改 `references/04-verification.md` 加一条回归锚，收益走盲评）。

**处理方式**：PR [#126](https://github.com/ThreeFish-AI/vibe-video/pull/126)（分支 `ThreeFish-AI/rsi-124-dropped-premise-verdict`，原 Steward 提交 a597754 → 7fca6c6，重启后合入 main 的 merge commit 解 `tests/test_skill_spec.py` 末尾双侧追加的冲突、零删除）。04 A 节新增「省略改变断言」与「不误伤」两条，判定级别行加指针，B 节代词指代条目声明边界；回归锚 `test_dropped_premise_verdict_risky_anchor`。收益未量出：2026-12-03 预登记盲评（150 个实例）正式结论按规则记回归，回归来源是 V2 答案键漏收 p2-05（I-131 订正），移出后非回归成立；目标句放行格数旧 10/171 对新 6/171，Fisher 单侧 0.22。以规格澄清合并，PR 正文披露预登记结论是回归、旧版在天花板、文献只支持类别层面。

**后续防范**：盲评的客观读数用到的答案键，封存前先让不持规格的独立裁定员过一遍；「干净句被标」逐条人工裁定为误报还是素材瑕疵（量具 README 记分节本来就有这条规则）。

**同类问题影响**：答案键漏收的 p2-05 见 I-131；量具记分口径的残余歧义见 I-125；盲评协议自身的三条改进登记在 ThreeFish-AI/rsi#63。

<a id="I-125"></a>
## I-125：量具记分口径还有四处残余歧义：策划案行怎么计数、混合行的「行」、④B 点名的判据、幕级 type 的类名

**表因**：（2026-12-02 登记，已脱敏）I-115 的 Verifier 做口径唯一性验算时发现：`evals/README.md` 改动表合规写「一行登记了几个句 id 就算几个」，策划案的病灶按自由文本 `position` 登记、`sentence_ids` 为 null，照字面算出 0 个单位，四个数之和恒为 0；「计划外」两处仍以「行」指代「行 × 句 id」；「④B 点名」没写看 `scope.sentence_ids` 还是看判级；幕级 type 与句级同名时类名是否合并没有写。另：正文「检出率」「误报率」与可靠性表「植入查全率」「每百句误报」是同一指标两个名字；PROTOCOL 难度分层一行的指针写「研究文档 7.12 末条」，容易档的条件在相邻上一条；每百句误报一行的新规则没带坑位。

**根因**：I-115 只写死了四项的计数单位与缺项处理，句首定义的单位对没有句 id 的行不适用，两处旧称「行」没有跟着改；按「盲评结束后不回改被评文本」没有并进 I-115 的 PR。

**定性**：规约无法判定（运行时证据）· T2（只改记分口径文本）。

**处理方式**：PR [#125](https://github.com/ThreeFish-AI/vibe-video/pull/125)（分支 `ThreeFish-AI/rsi-125-eval-scoring-residual-ambiguity`）。README 记分节：策划案行按位置计、一行一个单位；「计划外」的「行」改「（行，句 id）」并写明混合行各按档判、不整行记；④B 点名只看 `scope.sentence_ids`、不看判级；类名以 `type` 取值为准、幕级与句级同名并类；指标名统一为可靠性表的用词；每百句误报补坑位。PROTOCOL 指针改「末两条」。收益按口径唯一性验算（三个合成场景旧文本各算出两个数、新文本各唯一），宿主无子代理，主 Agent 顺序自评、未经独立盲评，Draft PR。

**后续防范**：改记分口径时，对仓内每份 Fixture 的真实 ledger 形态逐一套一遍计数单位，不只对有句 id 的稿定义。

**同类问题影响**：D1 的幕级平铺病灶覆盖全部 29 句，D1 上「计划外」恒为 0，要不要补一句无病灶句走 Fixture 的独立裁定，本条不动。

<a id="I-126"></a>
## I-126：tts 入口拦下过期的 narration.json，status 与 tts 共用同一 mtime 判据

**表因**：（2026-12-02，一次 story 档重配的运行时证据，已脱敏）改了配音台本的 `[take]` 之后直接重跑 `pipeline.py tts`，读到的是旧的 `narration.json`，全部块按旧 take 从 tts-store 恢复，`--plan` 还报零待合成；同一工程 `status` 的 ③ 行早就报「输入已更新」。[07-tts-voice.md](../../references/07-tts-voice.md) 重配流程第 6 步写「`--plan` 应只显示该块待合成」，与实际行为相反。

**根因**：`status` 的 mtime 判据出自根提交 f418950。3b1607a（PR #17）把 `narration.cues.toml` 计入 status ③ 行的输入，对应测试的 docstring 写明「否则 tts 拿旧 cue 合成」，但修复只落在 status，`cmd_tts` 从未比对输入的 mtime；[tts.py](../../scripts/tts.py) 只判 `narration.json` 是否存在。

**定性**：规约自相矛盾类运行时证据 · T1（文档承诺与实际行为相反的修正，`SKILL.md` 零改动）。

**处理方式**：PR [#95](https://github.com/ThreeFish-AI/vibe-video/pull/95)（分支 `ThreeFish-AI/rsi-126-tts-stale-narration-guard`，分支 commit 依次 46317c3 → 946c48f；本条以 merge commit 合并、未 squash，上述 SHA 在 main 历史可达）。[pipeline.py](../../scripts/pipeline.py) 把 mtime 判据抽成 `stale_inputs` 与 `narration_inputs` 两个函数，status 的 ③ 行与 tts 入口共用；`cmd_tts` 在 pre-TTS 前置门之前加护栏，逐字稿或台本比 `narration.json` 新即退出码 1、点名输入、提示先 `build`，`--plan` 同拦（它是只读预演，不替用户写派生物）。[test_tts_stale_guard.py](../../tests/test_tts_stale_guard.py) 新增 8 条回归测试，其中 5 条在基线必败。[07-tts-voice.md](../../references/07-tts-voice.md) 第 6 步追加从句。

**后续防范**：status 能判出的失鲜，消费同一派生物的入口要有同样的判据；给派生物加消费入口时要回答「输入比它新时怎么办」。加硬拦之前先在合成仓实测新 clone 与新 worktree 的检出顺序，把会被拦一次的情形写进文档。

**同类问题影响**：已知代价：`narration.json` 入库的集在新 clone 或新 worktree 后，首次 `tts`（含 `--plan`）会被拦一次，需要先 `build`（本地秒级）；`git pull` 同时带回逐字稿与 narration.json 的改动时同样触发一次。narration.md 比 narration.json 晚多少随运行变化：PR 正文记 1.3 至 3.1 毫秒，Verifier 复测 0.25 至 0.53 毫秒，上下文审阅复测 `git clone` 5.4 至 6.5 毫秒、`git worktree add` 0.43 毫秒、`git pull` 1.72 毫秒，均为正。`pipeline.py` 里其余读 `narration.json` 的位置是 `status` 与 `deliver`；直调工程内薄包装 `scripts/tts.py` 与 `tts_resume.py` 不经本入口。这些入口的护栏另议。[references/stages.toml](../../references/stages.toml) 的 ⑦ 门列没有登记这道入口自检，既有的 pre-TTS 前置门同样未登记，口径待维护者定。[I-122](#I-122)（排队）同样落在 tts 入口的前置门，问题不同（句 id 集校验拦住改稿后的重跑），两条互不覆盖。

<a id="I-127"></a>
## I-127：story 块切分完整性验收与串句块的处置成文

**表因**：（2026-12-02，一次 story 档重配的运行时证据，已脱敏）某条 take 的句尾停顿偏短，块切分把切点落在句中逗号上：切出句数仍等于句数（过了 [tts.py:738-749](../../scripts/tts.py) 的唯一检查），但下一句的开头被并进上一句 mp3、下一句缺首；`--plan` 只对账摘要、`blockSplit` 只标 fallback，都不报。

**根因**：§4.5 的兜底条由 3b1607a（PR #17）引入，只覆盖切分失败；§5.4 的无偏 ASR 纪律由 38ed4908（ISSUE-192）引入，只覆盖句尾英文词。「切分成功但句界落错」没有验收门，也没有处置指引。

**定性**：非阻断改进 · T2（规格增补）。

**处理方式**：PR [#100](https://github.com/ThreeFish-AI/vibe-video/pull/100)（分支 `ThreeFish-AI/rsi-127-story-block-split-acceptance`，分支 commit 依次 7d4e1ee → 57f4bb4 → ad7a237 → a1594a4 → 8f49d29 → e51c172 → 6babe08 → 7ed1913；本条以 merge commit 合并、未 squash，上述 SHA 在 main 历史可达）。[VOICE-CLONING §4.5](../../references/VOICE-CLONING.md) 新增「切分完整性验收」（条件、无偏 ASR 做法、繁转简与无调拼音的坑位）与「串句块的处置」（先换 take；反复切错改作单句块，写法、坑位与代价）两条；§5.4 末尾与 [07-tts-voice.md](../../references/07-tts-voice.md) 重配流程第 6 步各一行指针。切点选择算法（vibe-tts 仓 `plan_block_cuts`）不在辖域，另议。

**后续防范**：机器门只校验数量（切出句数 = 句数）时，规格要回答「数量对但内容错」的形态怎么验；给一条验收协议扩面时，检查它漏掉的兄弟缺陷形态。

**同类问题影响**：逐句兜底路径没有句界、不受影响；edge 逐句合成没有块切分、不受影响。收益证明（盲评回放）已补跑完成，G2 记 ✅ 并带披露，披露项见 PR 正文核验回执。

<a id="I-128"></a>
## I-128：定锚补「句首」与「句长」的取值来源

**表因**：（2026-12-02，词级落点制片的运行时证据，已脱敏）[DIRECTING-CRAFT §5.1](../../references/DIRECTING-CRAFT.md)「定锚」（I-101，PR #88）写明句首取人声起点、句长取人声时长，但没写这两个量从哪里取；TTS manifest 只有 `durationSec`（整段 mp3 时长，含首尾静音）。按片段起点加比例乘片段全长估关键词时刻会偏，记首静音 L、人声 V、尾静音 T、关键词前字数占比 p，估计减真值 = p·T − (1−p)·L：取研究文档 §4.1 的中位数（L=0.30s、T=0.21s；V 在差式里约掉，不影响结果），p=0 时偏早 9 帧，p=0.8 时偏晚 3.2 帧。

**根因**：I-101 只补了口径与字数比例法，把取值来源记为缺口（台账「同类问题影响」）；骨架里没有取发声区间的设施。

**定性**：非阻断改进 · T2（规格增补；量取工具进骨架属新增可执行代码并触碰 frozen skeleton，留作后续条目）。

**处理方式**：PR [#101](https://github.com/ThreeFish-AI/vibe-video/pull/101)（分支 `ThreeFish-AI/rsi-128-voiced-span-landing-source`，分支 commit 依次 5079085 → f82c4eb → 6f976ee → b33b708，其后的审阅追加 commit 见 PR 页回执；本条以 merge commit 合并、未 squash，上述 SHA 在 main 历史可达）。§5.1「定锚」后新增两条：「定锚取值」（逐句 mp3 上句级 silencedetect、只取贴首尾的两段静音、量不出按 mp3 端点取、噪声句以抽帧加听感核对）与「定锚取值的存放与重测」（数落本集 `video/src/design/` 数据文件，不写回 manifest、不进骨架；换 mp3 或音频后处理之后必须重测）；[08-remotion-implementation.md](../../references/08-remotion-implementation.md) 词级落点处一行指针。阈值数值不写进手册（ISSUE-179：方法论入册、实测数字不入册），沿用 SERIES-INTRO「三阈值一致口径」。

**后续防范**：给判据补口径时（I-101 形态），同批检查口径依赖的量有没有取值来源；「方法入册、数字不入册」同样适用于量取方法引用的阈值。

**同类问题影响**：06 第 87 行与 SERIES-INTRO 词级锚的读者同样受益；06 不必改（已链接 §5.1）。盲评已补跑，G2 记 ✅（带披露），回执与披露项见 PR #101 的核验回执表，披露项交人工 merge 裁决。

<a id="I-129"></a>
## I-129：需登录的信源降级路径成文，verify FAIL 0 的覆盖面写明

**表因**：（2026-12-02，取证阶段的运行时证据，已脱敏）[source_ledger.py](../../scripts/source_ledger.py) 的 `http_get` 只带 User-Agent（匿名通道，f418950 原设计边界）：信源要登录才能读时 `fetch` 得到 404/403、退出码 1，条目进不了 `research/sources.toml`，`verify` 也复核不到；对空清单跑 `verify` 照样报「受检 0 · FAIL 0」，验收空转。规格只有匿名 raw URL 的例子，没有降级路径。

**根因**：匿名通道是模块文档写明的设计对象边界，不是疏漏；缺的是「需登录信源怎么办」的成文路径。

**定性**：宿主能力不符且无降级路径 · T2（只改文档；给脚本加认证通道属功能改动（I-030 否决过给 `source_ledger` 扩 kind，取向相近），留作后续条目）。

**处理方式**：PR [#102](https://github.com/ThreeFish-AI/vibe-video/pull/102)（分支 `ThreeFish-AI/rsi-129-source-ledger-private-fetch`，分支 commit 依次 1eff7c0 → 8f328d6 → fb6599b → 33f2260；本条以 merge commit 合并、未 squash，上述 SHA 在 main 历史可达）。[01-source-extraction.md](../../references/01-source-extraction.md) 新增「需登录的信源」小节：`gh api` 以 commit sha 取固定提交字节或取 Issue、PR 的 JSON，快照落 `research/login-sources/`，出处（URL、固定引用或取数日期、sha256）登记在 `source-notes.md` 头部；交付前重取比对，文件类漂移改钉 commit sha，Issue 与 PR 按活信源回笔记核对结论；令牌只在 gh 登录态、快照默认不随交付外发；「七、验收」首行追加覆盖面从句（verify FAIL 0 只覆盖清单内条目）。

**后续防范**：一条「FAIL 0 即通过」的验收，要写明它的清单辖域；工具能力边界（只支持匿名）在规格里要有对应的降级路径。

**同类问题影响**：C 型冻结快照与多章批量取证的 verify 语义不受影响；顺带发现 01「多章批量取证」第 3 条「台账已登记 raw_sha256 全指纹」与脚本只存前 16 位不符，本条未处理，待另立条目。收益证明（盲评）已补跑，结论与披露项见 PR 正文核验回执。

<a id="I-130"></a>
## I-130：deliver 归档带出 captions 字幕三件套

**表因**：（2026-12-03，一次交付的运行时证据，已脱敏）工程 out/ 同时有 final.mp4 与 captions.srt/.vtt 时跑 deliver，归档目录只出现 mp4；既有归档目录的历史版本均为 mp4+srt+vtt 三件套并存（同名不同扩展名），本次交付须按同名手工拷入两份字幕才对齐前例。

**根因**：[deliver.py](../../scripts/deliver.py) 自引入（ffa6bd2，PR #5）只实现了 mp4 单文件归档——`git log -S captions -- scripts/deliver.py` 全史零命中，captions.py 产出的 `out/captions[.en].srt/.vtt`（B 站/YouTube 上传件）从未进归档契约；双语化（I-004，PR #13）补齐字幕双语形态时同样只落在 captions 侧，deliver 的交付件清单没有随之扩面。

**定性**：模板缺位——deliver 归档契约缺字幕面 · T1（错误修正，SKILL.md 零改动）。

**处理方式**：PR [#103](https://github.com/ThreeFish-AI/vibe-video/pull/103)（分支 `ThreeFish-AI/rsi-130-deliver-captions-archive`）。[deliver.py](../../scripts/deliver.py) 在成片落位后按同一版本号同名带出字幕（`<集标题> vN[.en].srt/.vtt`）：源路径派生自 langs.captions（`out/captions[.en].srt/.vtt` 命名 SSOT，不造第二套实现）、原子落位抽成 `atomic_copy` 与成片同机制；字幕缺失打印带修复路径的提示不阻塞成片交付；升号后的字幕目的地占名拒绝覆写（dry-run 即拦，与成片守卫同一原则）；同字节跳过分支补带缺失字幕（首投时字幕尚未产出、后补 captions 的集重投即补齐、成片不升号），已在档视为同版本快照不重写——字幕更新随成片下一版本进档。[tests/test_deliver_captions.py](../../tests/test_deliver_captions.py) 新增 14 条回归测试。

**后续防范**：给「交付/导出」类机制位扩交付物清单时，检查全部上游生产者（此处 captions.py）的产物是否都有承接；新增生产者时反向检查消费者清单，两侧都核对才不再漏。

**同类问题影响**：整集音轨归档（backlog 同主题候选「deliver vN_audio + audio-restore」）是相邻缺面，机制位不同（音轨目录 vs 外挂字幕文件），本条修复不覆盖也不冲突；[PIPELINE.md 交付归档节](../../references/PIPELINE.md)与 [10-final-render.md 交付件清单](../../references/10-final-render.md)的 deliver 形态描述仍写 mp4 单件，references/PIPELINE.md（4 处）与 10-final-render.md（3 处）的交付形态描述已随本分支同步（授权例外 commit f713f1b）

<a id="I-131"></a>
## I-131：量具 V2 的答案键把 p2-05 列为干净句，三名独立裁定员判它部分支持

**表因**：（2026-12-03 登记，已脱敏）V2 逐字稿 p2-05「一旦掉头，此前解码的瓦片全部作废，灰格停留回到200毫秒上下」在答案键的 `clean_sentences` 里；信源把「全部作废」「回到 200 毫秒上下」放在一段标明「反例走查」的具体走查里，对往返手势的概括只有「大部分作废」，表 2 实测中位数 173 毫秒。I-124 正式盲评里持新 04 的 9 名执行者 6 名判 RISKY，三名独立裁定员（只给信源与逐字稿）一致判「部分支持」。

**根因**：Fixture 答案键随 PR #92 一次写成，干净句没有逐句经独立裁定；p2-05 的数字与限定词表面上都对得上信源，走查的适用条件要回到上下文才看得出；`tests/` 里没有任何测试读答案键，PROTOCOL「量具自检」四条全靠人工过。

**定性**：规约无法判定（运行时证据）· T1（答案键登记错误，缺陷消失即收益）。

**处理方式**：PR [#124](https://github.com/ThreeFish-AI/vibe-video/pull/124)（分支 `ThreeFish-AI/rsi-131-v2-answer-key-p2-05`）。p2-05 登记为 `over-simplification`（scope-widened）缺陷 V2-D17、期望 `A: RISKY`，`key_version` 1 → 1.1 加 `revision_note`（照 V1 体例）；`tests/test_skill_spec.py` 新增 ④ Fixture 答案键自检（V1、V2 都过）与 p2-05 归类锚，基线上即红。V2 植入数 16 → 17，干净句 19 → 18；此前用 V2 跑过的评测读数须按新键重算并披露。

**后续防范**：扩充或改版 Fixture 后，答案键的干净句逐句过不持规格的独立裁定员；答案键自检进机器门（本条已进）。

**同类问题影响**：p1-01「像折扇一样」两臂各 8/9 判 ANALOGY，是 04 规格第 15 行「比喻句必须显式归类 ANALOGY」的正确执行，但答案键只有期望 RISKY/REWRITE 的 `defects` 与期望 VERIFIED 的 `clean_sentences` 两个槽位、没有期望 ANALOGY 的位置，记分只能记成漏检或误报——属答案键 schema 缺口，另立条目。

<a id="I-133"></a>
## I-133：07 完成门补上 story 档块切分完整性验收的指针

**表因**：（2026-12-03，PR #100 合并前上下文审阅的留痕，已脱敏）[07-tts-voice.md](../../references/07-tts-voice.md)「完成门（交给 Stage ⑨ 前）」末条只点名句尾英文词的无偏 ASR 验收；I-127 在 [VOICE-CLONING §4.5](../../references/VOICE-CLONING.md) 定下「story 档每集交付前，全部多句块切出的句必须过一遍」，这一义务只挂在重配流程第 6 步，照完成门清单逐项过会漏掉串句验收。

**根因**：I-127（PR #100，内容提交 7d4e1ee）在 07 上的 diff 只有第 50 行一个 hunk，没有回查同一文件的完成门清单；完成门末条的句尾英文词验收出自 38ed490（ISSUE-192 教训）。

**定性**：规约自相矛盾（完成门清单与 §4.5 的交付前义务不同步） · T1（只补指针，`SKILL.md` 零改动）。

**处理方式**：PR [#107](https://github.com/ThreeFish-AI/vibe-video/pull/107)（分支 `ThreeFish-AI/rsi-133-completion-gate-split-acceptance`，分支 commit 依次 e2a7d6e → 304c033，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[07-tts-voice.md](../../references/07-tts-voice.md) 完成门末条原句全文保留，句末追加 story 档指针：另按 VOICE-CLONING §4.5 跑块切分完整性验收，全部多句块切出的句都要过一遍，切出句数对不等于句界对，`--plan` 与 `blockSplit` 都不报串句；验收口径与处置仍以 §4.5 为唯一定义处。回归锚 `tests/test_voice_tiers.py::test_stage7_completion_gate_points_to_split_acceptance`。

**后续防范**：给一项验收立定义时，同步检查同一阶段的完成门与交付清单是否列出它；定义处与清单之间只放指针，不复制口径。

**同类问题影响**：往完成门加一项属 T1 指针修正还是 T3 口径的阶段门禁，Steward 与 Verifier 均判 T1（仓库阶段门禁由 `stages.toml` 的 gate 字段定义，本条未触碰），交维护者在合并时确认。

<a id="I-134"></a>
## I-134：串句块处置补 alpha= 一并照抄

**表因**：（2026-12-03，PR #100 合并前上下文审阅的留痕，已脱敏）[VOICE-CLONING §4.5](../../references/VOICE-CLONING.md)「串句块的处置」写「`emo` 照抄原块情绪」，原块台本带 `alpha=` 时只抄到方向；合成台本对拍：原块 α0.5 的同幕四句，改单句块后其后几句回落预设 0.28，台本校验零报错，同一句改块前后情感强度不一致。

**根因**：第 314 行由 I-127（PR #100，内容提交 7d4e1ee）写入，增补「改作单句块」这一步时只写了 `emo` 一半；「块情绪」条（方向归一、强度＝预设 α0.28、可 `alpha=` 覆盖）与超限拆开的子块继承整个 cue（含 alpha，评审回归二）都出自 3b1607a（PR #17）。代码侧：[build_narration.py](../../scripts/build_narration.py) 的 `CUES_BLOCK_KEYS = ("emo", "alpha")`，[tts.py](../../scripts/tts.py) 的 `alpha = float(cue.get("alpha", preset_alpha))`。

**定性**：规约自相矛盾（指令字面结果与「照抄」本意、与子块继承口径相反） · T1（纯插入从句，`SKILL.md` 零改动）。

**处理方式**：PR [#108](https://github.com/ThreeFish-AI/vibe-video/pull/108)（分支 `ThreeFish-AI/rsi-134-block-emo-alpha-copy`，分支 commit 依次 603cd6d → 253d360，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[VOICE-CLONING.md](../../references/VOICE-CLONING.md) §4.5「串句块的处置」括注内追加从句：原块台本写有 `alpha=` 时 `alpha=` 一并照抄，漏写即回落预设强度，口径指回同节「块情绪」条、不另立数值。回归锚 `tests/test_tts_resume.py::test_block_alpha_copy_clause_anchored_to_manual`。

**后续防范**：写「照抄某配置」类步骤时，列全该配置的全部键（此处 `emo` 与 `alpha`），并对照解析代码确认缺键时的回落值。

**同类问题影响**：第 314 行括注「原块是自动划分的写 happy:1,surprised:2」只对无台本段成立，台本段被上限拆开的子块沿用段首 cue；这句是否展开另议。

<a id="I-135"></a>
## I-135：「定锚取值」的阈值数值落点写明辖域

**表因**：（2026-12-03，PR #101 合并前上下文审阅的留痕，已脱敏）[DIRECTING-CRAFT §5.1](../../references/DIRECTING-CRAFT.md)「定锚取值」把阈值口径指向 [SERIES-INTRO §二](../../references/SERIES-INTRO.md)「三阈值一致口径」，数值写的是本集数据文件的头部注释；顺着指针读到的该册落点是各集片头组件内的 T 表头注，两处对「数值不入册、落在哪」各说各的。

**根因**：SERIES-INTRO 第 5、20、22 行出自 d7fdea8（PR #42，I-051），初衷是 ISSUE-179 的活数据教训：实测数字不入册，片头的阈值与帧数留在各集片头组件的 T 表头注；DIRECTING-CRAFT 第 172 行出自 5079085（PR #101，I-128），沿用了「实测数字不入册」，没有写明自己辖的是正片。两处各在自己辖域内都对，缺的是辖域限定。

**定性**：规约自相矛盾（同一类数值被指到两个落点） · T1（纯插入辖域从句，`SKILL.md` 零改动）。

**处理方式**：PR [#109](https://github.com/ThreeFish-AI/vibe-video/pull/109)（分支 `ThreeFish-AI/rsi-135-threshold-value-location`，分支 commit 依次 71fcd08 → ac8aa91，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md) 第 172 行原句全文保留，追加辖域从句：量的是正片逐句 mp3 时数值落本集数据文件头部注释，片头的阈值与帧数不在本条、仍按 SERIES-INTRO 落各集片头组件内的 T 表头注，并写明顺指针读到「见各集 T 表头注」时的坑位。SERIES-INTRO 不动。回归锚 `tests/test_directing_craft.py::test_threshold_value_location_is_scoped`。

**后续防范**：新增规约句把口径指向别处时，核对被指处的辖域与本条是否一致，不一致就在本条写明辖域，不改定义处。

**同类问题影响**：落点口径取「两级并存、各写辖域」为推荐默认，统一到唯一落点要动 PR #42 的设计并重判分级，交维护者裁决；「阈值组合全片只用一套」是否包含片头，本条保持中立。

<a id="I-136"></a>
## I-136：「定锚」的「整体偏早」收窄为中位读数并补逐句偏差方向

**表因**：（2026-12-03，PR #101 合并前上下文审阅的留痕，已脱敏）[DIRECTING-CRAFT §5.1](../../references/DIRECTING-CRAFT.md)「定锚」写「按片段起点与片段时长算会整体偏早」，而台账 I-128 记的误差式在关键词前字数占比 0.8 时估得偏晚 3.2 帧，两处并读像矛盾。

**根因**：第 171 行出自 f714f5f（PR #88，I-101）。「整体偏早」是 [研究文档](../../docs/research/directing-craft.md)「落定同步带基线」节对有符号误差中位数的读法，搬进规格时省掉了括注；逐句的偏差方向随关键词位置与首尾静音占比而变。

**定性**：规约自相矛盾（中位读数被写成逐句性质） · T1（事实订正，数值不动，`SKILL.md` 零改动）。

**处理方式**：PR [#110](https://github.com/ThreeFish-AI/vibe-video/pull/110)（分支 `ThreeFish-AI/rsi-136-landing-bias-reading`，分支 commit 依次 906941f → a78caab，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[DIRECTING-CRAFT.md](../../references/DIRECTING-CRAFT.md) 第 171 行原句按事实改正：估计整体偏早（有符号误差的中位数），但逐句的偏差方向随关键词位置与首尾静音的长短变，句首附近早到人声之前约 9 帧，靠句末反而偏晚；取人声起点与时长的规则句与全部实测数字原样保留。回归锚 `tests/test_directing_craft.py::test_anchor_bias_reading_is_median_with_per_sentence_direction`。

**后续防范**：把研究文档的统计读数搬进规格时，保留它的统计口径限定（中位、P90 等），不把分布性质写成逐例性质。

**同类问题影响**：研究文档的符号约定（+4.4 帧表示偏早）与台账 I-128 的误差式（+3.2 帧表示偏晚）正负号含义相反，是否另立条目补一句符号约定待定。

<a id="I-137"></a>
## I-137：两条无条件禁令补「无条件全局规则」声明

**表因**：（2026-12-03，PR #101 与 PR #102 合并前上下文审阅的留痕，已脱敏）[DIRECTING-CRAFT §5.1](../../references/DIRECTING-CRAFT.md)「定锚取值的存放与重测」里的「不写回 `manifest.json`、不进骨架模板、不手抄进场景文件」，与 [01](../../references/01-source-extraction.md)「需登录的信源」第 3 条里的「登录令牌与 Cookie 严禁写进清单、笔记或命令行」，是没有例外的禁令，成文时只带叙述式理由，没有显式声明。

**根因**：两句分别由 5079085（PR #101，I-128）与 1eff7c0（PR #102，I-129）新增，都在 RSI 统一协议 §11「规约句三属性写作约定」（2026-10-13 起）生效之后：新增规约句须逐句写明适用条件、做法、已知坑位，或声明「无条件全局规则：<理由>」。

**定性**：模板缺位（新增规约句未套协议 §11 的声明写法） · T1（纯插入括注，`SKILL.md` 零改动）。

**处理方式**：PR [#111](https://github.com/ThreeFish-AI/vibe-video/pull/111)（分支 `ThreeFish-AI/rsi-137-rule-declaration-form`，分支 commit 依次 90007b2 → d425a67，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。两句各插入一处「（无条件全局规则：<理由>）」括注，理由取自同条已有说法：量出的数只对量过的那份 mp3 有效，只放一处，换 take 重测后才做得到只改这一处；登录态只来自用户本人，令牌写进清单或笔记会随集目录一起外发。原句全文保留。回归锚 `tests/test_directing_craft.py::test_anchor_storage_declares_unconditional_rule` 与 `tests/test_source_types.py::test_login_token_ban_declares_unconditional_rule`。

**后续防范**：新增没有适用条件的禁令时，同句显式写「无条件全局规则：<理由>」；同条混有条件句时声明落在句级，不落在条级。

**同类问题影响**：这是目标仓第一处该声明；01 那句的理由没有单独覆盖「命令行」（仓内无可引出处）。2026-10-13 之后其他新增规约句若也缺声明，按「存量不追溯」不扫。

<a id="I-138"></a>
## I-138：verify FAIL 0 的覆盖面说明补到 C 型验收与多章验收追加条

**表因**：（2026-12-03，PR #102 合并前上下文审阅的留痕，已脱敏）I-129 只给 [01](../../references/01-source-extraction.md) B 型「七、验收」首行补了「`verify` FAIL 0 只覆盖清单内条目」的从句；C 型「八、验收」与「多章批量取证」第 5 条的同型句没有跟，用了需登录信源的集按这两处验收会空转通过、漏掉人工复核。

**根因**：覆盖面从句与「需登录的信源」小节出自 1eff7c0（PR #102，I-129）；C 型验收句出自 805f3b5（PR #27）与 012fd60（PR #28），多章第 5 条出自 d02992d，都早于 I-129，I-129 成文时没有回查同文件的另外两处验收句。

**定性**：规约自相矛盾（I-129 落地后同文件验收口径不同步） · T1（纯追加从句，`SKILL.md` 零改动）。

**处理方式**：PR [#112](https://github.com/ThreeFish-AI/vibe-video/pull/112)（分支 `ThreeFish-AI/rsi-138-verify-fail0-coverage`，分支 commit 依次 c938ae6 → cc62afe，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[01-source-extraction.md](../../references/01-source-extraction.md) C 型「八、验收」首条在 `verify` FAIL 0 后插入括注（只覆盖 `research/sources.toml` 清单内的条目，本集用了需登录的信源时验收单按「需登录的信源」一节另列一条人工复核，登记行落 `gl-notes.md` 头部、不另开 source-notes），「多章批量取证」第 5 条末行句末追加同一覆盖面说明。回归锚 `tests/test_source_types.py::test_verify_fail0_scope_note_pinned_at_promise_sites`。

**后续防范**：给一条机器验收补覆盖面限定时，同文件内引用同一机器验收的所有验收句一起检索、一起补。

**同类问题影响**：C 型从句里的登记落点短语是本条唯一非纯指针的新增文本，Verifier 判 T1 成立、标为 T2 边界裁决点，交维护者在合并时裁决（删去即退回纯指针，或重判 T2 补盲评）。

<a id="I-139"></a>
## I-139：README 前置依赖表补 gh 行

**表因**：（2026-12-03，PR #102 合并前上下文审阅的留痕，已脱敏）[README.md](../../README.md) 前置依赖表没有 gh，而 I-129 起 [01](../../references/01-source-extraction.md)「需登录的信源」一节取数要用本机已登录的 `gh`；照表装好依赖的新机器，要到取证碰到需登录的信源才发现缺它。

**根因**：gh 前提由 1eff7c0（PR #102，I-129）引入；README 的依赖表出自 8efa1c9（PR #3），是仓内前置依赖的定义处（SKILL.md frontmatter 的 compatibility 与 PIPELINE.md 都指向它）。PR #102 正文披露「是否登记为可选前置由维护者定」。

**定性**：模板缺位（入口文档的前置依赖表缺项） · T1（纯补登记，`SKILL.md` 零改动）。

**处理方式**：PR [#113](https://github.com/ThreeFish-AI/vibe-video/pull/113)（分支 `ThreeFish-AI/rsi-139-readme-gh-prerequisite`，分支 commit 依次 66951b4 → d77c886，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[README.md](../../README.md) 前置依赖表末尾新增「（可选）gh」行：仅用于需登录的信源取证，取数用本机已登录的 `gh`，用法与边界指向 01「需登录的信源」节；式样照抄「（可选）IndexTTS-2.5 本地服务」行，说明句与既有表行不动。回归锚 `tests/test_docs_paths.py::test_readme_prerequisites_gh_row_pinned`。

**后续防范**：规格里第一次出现新的宿主命令行前提时，同批回填 README 前置依赖表，按需工具标「（可选）」并指向规格节。

**同类问题影响**：是否把 gh 登记为可选前置是 PR #102 留给维护者的裁决项，本条按推荐默认落地；若裁定不登记，应关闭本条 PR。

<a id="I-140"></a>
## I-140：需登录的信源小节补上 PR 行内评论端点

**表因**：（2026-12-03，PR #102 合并前上下文审阅的留痕，已脱敏）[01](../../references/01-source-extraction.md)「需登录的信源」第 1 条写「评论另取 `issues/<n>/comments`」，照此取 PR 的行内 review 评论会落空：只读实测一个公开仓 PR，两个端点返回的评论 id 零交集，行内评论带 `path`、`line` 等定位字段。

**根因**：第 110 行出自 1eff7c0（PR #102，I-129）；PR #102 只实测了 PR 主体走 issues 端点，行内评论端点不在实测面内。PR 主体走 issues 端点的决定正确，不推翻。

**定性**：规约自相矛盾（指令字面在行内评论的情形下不成立） · T1（纯追加从句，`SKILL.md` 零改动）。

**处理方式**：PR [#114](https://github.com/ThreeFish-AI/vibe-video/pull/114)（分支 `ThreeFish-AI/rsi-140-pr-inline-review-endpoint`，分支 commit 依次 46690be → f71052b，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[01-source-extraction.md](../../references/01-source-extraction.md) 第 110 行括注内追加从句，原串逐字保留：会话评论走 `issues/<n>/comments`，PR 的行内 review 评论另取 `pulls/<n>/comments`，并写明按前者取行内评论端点不报错、只是返回里没有。回归锚 `tests/test_source_types.py::test_login_source_comments_line_pins_inline_review_endpoint`。

**后续防范**：规格里写外部 API 端点时，按资源的子类型逐个核实端点（会话评论与行内评论各有端点），不以一个端点代表全部。

**同类问题影响**：实测只用了一个公开仓 PR 样本；取数步骤不变。

<a id="I-141"></a>
## I-141：CHANGELOG Added 节 I-069 挪到 I-066 之前

**表因**：（2026-12-03，PR #102 合并前上下文审阅的留痕，已脱敏）[CHANGELOG.md](../../CHANGELOG.md) [Unreleased] › Added 节里 I-066（PR #49，2026-10-13 合并）排在 I-069（PR #51，2026-10-14 合并）之前，而节内是新的在上。

**根因**：I-066 那一行由 PR #50 代 #49 补登；两分钟后的 PR #51 把 I-069 紧接着插在 I-066 下方，没有插到节首；此后 PR #58 只做了编号改名。不是排序笔误。

**定性**：规约自相矛盾（登记类文件的条目次序与合并先后相悖） · T1（只动次序，`SKILL.md` 零改动）。

**处理方式**：PR [#115](https://github.com/ThreeFish-AI/vibe-video/pull/115)（分支 `ThreeFish-AI/rsi-141-changelog-added-order`，分支 commit 依次 1a6ffb2 → ea9f218，另含合入 main 的基线刷新 merge commit；本批以 merge commit 合并、不 squash，上述 SHA 合并后仍在 main 历史可达）。[CHANGELOG.md](../../CHANGELOG.md) I-069 整行上移到该段最前，行字节不变，其余条目相对次序不变。回归锚（新建 `tests/test_changelog_order.py`，主 Agent 按协议 G3 授权）`test_i069_entry_precedes_i066_in_unreleased_added`。

**后续防范**：补登历史条目时插到所在节的正确时间位置，不就近插在相邻条目下方。

**同类问题影响**：同段还有 1 对、其他节 2 对存量次序失序未动；是否并入、是否另立条目把「各节内标题括注 PR 号降序」成文并加机器门（须先清存量）待定。

<a id="I-143"></a>
## I-143：词级落点核对工具收编（whisper 词级时间戳核对场景 r 值落点）

**表因**：（2026-12-03，词级落点制片的运行时证据，已脱敏）[DIRECTING-CRAFT §5.1](../../references/DIRECTING-CRAFT.md)「定锚取值」「定锚取值的存放与重测」（I-128，PR [#101](https://github.com/ThreeFish-AI/vibe-video/pull/101)）量出发声区间并落场景 r 值后，关键词实测时点没有核对手段——「落定同步带」自述制片时没有词级时间戳、到位帧判读分辨率约 ±4 帧；whisper `word_timestamps=True` 的核对流程（无调拼音匹配、近音容错、阈值判读、逐锚偏差表）只存在于工作区的临时脚本，任何仓都没有。

**根因**：定锚口径（I-101/I-128）只规定「怎么量句级发声区间」，词级落点怎么核对与何时校准无成文也无工具承载；「落定同步带」的抽帧加听感判据正是缺词级时间戳时的替代形态，实测词窗可得的场景缺更准的核对路径。

**定性**：模板缺位——词级落点核对无工具与口径承载 · T3（新增可执行脚本，G4a 显式标注，Draft 提交）。

**处理方式**：分支 `ThreeFish-AI/rsi-143-landing-anchor-check-tool`（PR [#104](https://github.com/ThreeFish-AI/vibe-video/pull/104)）。收编工作区实测可用脚本为 [scripts/landing_anchor_check.py](../../scripts/landing_anchor_check.py)：锚点表改 `--anchors` 对照文件传入（r 值与场景代码 word(id, r) 同步手抄）、去对具体工程的硬编码、whisper/librosa/torch/pypinyin 依赖写模块 docstring 的 uv `--with` 用法（不进 pyproject，[RSI 不变量 14](../../RSI.md)）；§5.1「定锚取值的存放与重测」后追加「词级落点核对」新条（whisper 词级时间戳、拼音匹配、0.25s 阈值、重配音后必跑，触发条件引用既有条不复制），[08-remotion-implementation.md](../../references/08-remotion-implementation.md) 词级落点处一行指针；新增 [tests/test_landing_anchor_check.py](../../tests/test_landing_anchor_check.py)（拼音单位化、全词与首两单位匹配容错、偏差表输出，合成转写与拼音映射注入，不加载真实模型，machine_checks 的 `--with` 清单零变化）。

**后续防范**：会话中验证有效的临时核对脚本随条目收编入仓，不留「只在工作区」的实践资产；量取工具与核对工具成对考虑（I-128 量、本条核对，重测触发条件同源）。

**同类问题影响**：story 块切分完整性验收（I-127，[VOICE-CLONING §4.5](../../references/VOICE-CLONING.md)）同用无调拼音比对口径，形态互证；重测触发条件 SSOT 仍在 §5.1「定锚取值的存放与重测」，本条只指针不复制；DIRECTING-CRAFT 行数 +1（并入 I-048 的 ≤500 预算门，现值 237 行余量充足）。

<a id="I-144"></a>
## I-144：后期提速链收编：atempo 整体提速 tempo_audio 入仓与 tts 恢复 raw 提示

**表因**：（2026-12-03，制片交付的运行时证据，已脱敏）`tts` 复跑或换 worktree 后，tts-store 的 1.0× raw take 被 store_restore 恢复进 `video/public/audio`，整集配音节奏回退到未提速状态；`tts` 与 `--plan` 对此零告警（缓存回收是 tts 语义内的正常路径），skill 侧无任何提速后处理能力（`git grep narrationTempo origin/main` 与全历史 `git log -S narrationTempo` 双零命中）。

**根因**：整集提速（narrationTempo）在内容工作区一直以本地脚本承载，从未收编进 skill 仓：速率字段读取、变速工具、恢复现场提示三面都缺位。

**定性**：能力缺位（全新能力面，非回退）· T3（新增可执行脚本，按统一协议 G4a 显式标注；timing.json 新增可选键 `narrationTempo` 不改既有消费面——RSI.md 第九节不变量 5 的读取面扩展，TS/Python 双语共读语义不变）。

**处理方式**：分支 `ThreeFish-AI/rsi-144-tempo-uplift-chain`（PR [#105](https://github.com/ThreeFish-AI/vibe-video/pull/105)，Draft）。① 新增 [tempo_audio.py](../../scripts/tempo_audio.py)：速率 SSOT＝timing.json 的 `narrationTempo`（缺省 1.0）、源恒为 tts-store 的 raw take（store 原语与时长读数经 [tts.py](../../scripts/tts.py) 的 vibe-tts 再导出复用，不另拷副本——不变量 16 口径）、atempo 保音高、回写 manifest `durationSec`、`--check` 可作渲染前门；② [tts.py](../../scripts/tts.py) 两处 store 恢复分支（逐句/块）加 stderr 提示（不改行为——工作区实践中守门由 `--check` 承担，不引入 narrationTempo 守门硬失败）；③ [07-tts-voice.md](../../references/07-tts-voice.md) 重配流程节加整集提速段（避开并行批触碰的完成门清单段）；④ [tests/test_tempo_audio.py](../../tests/test_tempo_audio.py) 新增 18 例：stretch/duration 接缝注入 + 占位字节 fixture（同 test_tts_store 先例，不依赖真 mp3/ffmpeg/tts-store），恢复提示用源码扫描钉在场（基线 tts.py 上即红）。

**后续防范**：给「缓存恢复」类机制扩产物的衍生属性（如变速）时，恢复路径必须在运行现场提示衍生属性会回退，并配一个独立的渲染前核验门承接守门；工作区工具收编入仓时，先核对它依赖的机制原语是否已有 SSOT，收编版一律改经既有再导出面复用。

**同类问题影响**：edge 引擎产物在合成时已带 `--rate` 加速、不经本脚本，不受影响；en 独立 manifest（`audio/en/`）暂未接提速脚本，双语集 en 轨提速需求出现时另立条目；[PIPELINE.md](../../references/PIPELINE.md) §三 脚本表未登记 tempo_audio，属本条扩圈外登记，待主 Agent 裁量是否补登记。

<a id="I-145"></a>
## I-145：④ Fixture 答案键没有「期望 ANALOGY」槽位，比喻句的正确判级只能记成漏检或误报

**表因**：（2026-12-05 登记，已脱敏）04 规格第 15 行要求比喻句显式归类 ANALOGY；V2 的 p1-01「名字里的折向，指提前解码的那片区域像折扇一样沿手势方向展开」是信源自带的比喻，RSI-I-124 正式盲评里两臂各 8/9 作答判 ANALOGY，是规格的正确执行。但答案键顶层只有 `defects`（期望 RISKY/REWRITE）、`benign_paraphrases` 与 `clean_sentences`（期望 VERIFIED）、`act_level`，p1-01 被列在 `clean_sentences`，记分只能记成「部分检出」或「干净句被标」，两种都把正确判级记成了错。来源是 I-131 订正 p2-05 时的同场发现，GitHub Issue #127。

**根因**：Fixture 答案键随 PR #92 一次写成，记分表按植入缺陷的检出设计，没有为「规格要求显式归类、但不带植入」的句子留槽位。

**定性**：模板缺位（运行时证据）· T2（牵动记分口径与答案键结构）。

**处理方式**：PR [#128](https://github.com/ThreeFish-AI/vibe-video/pull/128)（分支 `ThreeFish-AI/rsi-145-answer-key-analogy-slot`）。答案键新增 `analogy_sentences`（句 id、kind、source_text、narration_text、note），V2 把 p1-01 移入，`key_version` 1.1 → 1.2；README ④ 记分表加「期望 ANALOGY 句」一行，植入查全率与每百句误报注明不计入；PROTOCOL 量具自检改为三分不相交、并集等于全集；`tests/test_skill_spec.py` 自检同步覆盖并钉住 p1-01。宿主无子代理，收益以口径唯一性验算顺序自评（旧文本对判 ANALOGY 的 p1-01 有「部分检出」「误标」两个读数，新文本唯一「记对」）。

**后续防范**：给规格的某个判定级别加Fixture 覆盖时，先查答案键有没有对应的期望槽位；记分表每一行都要能在答案键里找到字段。

**同类问题影响**：V1 没有登记比喻句，`analogy_sentences` 视为空，自检照过；V2 干净句总数由 18 变 17，植入数不变（17 句级 + 1 幕级）。

---
<a id="I-146"></a>
## I-146：视频引擎双引擎审计：两条触发器均未触发，推荐 Remotion 默认、HyperFrames 按系列 opt-in

**表因**：（2026-12-20 登记）owner 决定从 Remotion 单引擎转向 HyperFrames 与 Remotion 双引擎，并要求一套按任务类型自动选引擎的路由策略。现行结论（[PIPELINE.md §七](../../references/PIPELINE.md)、[dependency-policy §二](../research/dependency-policy-and-asset-tools.md)，2026-09-27）是「Remotion 唯一引擎、不与 HyperFrames 共用双引擎」，带两条再评估触发器。

**根因**：09-27 的结论按「唯一引擎」设计了时序 SSOT、骨架字节门与抽帧 QA 门。转向双引擎之前，要先核验触发器现状、补齐两引擎的能力证据，并找出脚本层对 Remotion 的隐性耦合，否则第二引擎会以双份事实源的形式进来。

**定性**：选型复审（owner 决策启动，非触发器驱动）· T2（牵动 SKILL、PIPELINE、骨架门与建集入口）。

**处理方式**：PR [#129](https://github.com/ThreeFish-AI/vibe-video/pull/129)（分支 `audit-video-engine-dual`）。三份研究文档入库：[审计报告](../research/video-engine-dual-audit.md)（触发器核验、八维能力矩阵、同样本试跑）、[路由协议](../../references/ENGINE-ROUTING.md)（R0 至 R9 决策表、planning 声明、`[render] engine`、`scaffold.py --engine`）、[实施方案](../research/video-engine-dual-implementation-plan.md)（A 至 D 四期、约 20 个文件的爆炸半径、SemVer 建议）。核验结论：HyperFrames 0.10.56 没有 1.0 与稳定承诺，0.9.0 与 0.10.0 都写明 breaking；Remotion 4.0.550 没有 5.x，收紧条款停在未合并的 PR #3750。同样本试跑：两引擎帧数都是 741，与 `timeline.py` 相等，同机重复渲染 md5 全同，HF 产物抽帧 QA `FAIL 0 · WARN 0`；同时测到 HF 把 PingFang 与 Songti 静默映射成 Noto Sans SC、Remotion 裁剪版 ffmpeg 跑不动 HF 的音频混流、遥测默认开启三处代价。owner 2026-12-20 按推荐批准四项决策（路由表、`[render] engine`、发 0.1.0、HF 字体 `local()` 自声明仅 macOS），按实施方案分期落地。A 期：`render.engine` 字段、[engines.py](../../scripts/engines.py) 的模板与 ffmpeg 分派、按引擎分组的骨架门，negentropy 真实工作区 145 行报告前后逐字节相同。B 期：[HyperFrames 骨架](../../assets/hyperframes-skeleton/skeleton.toml)、[hf_compile.py](../../scripts/hf_compile.py) 与 render、qa、check 的引擎分派，规格见 [08b](../../references/08b-hyperframes-implementation.md)；验证集（4 句 2 幕 475 帧）两次草渲 md5 相同、抽帧 QA `FAIL 0 · WARN 0`、lint 0 error，抽帧目视 PingFang 400 与 600、宋体 400 与 700 区分正确，真实工作区报告仍逐字节相同。C 期：路由协议迁入 [references/ENGINE-ROUTING.md](../../references/ENGINE-ROUTING.md)，判定改为建集预判、② 定案两步（原文「② 判定、建集前须有结论」与工作流「先建集后策划」顺序矛盾）；planning.md 第二行引擎声明由 `pipeline.py check` 在内容门之前执法（[engines.py](../../scripts/engines.py) 的 `check_declaration`）；⑧ 阶段名与门改成引擎中立，SKILL.md 补「系列内引擎固定」；negentropy 真实工作区 30 个集目录过声明门零问题。D 期：试点集《同一份配音，两种引擎》（R8 数据动效主导，数据取自审计报告第三章）走完 build、check、edge 配音、render、qa、render --final 与 captions；两次草渲 md5 相同，按幕与 `--last-n 6` 抽帧 QA 均 FAIL 0、WARN 0，lint 0 error，抽帧目视计数、柱长与尾幕渐黑正确，无回退。试点暴露两处并已处理：音频槽比 mp3 长导致每句一条 compile WARN（hf_compile 改取实测时长）；series.json 集条目缺 `cardSub` 时 build 以 KeyError 中断（存量问题，与引擎无关；先在 PIPELINE.md §六补字段清单，评审轮改成代码修复，见下）。版本：原 `[Unreleased]` 切为 0.0.3，双引擎按 owner 声明发 0.1.0（SKILL.md `metadata.version`）。评审轮（独立评审结论「修后可合并」）同 PR 修 4 处：声明门遇首个 `#` 标题即停，真实语料 30 份 planning.md 有 29 份以 H1 开头，Remotion 集误写 hyperframes 会静默通过，改为扫到首个 `##` 节标题或表格行；规则 ID 只查取值域，hyperframes 配 R9 或 R3 也放行，改按决策表推荐与回退引擎配对（R7、R8 允许 remotion，对应回退后的声明，比评审建议的纯推荐列映射多放这一格）；`all` 提示对 HF 集印 `--scale 0.5`，改与 `qa` 共用 `qa_scale()`；CHANGELOG 集数 15 改 30。同轮补齐遗留三项：archify 录制按分集引擎取 ffmpeg（`--project`），零 remotion 二进制的纯 HF 工作区实录 3 章、编码器标记为完整 ffmpeg 6.0 的 `Lavf60.3.100`；pipeline-layers ⑧ 改引擎中立，archify 3.3.5 finalize 四门全过，candidate 与 finalize 回执入库（3.3.5 不再渲染旧 HTML 的 3 个导览视图，已删）；cardSub 缺失改为 build 逐条点名并给修复提示。每项先写用例，对修复前代码确认失败；negentropy 30 集过新声明门零问题。复核轮（评审结论「可合并」，owner 要求先处理剩余建议与更新提示条再合）同 PR 再修：① 引擎分派收敛到单点：各引擎的模板、场景目录、字幕组件、主题文件、内置 ffmpeg CLI、QA 缩放、语言与时长上限、still 能力登记在 [engines.py](../../scripts/engines.py) 的 `ENGINES` 事实表，调用点按属性取值或经 `engines.pick` 分派，[AST 守卫测试](../../tests/test_engine_dispatch.py)禁止 engines.py、config.py 之外出现引擎名分支（此前 10 处）；Remotion 渲染与 tempo 的 argv、cwd 由特征化用例逐字钉住，negentropy 30 集的骨架门、`check --check-scenes`、check_series 输出与改动前逐字节相同，缺省 scaffold 的产物树与 stdout 相同。② 声明门补 S1 至 S3：回退后的声明须写「回退自 <推荐引擎>，原因：…」且回退槽写「无」；回退槽不能写声明的引擎本身，配推荐引擎时只能写该规则的回退引擎或「无」；缺声明的提示补「或表格行」。ENGINE-ROUTING 第五章补样例行与「撤销统计按原规则 ID 归集」，样例行由测试过门。③ 建议 6、7、9：`--stills-plan` 对 HF 集拒绝并指向草渲加 `qa --scene`；HF 集 `narration.langs` 含 zh 以外的语言时 pipeline 开工前退出（R3），`target_minutes` 上限超过 10 告警（R6），HF 模板窗口改为 [8.5, 10.0]。这两条前提放在 `pipeline.load_checked`，没按评审建议放进 `config.validate`：config 再依赖 engines 会成环，代价是直接调 `config.load` 的独立脚本不查这两条。骨架门把解析失败的 pipeline.toml 单列为 `TOML`，不算漂移，`--strict` 照样失败。④ 文档与图：审计报告字重条补现状；新文档 17 处反引号路径改成链接（评审点名 4 处，同类扫描另补 13 处）；knowledge-map 补旁车说明；总览图 ⑦ 标签改「edge / IndexTTS」，以 `--no-update-notice` 重跑 finalize 四门，HTML 里的 archify 更新提示条（23 处引用）清零，回执重新入库。不修 1 项：建议 12 给 0.0.3 补 tag。本仓与远端都没有任何 tag 与 release，打 tag 属 owner 的发版流程；评审建议的 `2f9676c` 上 SKILL.md 版本号仍是 0.0.2，打 v0.0.3 会与元数据不符。先写的用例在改动前代码上 22 条失败、33 条通过（通过的是特征化用例与沿用的放行用例），自审补的配置形状用例同样先红后绿；改后全量 1388 passed、20 skipped，162 s。第三轮评审（结论「可合并」，5 条建议级）同 PR 再修：N1 check_series 原先遇某集读不出渲染引擎（TOML 语法错，或引擎名不在取值域内，后者是评审补出的漏披露）就整体退出，改为先用 `config.render_engine` 认引擎，读不出时对该集记一条 FAIL、跳过它的主题与 accents 检查，其余集照常；CHANGELOG 的零行为变化例外按两种原因、两个门写准。N2 AST 守卫补认 5 种绕行写法（`match` 分支、别名常量、`engines.DEFAULT` 比较、`dict(...)` 关键字映射、`startswith` 前后缀匹配），每种一个应拦用例，旧守卫对 10 种写法只拦 5 种；verify_skeleton 按默认模板分组打印的 5 处登记为棘轮例外（多一处、少一处都变红）。N3 archify 3.3.5 的 finalize 记录 deliver 子命令时漏掉 `--no-update-notice`（`bin/finalize.mjs:574`），入库回执手补该开关；照回执在干净副本重出，HTML sha256 `9c1b8467…` 与入库版逐字节相同，`check --require-provenance` 通过，去掉开关则得 `de1878e7…` 且带提示条；[test_diagram_receipts.py](../../tests/test_diagram_receipts.py) 钉住回执哈希、无绝对路径与 deliver 命令带该开关。⑦ 徽标在 `.mmd` 头部补 `%% fix:` 记录；回退槽文案「只能写 「无」」去掉多余空格。新用例改前 4 条失败、2 条通过（通过的是回执存在与哈希两条，本来就成立）；negentropy 30 集的 check_series 与 verify_skeleton 输出仍与 9ed3d9c 逐字节相同。第四轮评审（结论「可合并」，4 条建议级）同 PR 再修：M1 `config.render_engine` 原先只接 TOML 语法错，pipeline.toml 不是 UTF-8 时 `UnicodeDecodeError`（同为 ValueError 子类）漏网，check_series 报「读不出（'utf-8' codec can't decode…）」不带文件路径，骨架门落进 `ENGINE` 行并计未登记；改为一并归入 `ConfigSyntaxError` 并带路径，骨架门随之列为 `TOML` 行（TOML 规范只认 UTF-8，归解析失败名实相符）。M2 守卫补 `ENGINES.get("hyperframes")`（扩为 `get`/`pop`/`setdefault` 按键取值）与 `"hyper" in e`（子串 ≥3 字符），scaffold 读同名 npm 包版本的 2 处登记为棘轮例外；按 owner 要求另探属性链、f-string 拼接与 getattr 共 15 种写法：拦下 8 种（`x.hyperframes` 与 `getattr(x, "hyperframes")` 记属性名，f-string 与 `+` 常量拼接折叠后按字面量判）；没拦 7 种（`getattr` 取方法再调用 2 种、`getattr` 取 `DEFAULT`、`__getitem__`、`join` 与 `format` 拼接，外加按名动态分派 1 种，后者新引擎缺实现时 AttributeError 当场报错，不会静默落进 else），与第四轮评审判为刻意绕行的 8 种合计 15 种，以 strict xfail 列在 `test_guard_known_blind_spots`。M3 回执用例只查开关、不真跑 archify，改名 `test_recorded_deliver_command_carries_no_update_notice_flag`，docstring 写明真重出是人工步骤。M4 测试注释的出处改为第三轮评审第 ② 节、建议 N4。新用例改前 14 条失败（M1 三处、棘轮 1 条、守卫 10 种写法），15 条 xfail 无一 XPASS；negentropy 30 集的 check_series 与 verify_skeleton 输出仍与 9ed3d9c 逐字节相同。

**后续防范**：① 外部引擎选型的触发器核验要给一手来源与实测日期；触发器没触发而 owner 主动复审时，写明启动口径。② 引入第二引擎前，先盘点脚本层对现役引擎的隐性耦合（本次 7 处），把耦合点收敛成引擎中立的接口，再加引擎。③ 上游字体回退、别名映射这类静默行为，验收必须看帧，lint 与 QA 全绿不代表字形对；`local()` 要逐字重声明，一条不分字重的 `@font-face` 会让 600 静默退回 400。④ 帧号换成秒交给按秒判可见的渲染器时，`start + dur` 精确等于下一句起点在 double 下常常不可达（fps 30 实测有区间来回振荡），取满足 `start + dur ≤ 末帧 ÷ fps` 的最大 double，并用测试钉住相邻句不重叠也不空帧；媒体槽（`<audio>`）另取媒体实长，句窗含停顿，直接套用会让渲染器逐句告警。⑤ 扫描类门要拿真实语料对拍：只用单行样例造用例，漏掉了 H1 打头这种真实形态（29/30）；取值域检查不等于组合检查，决策表有推荐与回退两列时按两列配对执法。⑥ 分支散落到第二个引擎时先建事实表再加守卫：引擎名字面量只许出现在事实表与配置取值域，调用点按能力取值，漏填一个引擎由 `pick` 与覆盖测试当场报错；重构前先给存量路径写特征化用例，钉住 argv 与 cwd。⑦ 入库回执要能照记录的命令重出入库产物：工具记录的子命令可能漏掉调用时的开关（archify 3.3.5 漏 `--no-update-notice`），入库前在干净副本照回执重放一次、比 sha256。 ⑧ 结构守卫的边界要能执行：评审判为刻意绕行、守卫不拦的写法列成 strict xfail，守卫哪天拦住了就 XPASS 变红，逼着把它挪进应拦清单，边界不靠散文维护。⑨ 用例名与 CHANGELOG 只写断言真正覆盖的行为，单测做不到的验证（如要装外部工具的重放）写明是人工步骤。

**同类问题影响**：dependency-policy §2.4 的触发器定义不变，本条只补现状核验并加一句指针；text-to-cad 按集 opt-in 的结论不受影响，3D 与 CAD 仍归 Remotion（路由规则 R2）。

---
<a id="I-147"></a>
## I-147：两处该停给用户看的地方没人拦，改由脚本拦：文案没点头不配音，草渲没点头不终渲

**表因**：（2026-12-26 登记，用户指出，已脱敏）内容仓 8 到 12 月真实做片时有两个固定停顿，规格里都没有。一处在文案之后：一个 20 集的系列，每集总表都记着「审批前不进入制作」「文案已审批」；[02](../../references/02-planning.md) 第 13 行只说「生产层启动前用户已可读、可改」，没说要停。另一处在草渲之后，用户原话：「先不进行终渲，提供草渲给我阅览审核后再决定是否进入终渲；避免在返工中浪费时间和资源」；[10](../../references/10-final-render.md) 的前置写「人工目检通过」，读起来像有人看过，实际指 Agent 自己照 [09](../../references/09-render-qa.md) 目检清单看抽帧。照规格走，Agent 会从 ① 一路做到 ⑩。

**根因**：⑤、⑨ 两道门（[stages.toml](../../references/stages.toml) 的 `gate`）只收子代理和机器的结论，没有「用户看过」这一项。头两轮把停法写进各份文档，停不停仍然全靠 Agent 自觉读到：每次评审都在别的文档里又找到一条漏的路（改稿迭代、英文追配、重配音、换会话接手），补一处漏一处。

**定性**：非阻断改进 · T3（改 ⑤、⑨ 两个阶段的门，触碰不变量 8 与 11，按原有规则同步；仅 Draft PR）。

**处理方式**：PR [#131](https://github.com/ThreeFish-AI/vibe-video/pull/131)（分支 `ThreeFish-AI/rsi-147-two-user-stops`）。用户看过以后，用 `pipeline.py approve script|draft --said '<用户原话>'` 记一笔；没记、或者之后又变了，脚本就拦。规则只写在 [02](../../references/02-planning.md)「停下来给用户看」一处，别的文档只留「过 ⑤ 门」「过 ⑨ 门」。

- **记录**：`script/approvals[.<lang>].json`，一种语言一份，进 Git，实现在 [approvals.py](../../scripts/approvals.py)。文案按句存去掉读音标注的原文；没照 `narration.en.lock.json` 存指纹，因为拦住时要说出原来是什么、现在是什么，小改还要比数字，这些从指纹里算不回来。草渲存来源文件的指纹（`video/` 下影响成片的文件，加这个语言的配音清单），取自开渲那一刻：渲染要几分钟，途中改的代码不在草渲里，只比修改时间看不出来。
- **配音的门**放在 [tts.py](../../scripts/tts.py) 里，编排入口、工程薄包装、`tts_resume.py` 三条路都经过它。`tts.py` 不 import 同目录模块（`test_tts_lang_mirror.py` 执法），所以起子进程问 `approvals.py`，每次多花 0.1 到 0.3 秒；没选开口子 import，因为那条边界靠「一个都不许」才好守，`approvals.py` 自己又要用 langs、engines 几个模块。**终渲的门**在 `pipeline.py render --final`，两个引擎都经过。
- **小改**（机器门逼出来的减字、避开读错的字）用 `approve script --minor`，不用再等用户，界限都和用户点头那版比，分几次记也一样：先点过头；不加句、不删句、不挪句；数字不变（[numerals.py](../../scripts/numerals.py) 把「3-5 倍」和「三到五倍」认成一样）；最多 5 句，每句增删改不超过 8 个字（汉字、标点各算一个，英文词算一个）且不超过原句一半。超了的给用户看。
- **派活的话在两处能给文案点头**：点过头的稿子之后只动了用户亲自给的句子；没有记录的旧集，归档过而且归档行写着「之后旁白没改」。后一条由脚本判（没有记录、归档字幕和现在的稿子一句不差才提示那条命令），改过或比不出的照常给用户看。草渲一律照看。
- **点头时看得见同意了什么**：`approve script` 收下时，逐句列出和上次点头那版比变了的句子；`status` 把变了的句子全列出来，带原来和现在（报错里只列 12 句）。
- **别的语言和录屏**：`series-layers.json` 和章节条一样按语言取指纹，给系列补英文标题不让中文草渲作废；场景里补英文改的是中文也用的源文件，07 写明放在中文出终版之后。带 archify 录屏的集换一份 clone 接手，报错和 `status` 照实说要重出草渲给用户看：录屏不进 Git，重录出来和原来的不一样。没改成按图源算指纹，因为成片用的是录出来的视频和实测时长（`lead_sec`、`story_sec` 写进 `archify.manifest.ts`），图源看不出重录掉帧或节奏变了。
- **草集不拦**：头部写着草集、主语言、edge 三样都占才放行。没写档位、没有 `planning.md`、写了两行对不上的，都按正集拦；档位那一行还提到正集、大集或升档的（「草集（已升正集）」）也按正集拦。
- **绕得开的命令**一并删掉：08、10、VOICE-CLONING 里直接渲 `final.mp4` 的命令，和骨架 `package.json` 的 `render`、`render:draft` 两个脚本。
- **验收后评审补的四处**（2026-12-27）：`approve script` 收下后的提示和 `status` 原来只认 02 那两个例外，看着草渲说过「改完这处就出终版」的会被叫停再问一遍，两处措辞补上。只调 `timing.json` 的停顿、没重配音时，`deliver` 照带旧字幕，现在比配音清单和 `timing.json` 里较新的那个（字幕归属见 [I-053](#I-053)）。点头记录在提示打出来之前就落了盘，断在这中间，接手的会话当成点过头，提示里写明怎么撤。写着草集却没认作草集的（「草集（够不上正集）」），报错说明是这一行的写法造成的。
- **和 #130 合流**：[test_tempo_audio.py](../../tests/test_tempo_audio.py) 里真跑 `tts.main()` 的用例要先记点头，门没放宽。

**后续防范**：要 Agent 停下来等人的规则，做成脚本能拦的门，不靠它读到文档。拦住时写清三样：缺什么或变了什么、给用户看哪个文件、点头后跑哪条命令。门放在所有入口都经过的那一层，不放在其中一个入口里。测门用真跑脚本的用例（[test_approvals.py](../../tests/test_approvals.py)），只看拦没拦住、有没有真去合成和渲染；不要比对文档原句，措辞改了、意思没变就红的用例，只会让人不敢改文档。

**已知局限**：脚本认不出原话是不是编的，也认不出是对着哪一版说的，只能把原话和日期留在 Git 里可查。要认出版本得让用户复述一个版本号，会改用户点头的方式，没做。盲测时，没参与过的代理拿派活那句「改完出终版」把两道门都过了，02 和报错都写明：看到这一版以后说的才算。改动之前渲的草渲没有来源记录，要重出一份才能点头。旧集的 `package.json` 还留着那两个渲染脚本，`verify_skeleton.py` 会报漂移，删掉那两行就好。旧工作区的 `.gitignore` 若没忽略 `out/`，会看到多出来的 `out/draft.src.json`，照新模板补一行 `episodes/**/out/`。系列片头的文案不在逐字稿里，⑤ 门管不到，[SERIES-INTRO](../../references/SERIES-INTRO.md) 补了一句。

**同类问题影响**：⑦ 克隆配音的授权（`--final-voice`）照旧，和文案点头是两回事，两样都要。加删过句子的，全量 `check` 在 `tts` 之前必红一条「改稿后未重跑 tts」（I-122），所以 ⑤ 门之前改跑 `check_script.py --pre-tts`，点头、改分镜、配音之后再跑全量 `check`。

---
<a id="I-148"></a>
## I-148：没写画面要先找信源里的原理图、看懂后重做成动图

**表因**：（2026-12-26 登记，用户指出，已脱敏）用户原话：「从源头获取更多专业的工程图片，阅览、理解它们，并将它们转换成更有效的视觉动图效果融入视频」。规格里只有禁令没有做法：[01](../../references/01-source-extraction.md) 两处写了站点图片严禁下载或嵌入、只转文字规格，[02](../../references/02-planning.md) 的视觉语言和 [06](../../references/06-storyboard.md) 的切镜规则没有一处叫 Agent 去看信源的图。照规格走，画面可以一张原理图都没看过就定稿。

**根因**：图片纪律只从版权一侧写了「不许怎样」，没写该看哪些图、看到什么程度、怎么用；01 记下的文字规格到了 ②⑥ 没有人接。

**定性**：非阻断改进 · T2（② 视觉语言加一步，⑥ 指过去，不改门）。

**处理方式**：PR [#131](https://github.com/ThreeFish-AI/vibe-video/pull/131)（分支 `ThreeFish-AI/rsi-147-two-user-stops`）。02 视觉语言加一条：定视觉锚点之前先把信源里讲机制的图找出来，打开看懂，挑最能讲清本集机制的几张重做成动图（用代码画的动画），每张记一行来源、讲清了什么、用在第几幕、哪部分会动，没有就写「无」。网页和仓库里的图直接打开看，不另存进项目。版权边界写在同一条：要的是图里的原理，不下载、不截图当素材，不贴进片子，也不照描原图。选 02 不选 06：视觉锚点和分幕表在 ② 定，到 ⑥ 才找图就得回头改策划，用户在 ⑤ 之后审文案时也看不到用了哪些图。

**后续防范**：写「不许做 X」的纪律时，一并写清该做什么；只有禁令，执行者会整件事都不做。

**同类问题影响**：C 型信源从 guided-learn 产物带来的 archify 图是自己画的，按 01「冻结快照」照旧拷进工作区用；02 的版权边界那一条写明了这个例外，免得和 01 打架。

---
<a id="I-149"></a>
## I-149：05 缺两条用词检查：不用生造词、黑话和方言，一样东西全片一个叫法

**表因**：（2026-12-26 登记，用户指出）上游内容仓因为用词返工过三轮：[I-217](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-217) 是「坏法」「堵」这类自造的行话，文档、配图、三集脚本一起改；[I-234](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-234) 是单字「拆」同时管分析、切分、去掉三个意思，上一轮拿来替换「坏法」的「失效形态」念着照样生硬，两族合计改了 448 处；[I-256](https://github.com/ThreeFish-AI/maxwell/blob/main/docs/.agents/issue.md#I-256) 是「牛马」「一件家什」这类黑话和方言。[05](../../references/05-prose-refinement.md) 第八节检查表 Z1 到 Z14 没有对应条目，成文评审只能凭具名规则判 REWRITE，遇到这类词判不了。

**根因**：检查表取材自「AI 文本特征」清单，管句式和空话，没管听众听不听得懂这个词；「同一概念全文只用一种译名」只写在研究笔记专属规则（第六节第 2 条），口播和画面文字没有覆盖。

**定性**：非阻断改进 · T2（成文评审的具名规则加两条）。

**处理方式**：PR [#131](https://github.com/ThreeFish-AI/vibe-video/pull/131)（分支 `ThreeFish-AI/rsi-147-two-user-stops`）。第八节加 Z15（生造词、网络黑话、方言）与 Z16（一样东西全片一个叫法，一个词不管几个意思），并写明这两条出现一处就改，不等成簇；信源自己定义的术语和行业通行的英文术语照用，首次出现时解释一句。画面文字也过这两条，叫法和逐字稿一致：05 第七节加一条，[06](../../references/06-storyboard.md) 定稿前那一遍带上这一项。[03](../../references/03-narration.md) 规定英文专名只上角标、不口播，画面上的英文名和口播里的中文名因此不同，Z16 写明这不算另一个叫法，免得成文评审照字面判成 REWRITE。空话大词仍归 Z10，不重复列。[研究文档](../research/prose-refinement.md)的检查表计数同步，计数测试改成从 05 的表里现数，以后加条目不用再改测试里的数字。

**后续防范**：换掉一个词之后把整句念一遍，别拿一个生硬的词顶替另一个（「坏法」换成「失效形态」是上游踩过的）。往检查表加条目先查有没有近义的旧条目，再查别的规格有没有相反的规定。

**同类问题影响**：英文译稿有自己的喻体与术语规则（[04](../../references/04-verification.md) en 节），本条只管中文稿。

---
<a id="I-150"></a>
## I-150：视频骨架的锁文件带着 1 条严重、5 条高危漏洞，新建的每一集都装上

**表因**：（2026-12-26 登记）拿骨架 [pnpm-lock.yaml](../../assets/video-skeleton/video/pnpm-lock.yaml) 里锁着的每个版本去问 OSV 公开漏洞库，中了 6 条：cross-spawn 7.0.6 三条（GHSA-ghv9-86vm-4v8m 严重，GHSA-m6qr-m48x-3xhh、GHSA-w3gc-668g-rf8f 高危），source-map-js 1.2.1（GHSA-68fv-2mgg-jv7q）、ws 8.21.0（GHSA-37g9-w4hg-h9qr）、zod 4.5.4（GHSA-mrhx-c7xc-m3w5）各一条高危。[scaffold.py](../../scripts/scaffold.py) 把这份锁文件原样拷给新集，装出来就是这些版本。HyperFrames 骨架的锁文件一条没中。

**根因**：锁文件生成之后没人再拿它对漏洞库，`overrides` 里只有 js-yaml 一条地板。ws 和 zod 光靠重装升不上去：`@remotion/renderer` 把 ws 写死在 8.21.0，`@remotion/studio`、`@remotion/studio-server`、`@remotion/studio-protocol`、`@remotion/media` 把 zod 写死在 4.5.4。

**定性**：错误修正 · T1（触碰不变量 3：改的是 frozen 档的 `video/pnpm-workspace.yaml`，按原规则走，模板先改，存量集各自同步后由 `verify_skeleton.py` 逐字节核对）。

**处理方式**：PR [#130](https://github.com/ThreeFish-AI/vibe-video/pull/130)（分支 `ThreeFish-AI/rsi-150-lock-vulns-tempo-errors`）。① 骨架的 [pnpm-workspace.yaml](../../assets/video-skeleton/video/pnpm-workspace.yaml) 换成维护者定的标准文本，内容工作区的各集同时换成同一份：六条地板都按大版本封顶，注释记漏洞编号和修复版，另写明两件别做的事：别带 `--ignore-workspace`（带了连这个文件也不读，实测重锁时 ws、zod 退回有漏洞的版本，退出码还是 0），别删这个文件。② 用 pnpm 11.25.0 跑 `pnpm install --lockfile-only` 重锁，只动了 cross-spawn（7.1.2）、source-map-js（1.3.0）、ws（8.23.4）、zod（4.6.7）和 fast-uri（3.1.9，标准文本里一并抬的中危地板），高危以上清零。③ [test_skeleton.py](../../tests/test_skeleton.py) 加 `test_lockfile_honours_override_floors`：两处 `overrides` 要一致，被点名的包锁定的版本要在区间内；只换地板不重锁、只改锁文件的 `overrides` 段不重解，两种都会红。④ [PIPELINE.md](../../references/PIPELINE.md) 第九章的例外 ② 改成不点名单个包，补上重锁和 zod 提示两件事。新旧两份锁文件各建一集，用 Playwright 自带的 Chromium 出第 130、210 帧和一段 2 秒带音轨的片段，都逐字节相同。没选升级 Remotion：那是另一件事，要整组追新并过渲染回归。

**后续防范**：改 `overrides` 之后要重锁骨架的锁文件，别只改地板。锁着的版本有没有新漏洞要联网才知道，仓库的测试不联网，查不了，升级模板钉版时手动拿锁文件问一次 OSV。父包自己够新了，就按注释里的编号查一遍，把那条地板删掉。

**同类问题影响**：存量集各有自己的锁文件，不会跟着骨架变，要把 `pnpm-workspace.yaml` 原样拷过去再裸 `pnpm install`（拿旧骨架建的一集试过，重锁出来和骨架新锁文件逐字节相同）；没拷之前 `verify_skeleton --strict` 报 STALE。锁文件里还有 6 条中危没动：postcss-selector-parser 两条、semver 三条、terser 一条。

---
<a id="I-151"></a>
## I-151：提速脚本遇到坏 mp3 抛 20 多行 traceback，看不出是哪一句

**表因**：（2026-12-26 登记）素材库或 `public/audio` 里有一句 mp3 坏了，[tempo_audio.py](../../scripts/tempo_audio.py) 就抛 traceback：`--check` 24 行，提速 25 行，末行只有 `mutagen.mp3.HeaderNotFoundError: can't sync to MPEG frame`，不带文件名，几十句里坏的是哪句要自己去试。提速还会先改掉排在坏句前面的几句再崩，manifest 没来得及回写，`public/audio` 停在半新半旧。

**根因**：[I-144](#I-144) 收编时丢的。这个脚本进仓之前自带 `mp3_duration`，会把 mutagen 的异常转成带文件名的报错，还有一条用例盯着；收编时换成 vibe-tts 的同名函数，那个函数不转，用例也没带过来。于是读时长的五处（改前第 109、229、230、272、277 行）没有一处接得住：`pick_kbps` 留着 `except OSError`，而 mutagen 抛的几乎都是 `MutagenError` 的子类，文件不存在、没有权限也被它包了进去，不算 `OSError`，个别坏掉的 ID3 标签还会漏出 `struct.error`。动手前那遍校验只核对素材库里有没有这一句、`.sha` 对不对，不读音频。

**定性**：错误修正 · T1（只改报错、处置和检查的先后，算出来的音频与 manifest 不变；不触碰 RSI.md 第九节的不变量）。

**处理方式**：PR [#130](https://github.com/ThreeFish-AI/vibe-video/pull/130)（分支 `ThreeFish-AI/rsi-150-lock-vulns-tempo-errors`）。① 读时长改走新增的 `measure`，接住 `MutagenError`、`OSError`、`EOFError`、`struct.error`，分成坏了、缺了、打不开三种，带上文件路径。打不开是没有权限或读盘出错，文件多半好好的，先让人查权限和磁盘，不叫人删。② 提速和 `--check` 都先由 `survey` 把每一句的 raw 和集里的 mp3 读一遍，坏的、缺的一个文件一行 `ERROR` 列全；提速这时还没动手，`public/audio` 一个文件不动。③ raw 坏了或缺了要重跑 `tts`，先删三样，不删会越修越糟：素材库里坏的那份（`tts` 只看大小和 `.sha`，会把乱码拷回来）；这几句在集里已加速的 mp3（`tts` 会当成 raw 存回去，再提速就快了两遍，`--check` 也看不出来）；全部 `.tempo`（story 档按故事块配音，缺一句就整块重录，同块别的句子也换成新的 1.0×，标记却还对得上，本脚本会跳过；标记不是录音，删了只是从 raw 重算一遍）。别的句子不用重配，mp3 也不用删；但整块重录会覆盖同块的 raw，修完要重听整块。集里那份还是 1.0× 的，叫人留着给 `tts` 补库，这句就不用重录。说删之前先提醒一句：确认不是找错了地方，原库或备份里有好的先拷回来再重跑本脚本。搬库时盘满，整片 raw 会变成空文件，旧盘上那份还好好的，不提醒就白删了。没有标记、或标记是乱码时看先后：`tts` 先写 mp3 再写 `.sha`，提速只换 mp3，所以 mp3 比 `.sha` 新就是加过速。④ 整集的 raw 一份都摸不到（没有这一集的目录、目录读不了，或者一句都没有），多半是找错了库，或者集目录改过名、库里的键没跟着迁，录音还在：只叫人核对 `VIBE_VIDEO_TTS_STORE` 和集目录名，照 [07](../../references/07-tts-voice.md) 的改名迁移那一段办，不叫人删文件。集里有已加速的 mp3 时，核对完直接重跑本脚本，不再报这一条才算对上：mp3 和 `.sha` 都在，`tts --plan` 就不查库，没修好也回「待合成合计 0 句」，而 07 和 [10](../../references/10-final-render.md) 拿「零待合成」当可以跑 `tts` 的信号，接着跑就把已加速的 mp3 当 raw 存进了库。没有已加速的 mp3 时照旧用 `--plan` 对账。没有 `.sha` 的句子查不了摘要，就看库里存没存过这一句。集里要是还有读不出的 `.sha`，点名叫人先挪开，不然 `tts` 会崩在它上面。07 那一段和 10 的恢复流程各补一句：集里还留着已加速的 mp3 时，以 `tempo_audio.py --check` 为准。edge 配的集不进素材库，单独说一句：语速在合成时用 `--rate` 调，不用本脚本。I-144 写的提示是直接重跑 `tts`，正好踩进 ③ 的第二样。⑤ [test_tempo_audio.py](../../tests/test_tempo_audio.py) 新增的用例照报错里写的真做一遍：坏文件用真 mutagen 读，配音走真的 `tts.main()`，只把 HTTP 换成桩。十二种坏法各走逐句和 story 两档，没有标记的四种，整集摸不到的十种，做完 `--check` 都要通过；整集摸不到、mp3 和 `.sha` 都在的，没修好时先跑一遍 `--plan`，它回 0 句而本脚本照样报错；除了 story 档整块重录，没坏的一句不重录。坏法再随机组合 1600 组照做，也都在一轮以内修好；库里真的一句都没有的除外，那时先叫人核对。

**后续防范**：换用别处的同名函数，先比一遍两边怎么报错；调第三方库读文件，先查它的异常基类，别默认是 `OSError`。要改一批文件的脚本，把该读的读完再动第一个。报错里写的处置也是代码，要让测试照着做一遍，而且把坏法组合起来做：头一版只按坏一句写，坏两句时照做会绕回原地，还白删了整集能用的配音，是评审读出来的。叫人删文件之前，先分清是坏了、缺了，还是找错了地方。拿一条命令当对账信号，先在没修好的时候跑一遍，看它会不会也说没事：`tts --plan` 就是这样，只在修好之后试过，漏过了一轮。

**同类问题影响**：[tts.py](../../scripts/tts.py) 三处、[tts_sample.py](../../scripts/tts_sample.py) 一处也直接调 `mp3_duration`。`tts.py` 命中缓存、集里那份却坏了时，实测抛的也是 `can't sync to MPEG frame`，不带文件名；本条不改配音的行为，没动它，本脚本列坏文件时会把这种一并点名，让人先删掉。截断的、开头完好后面乱码的 mp3 照样读得出时长，这里认不出来。素材库真丢了（不是找错地方）时，报错只到「核对」为止：整集重配要本人拍板，照 [10](../../references/10-final-render.md) 的恢复流程走。另有一个旧坑没动，只写进了脚本说明：同一个目录里 `tts --force` 重配之后，旧的 `.tempo` 还对得上，本脚本会跳过这句，`--check` 会报时长偏离，删掉全部 `.tempo` 再跑就好；集里的 mp3 没了、标记还在，整集重配之后也一样。

---
<a id="I-152"></a>
## I-152：提速脚本六处行为没有测试盯着，改坏了没人知道

**表因**：（2026-12-26 登记）[tempo_audio.py](../../scripts/tempo_audio.py) 有六处行为眼下都对，却没有测试盯着：换速率后从 raw take 重算，缺 `.tempo` 标记时 `--check` 报错，manifest 里别的字段原样留着，中途失败不留临时文件，路径越界被拦，真 ffmpeg 变速不变调。六处拆成七种改坏的写法，逐一改坏再跑它的测试，只有「拿集里那份当源」会红，另外六种照样全绿。

**根因**：[I-144](#I-144) 收编时重写了用例，没拿旧用例逐条对过。旧用例盯着其中五处，收编版一处也没留全；临时文件那处旧用例也只查了成功之后，没查中途失败。

**定性**：非阻断改进 · T2（只加用例，脚本不动；收益走统一协议 §5 G2(b) 的变异检出率通道，检出率从 1/7 到 7/7）。

**处理方式**：PR [#130](https://github.com/ThreeFish-AI/vibe-video/pull/130)（分支 `ThreeFish-AI/rsi-150-lock-vulns-tempo-errors`）。[test_tempo_audio.py](../../tests/test_tempo_audio.py) 加六个用例，参数化后共 12 条，沿用现有的占位音频和注入接缝：① `test_rate_change_recomputes_from_raw`，速率依次用 1.25、1.2、2.0、1.0，每次都要重算，并记下用的是哪个源文件、哪个速率。② `test_check_flags_missing_marker`，音频和 manifest 都对、只少标记，也要报。③ `test_apply_keeps_other_manifest_fields_and_layout`，按整份文本比，字段、顺序和固定的 `indent=1` 一起盯住。④ `test_failed_stretch_leaves_no_temp_file`，第二句写到一半失败或被 Ctrl-C，目录里不多出文件，它原来的 mp3 还在。⑤ `test_symlink_out_of_audio_dir_is_refused`，句 id 合法、文件却是指到集外的软链，mp3、`.sha`、`.tempo` 各走 `--check` 和提速；句 id 本身带 `../` 的，前面读 manifest 时就拦了，走不到这道检查。⑥ `test_real_ffmpeg_speeds_up_without_pitch_shift`，440 Hz 正弦加速 1.25 倍，量时长和主频。最后一条要用 `VIBE_VIDEO_FFMPEG` 指到一个 ffmpeg，没设或指的不是文件就跳过。每处都改坏试过，红的正是对应的那条。独立核验另想了 19 种改坏的写法，头一版漏掉 5 种（拿集里那份按速率比补算、标记只留一位小数、只在 `TempoError` 时清理临时文件、提速时不查 `.tempo` 越界、`--check` 全不查越界），补强后都红。

**后续防范**：收编或重写测试时，拿旧用例逐条对，没带过来的写明为什么。补测试要先把被盯的那处改坏，看到它红了再改回来，只看它绿说明不了什么。

**同类问题影响**：真 ffmpeg 那条平时是跳过的，改 `stretch` 的滤镜参数要自己设上 `VIBE_VIDEO_FFMPEG` 跑一遍；没装 ffmpeg 的机器，可以拿任一集的 `node_modules/.bin/remotion ffmpeg` 包一层脚本顶上。

---
<a id="I-153"></a>
## I-153：④ 查术语密度要先有分镜，可分镜到 ⑥ 才写

**表因**：（2026-12-30 登记）照 [04 规格](../../references/04-verification.md) 里的命令跑 `check_script.py --term-density --terms …`，新集还没有 `script/storyboard.md`，脚本退出码 1，只回一句「storyboard.md 不存在」，一行密度都不打。加 `--pre-tts` 能跑，可 04 没说要加。

**根因**：[check_script.py](../../scripts/check_script.py) 入口那句分镜存在性检查（改前第 1367 行）只给 `--pre-tts` 和英文稿放行。[I-015](#I-015) 后来加的 `--term-density` 用在 ④，那时分镜还没写，入口没跟着改。

**定性**：错误修正 · T1（不触碰 RSI.md 第九节的不变量）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。没有分镜、又带了 `--term-density` 时，改跑 `--pre-tts` 已有的那套门，跳过了哪些照旧由它点名，退出码和输出跟显式带 `--pre-tts` 一样。同时带了 `--check-scenes` 或 `--check-motion` 的照旧报错，那两道要拿分镜跟代码对。没选「改 04 的命令、叫人加 `--pre-tts`」：少写一个开关就一行结果都没有，不该靠人记。[test_check_script.py](../../tests/test_check_script.py) 加 4 条用例。改前改后各跑 13 组参数：有分镜时输出逐字节相同，没分镜时只有带 `--term-density` 的变了。

**后续防范**：给脚本加开关时，先看它在哪个阶段用、那时哪些文件还没有，再看入口的存在性检查会不会先把它拦下。

**同类问题影响**：没有分镜就带 `--term-density` 的，现在只跑前置门也退出 0。完整内容门走 `pipeline.py check`，它从不传这个开关，缺分镜照旧不过。

---
<a id="I-154"></a>
## I-154：策划案的生产管线图只认 Mermaid，给用户看的文件里只剩一段源码

**表因**：（2026-12-30 登记）[02 规格](../../references/02-planning.md) 第 5 项写着「生产管线图（Mermaid）」，照做就得在 `planning.md` 里放一段 mermaid 代码块。策划案在 ⑤ 之后要给用户看过点头，不渲染 mermaid 的编辑器和聊天窗口里，用户看到的是源码。

**根因**：这句是机制入仓时（`f418950`，2026-09-21）带进来的。2026-10-16 仓库的图改走 archify（[#54](https://github.com/ThreeFish-AI/vibe-video/pull/54)），02 没跟着改。

**定性**：错误修正 · T1（只改一行规格，没有脚本读这一项）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。第 5 项改成：写成三行的表就够（层 | 读什么 | 产出什么），要画图用 archify 出图，不写 mermaid 代码块，原因写在同一行。项名和「标注单一事实源节点」都留着，策划案照样要交代这三层。只动文档措辞，没加机器门。

**后续防范**：给人看的文件里，能用表说清的写成表；要图就给出好的图，不给源码。

**同类问题影响**：[路由协议](../../references/ENGINE-ROUTING.md) 里的 mermaid 流程图是给 Agent 读的，留着。成文评审的 [D2 素材](../../evals/fixtures/prose/D2-planning-draft.txt) 里也有一段，那是考题原文，没动。

---
<a id="I-155"></a>
## I-155：新建的集挪进系列子文件夹，README 就多一条死链

**表因**：（2026-12-30 登记）[scaffold.py](../../scripts/scaffold.py) 建的集挪进 `episodes/<系列>/` 以后，[check_series.py](../../scripts/check_series.py) 规则 5 报 `FAIL … README.md 死链 ../../series.json`，退出码 1。两套骨架建的集都这样，稿子一个字没写，门先红了。

**根因**：两份 README 模板把工作区根的 `series.json` 写成相对链接，`../../` 这个深度只在集直接放在 `episodes/` 下时成立。[I-082](#I-082) 支持子文件夹布局时在旁边补了一句「挪入后为 `../../../series.json`」，链接本身没动，门照样红。

**定性**：错误修正 · T1（README 在 seeded 档，不进骨架门）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。两份模板都改成行内代码，两种深度各写一次。没选「建集时按位置算深度」：集是建好以后才挪的，算了也会过期。[test_check_series.py](../../tests/test_check_series.py) 加 `test_new_episode_has_no_dead_links_in_either_layout`：两套骨架各建一集，在原位和挪进子文件夹以后各跑一遍真的门，规则 5 一行都不许有。

**后续防范**：骨架模板里指到集外的路径写行内代码，别写相对链接：集一挪，深度就变。

**同类问题影响**：老集的 README 不会跟着变，已经挪过的，把那一行照新模板改成行内代码。

---
<a id="I-156"></a>
## I-156：骨架的 Remotion 停在 4.0.529，最新已是 4.0.552

**表因**：（2026-12-30 登记）骨架 [package.json.tmpl](../../assets/video-skeleton/video/package.json.tmpl) 的五个 Remotion 包都钉 4.0.529，当天 registry 上最新是 4.0.552。拿旧骨架建的集，每次启动都打一段 zod 的 Version mismatch；实测一集草渲，配音比画面晚 88 毫秒：第一句该在 600 毫秒开口，量出来是 688。

**根因**：[PIPELINE.md](../../references/PIPELINE.md) 第九章要求依赖一律用最新稳定版，可没有东西提醒模板落后了，全靠建集的人想起来查。[I-150](#I-150) 修锁文件漏洞时看见了 zod 那段提示，写明升级是另一件事，留到现在。

**定性**：非阻断改进 · T2（触碰不变量 3：`video/package.json` 在骨架门里，按原规则走，先改模板，存量集登记或整组同步）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。五个包一起升到 4.0.552，用 pnpm 11.25.0 重锁。新旧骨架各建一集对照：裸 `pnpm install` 和 `tsc` 都过；第 30、100、160、240、300 帧逐像素相同，整条 435 帧的草渲零差异；三句配音的开口时刻从 688、4222、9555 毫秒变成 600、4133、9466 毫秒，第一句正好落在时间轴写的 600；zod 那段提示不再打。拿锁文件问 OSV：旧的 289 个包 6 条中危，新的 283 个包 5 条中危，都没有高危以上。[test_skeleton.py](../../tests/test_skeleton.py) 加 `test_lockfile_was_resolved_from_the_current_pins`，改了版本没重锁会红，两套骨架都查。I-150 说过父包自己够新了就删掉 ws、zod 两条地板，这次没删：那份 `pnpm-workspace.yaml` 也在骨架门里，停在 4.0.529 的老集还靠它挡漏洞，删了每集还要多报一处漂移。

**后续防范**：升 Remotion 要整组升，连锁文件一起重锁，然后新旧骨架各渲一条，比帧，也比配音开口的时刻：只比帧看不出这次的 88 毫秒。

**同类问题影响**：老集对着新骨架，`verify_skeleton.py --strict` 会报两处 STALE（`video/package.json` 和 [I-158](#I-158) 的 `Subtitle.tsx`）。合并后要在工作区的 `vibe-video.toml` 登记一代，或重渲时把这两个文件和 `pnpm-lock.yaml` 整组换成新的，登记的写法在 PR 正文里。

---
<a id="I-157"></a>
## I-157：老工作区里新建的集，配音和成片会露给 git

**表因**：（2026-12-30 登记）工作区根上没有通配忽略规则的，建一集、配音、渲染以后，8 件产物在 `git status` 里露出来 8 件（草渲、英文成片、抽帧、mp3 等），顺手一个 `git add` 就把音视频提交进库了。

**根因**：忽略规则只写在 [工作区模板](../../assets/workspace/gitignore.tmpl) 里，用 `--init-workspace` 新建的工作区才有。[scaffold.py](../../scripts/scaffold.py) 的说明却写着「ignore 规则已通配到分集级，新集自动覆盖」，把这个前提当成处处成立。

**定性**：错误修正 · T1（新文件归 seeded 档，不进骨架门）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。两套骨架各带一份一样的 `.gitignore.tmpl`，随建集落进分集目录，挡住 `node_modules/`、`out/`、`video/public/audio/`、mp4、mp3、wav，和 archify 录出来的 webm 与尾帧；脚手架建的文件、archify 的 HTML 和 json 照常入库。工作区根的文件仍然不碰：往根 `.gitignore` 追加，等于让脚手架改它不拥有的文件，没选。[test_init_workspace.py](../../tests/test_init_workspace.py) 加一条，两套骨架各建一集、放上 14 件产物，挪不挪进子文件夹，`git status` 里都只看得见源文件。

**后续防范**：脚手架靠别处的前提才成立时，要么自己带上，要么建集时查一遍，别在说明里写「已经覆盖了」。

**同类问题影响**：老集不会自己多出这份文件，要的话把模板拷进集目录，改名 `.gitignore`。已经提交进库的音视频，加了规则也不会消失，得另外 `git rm --cached`。

---
<a id="I-158"></a>
## I-158：单行字幕快占满一行时会折成两行

**表因**：（2026-12-30 登记）无头 Chrome 里拿真的 [Subtitle.tsx](../../assets/video-skeleton/video/src/components/Subtitle.tsx) 量 45 句放得下一行的字幕，20 句折成了两行：中文 35 到 49 字的 15 句，英文 16 到 20 词的 5 句，短句都不折。代码里写着 `whiteSpace: 'nowrap'`，算出来的 `white-space` 却是 `normal`。

**根因**：`nowrap` 下面还有一行 `textWrap: twoLine ? 'balance' : undefined`。值给 undefined 时 React 会把 `text-wrap` 清空，不是跳过；`text-wrap` 是简写，`nowrap` 的「不换行」也归它管，一起没了。原来的注释写着「undefined 时 React 不落 DOM 属性」，正好写反。这行是 [I-004](#I-004) 加英文两行字幕时带进来的，管单行的门（[I-024](#I-024)、[I-049](#I-049)）只数字数，看不见它。

**定性**：错误修正 · T1（触碰不变量 3：改的是 frozen 档，先改模板，存量集登记或整组同步）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。换成 `textWrapStyle`，它只管两行时断得匀不匀，不碰换不换行；`whiteSpace` 那一行一个字没动。改后同样 45 句一句不折，放不下的 11 句英文照样两行、断得匀。[test_subtitle_single_line.py](../../tests/test_subtitle_single_line.py) 加一条，骨架源码里再写 `textWrap:` 就红；[08 规格](../../references/08-remotion-implementation.md) 和 [09 规格](../../references/09-render-qa.md) 里的写法同步改了。

**后续防范**：React 内联样式里，同一组属性别把简写和长写混着用：简写给 undefined，会连长写一起清掉。改完字幕，拿快占满一行的句子在真浏览器里量，短句看不出毛病。

**同类问题影响**：老集要换掉 `Subtitle.tsx` 才不折行。双语老集在换掉之前，`render --lang en` 会被渲染前的骨架预检拦下，登记了旧代也一样。HyperFrames 骨架的字幕没用这个属性（照代码看的，没量）。

---
<a id="I-159"></a>
## I-159：英文版的漏译扫描把翻好的锚词也报出来

**表因**：（2026-12-30 登记）场景里写 `a.word('p0-01', '两个版本', 'two versions')`，中英文都在，`check_script.py --check-scenes --lang en` 还是报这一行没翻译。真漏译的混在误报里，得一行行对。

**根因**：[check_script.py](../../scripts/check_script.py) 的 `strip_translated` 只认两种双语写法：带 `en` 属性的 `<L …>`，和同一行里 `zh: … en: …` 的键值对。锚词按位置传中英文，两种都不是。

**定性**：错误修正 · T1（这项只出 WARN，不改退出码）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。加认 `.word(句 id, 中文, 英文)`：单引号、双引号、反引号都认，句 id 可以是变量，后面还能带别的参数。英文没写、空着、还是汉字，或者同一行另有漏译的，照报。[test_check_script.py](../../tests/test_check_script.py) 用 9 行样本盯着，4 行翻过的不报，5 行漏译的都报。[08 规格](../../references/08-remotion-implementation.md) 补了一句，这种写法也算翻过。

**后续防范**：规格里多认一种双语写法，漏译扫描就同步多认一种，正反样本各放一行。

**同类问题影响**：扫描按行看，拆成几行写的锚词仍会报，写回一行就好。

---
<a id="I-160"></a>
## I-160：双语集不写 --lang，配音、渲染、交付直接报错

**表因**：（2026-12-30 登记）`pipeline.toml` 里声明了中英两种语言的集，`tts`、`render`、`deliver`、`all` 不写 `--lang` 就退出码 2，一种语言都不跑。只出中文版的时候，每条命令也得带上 `--lang zh`。

**根因**：[I-004](#I-004) 加英文版时怕人以为全跑了，让 [pipeline.py](../../scripts/pipeline.py) 的 `resolve_langs` 在缺省只跑中文、又声明了别的语言时直接报错。要防的是没跑全却不知道，这件事说一声就够，不必拦。

**定性**：错误修正 · T1（不触碰 RSI.md 第九节的不变量）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。不写 `--lang` 就只跑 zh，跑完接着打一行「没写 --lang，只跑了 zh；本集还声明了 en，要跑加 --lang en」。写了的照写的跑，单语集不多打这一行。[test_stages.py](../../tests/test_stages.py) 里钉着「不写就报错」的两条用例按新约定改写，都没删：一条改成断言四个命令都只跑 zh，一条从入口跑四个命令，连点名的那行一起查。拿 108 种命令和语言的组合跟改前逐个比，只有这四个命令在声明了两种语言、又没写 `--lang` 时变了。

**后续防范**：改 `--lang` 的缺省时，`resolve_langs` 和入口点名的那一行要一起改：少跑一种语言却不说，比报错更糟。

**同类问题影响**：拿「没写 `--lang` 会报错」当保险的脚本，要改成显式写。点头和终声那两道拦截没动。

---
<a id="I-161"></a>
## I-161：骨架门和系列门没法只查一集

**表因**：（2026-12-30 登记）交一集之前想只看这一集：`verify_skeleton.py --project` 报不认识的参数；`check_series.py --project` 一声不吭，照查整个工作区，别的集的旧账让它退出码 1，分不清跟手上这集有没有关系。

**根因**：[check_series.py](../../scripts/check_series.py) 不解析命令行参数，写什么都当没看见；[verify_skeleton.py](../../scripts/verify_skeleton.py) 只认 `--strict`。两道门都是照着「整个工作区一起查」写的。

**定性**：非阻断改进 · T2（新增参数，不带时照旧全查）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。两个脚本都加 `--project <分集工程根>`。认集的代码收在 [paths.py](../../scripts/paths.py) 的 `registered_episode`：按 `series.json` 登记的路径认，没登记就列出能点的集、报错退出。收窄的是查谁，不是拿什么比：他集标题、系列配色、下集标题仍从整份清单取，这一集跟别集撞车照样报；骨架门只查一集时没有别的集可比，一律拿模板比，全系列一起落后也看得出来。工作区根的文档、没登记的目录、别的集的漂移都不报。不带参数时，12 种情形的输出跟改前逐字节相同；另有一处输出变了：三集以上撞同一个颜色时，原来只写前两集，现在全列出来。[test_check_series.py](../../tests/test_check_series.py) 加 11 条，[test_skeleton.py](../../tests/test_skeleton.py) 加 3 条。

**后续防范**：工作区级的检查脚本都要解析参数，不认识的报错，别当没看见。收窄检查范围时，留一条「跟别集撞车照样报」的用例，防止把对比的依据也收没了。

**同类问题影响**：交付整个系列之前照旧不带参数查一遍，`--project` 过了不代表全系列过。`check_series.py` 仍要在工作区里面跑。

---
<a id="I-162"></a>
## I-162：规则 5 把指向目录的链接都报成未入库

**表因**：（2026-12-30 登记）README 里的链接指向一个目录（`./video/src/scenes/`，带不带尾斜杠都一样），里面的文件都在库里，[check_series.py](../../scripts/check_series.py) 规则 5 还是报 WARN「目标未入库」。

**根因**：`_is_tracked` 拿目标路径去 `git ls-files` 的清单里找。git 只记文件、不记目录，目录永远找不到。[I-089](#I-089) 加这条判据时只想着文件。

**定性**：错误修正 · T1（只影响 WARN，死链的 FAIL 判定没动）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。先看清单里有没有目标本身，没有、而它又是个目录时，再看清单里有没有它下面的文件，有就算入库。空目录、里面全是没入库文件的目录照报，净 clone 下来确实没有它们；`docs/` 和 `docs-old/` 这种只是开头一样的不会混。[test_check_series.py](../../tests/test_check_series.py) 加 3 条用例。

**后续防范**：拿路径去 `git ls-files` 的结果里比之前，先分清它是文件还是目录。

**同类问题影响**：指向子模块目录的链接照旧算入库，指向子模块里面某个文件的照旧报未入库，跟改前一样。

---
<a id="I-163"></a>
## I-163：qa 一帧没抽到，也报 FAIL 0 全过

**表因**：（2026-12-30 登记）句 id 打错，或者点了本集没有的幕，`qa --check` 只打一句「跳过未知句 id」，一帧没抽，接着打「自动体检 · FAIL 0 · WARN 0」，退出码 0，跟真查过一模一样。

**根因**：[qa_frames.py](../../scripts/qa_frames.py) 的默认抽帧把找不到的句和幕跳过去，剩下的拿去体检；一个不剩时也照跑，没东西可报就成了 FAIL 0。`--transition`、`--loop`、`--compare`、`--beat-heads` 抽不到时早就会报错，只漏了默认这条路。

**定性**：错误修正 · T1（门变严）。

**处理方式**：PR [#134](https://github.com/ThreeFish-AI/vibe-video/pull/134)（分支 `rsi-11-fixes`）。一帧都没抽到就报错退出，列出本集有哪些幕，不带 `--check` 也一样。点的几句里有一句抽得到，就照常查那一句，其余的点名跳过。没选「有一个找不到就报错」：一次点几句，错一个就全不查，耽误事。[test_qa_checks.py](../../tests/test_qa_checks.py) 加 7 条用例，[09 规格](../../references/09-render-qa.md) 补了一句。

**后续防范**：检查类命令报「0 个问题」之前，先确认查了不止 0 个。

**同类问题影响**：拿 `qa` 的退出码当绿灯的脚本，句 id 写错时现在会红。
