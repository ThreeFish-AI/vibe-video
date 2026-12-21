# GSAP 3.15.1（vendored）

`gsap.min.js` 原样取自 npm 包 `gsap@3.15.1` 的 `dist/gsap.min.js`，未做任何修改。

| 项 | 值 |
|---|---|
| 来源 | <https://registry.npmjs.org/gsap/-/gsap-3.15.1.tgz> |
| 包完整性（npm `dist.integrity`，下载后已复核） | `sha512-63yjWRFWj3QRP1UOuD8kcidCcy3nxb1mMRpwHr/xJRvPfm9GtWOXFAYUiL0ro1fgPq2nY53LR+98pAgy9BumBg==` |
| 文件 SHA-256 | `3d1bea374ab1b703cc5c4105358eec63c4465efdc573931dc116e34a0a190c1b` |
| 许可 | GreenSock Standard "No Charge" License：<https://gsap.com/standard-license>（不是 OSI 许可；文件头保留版权声明） |

为什么 vendor 而不走 CDN 或 npm 依赖：HyperFrames 上游样例从 jsdelivr 拉 GSAP，渲染期依赖网络不可接受；钉死一份文件，两次渲染才能逐字节复现。许可登记见 vibe-video skill 的 `references/PIPELINE.md` 第八节，升级流程见 `references/08b-hyperframes-implementation.md`。

本文件与 `gsap.min.js` 同属骨架 frozen 档，改动须连同 skill 仓模板一起走 RSI。
