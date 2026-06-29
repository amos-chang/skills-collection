# 会话案例：多 AI 交叉验证工作流（2026-06-24）

## 背景
用户需要批量下载微信视频号视频（200-300个），探讨了多种技术方案的可行性。

## 工作流
用户对技术方案的态度：不信任单 AI 的判断，要求多 AI 交叉验证。

### 完整流程
1. Hermes 提出方案（Fiddler 抓包方案）
2. Hermes 生成文档 -> 保存到桌面，方便用户复制给其他 AI
3. 用户分发给多个 AI -> 发给 Kimi、Codex、GLM 分别评估
4. 各个 AI 给出反馈 -> 用户把反馈带回给我讨论
5. Hermes 综合各方意见 -> 指出共识和分歧点
6. 用户亲自判断 -> 用户给出自己的分析，我尊重
7. 实际行动 -> 测试最可行的方案

### 用户角色定位
- Codex: 拿主意、定方案、评估可行性
- Kimi: 视觉分析、读截图、拆解界面/流程
- GLM: 技术深度分析、原理性解释
- Hermes (me): 落地执行、生成文档、做测试、综合各方意见
- 用户本人: 最终决策者，基于各方意见做判断

## 技术调研案例：视频号下载方案评估

### 评估的方案
| 方案 | 送审 AI | 结论 |
|------|---------|------|
| Fiddler 抓包 PC 微信 | Kimi + Codex + GLM | SSL Pinning 大概率拦死，且有证书风险 |
| mitmproxy 替代 Fiddler | Codex + GLM | 同样绕不过 SSL Pinning |
| 缓存直取 (Documents/WeChat Files) | Kimi (提出) | 实际路径是 Documents/xwechat_files/，且视频号视频不落盘 |
| ChannelsDownloader | Codex + GLM | 闭源第三方工具，随时可能失效 |
| 安卓模拟器 + SSL Unpinning | Codex + GLM | 技术门槛高，有封号风险 |
| 小程序解析法 | (用户认可) | 最稳，无风险，但逐个操作慢 |

### 关键发现
1. PC 微信新版（xwechat）缓存路径不是旧的 Documents/WeChat Files，而是 Documents/xwechat_files/
2. 视频号视频在 xwechat 中不缓存为明文 .mp4
3. SSL Pinning 是绕不过的硬墙 — 微信走 Tencent 自研协议 mmtls
4. Fiddler 根证书私钥明文存在 %APPDATA%/Fiddler2/

### 最终务实路线
小程序解析法逐个操作，200个视频每天顺手存几个，一个月搞定。

## 用户偏好总结
- 零风险方案优先（即使慢）
- 生成桌面文件方便复制给其他 AI
- 不接受需要装证书/代理/root 的方案
- 不能再走 scribe-transcribe 的老路
- 不接受敷衍式"搜一堆丢 MD"
