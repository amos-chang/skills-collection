# 视频制作 Skills 全景清单（2026-06-17 整理）

## Hermes 侧（.hermes/skills/）

| 技能 | 路径 | 说明 |
|------|------|------|
| seedance-forge | `.hermes/skills/seedance-forge/` | 2,269条真实Seedance提示词参考库，附搜索脚本 |
| seedance2-api | `.hermes/skills/seedance2-api/` | xskill.ai API 图生视频/文生视频 |
| self-media-content | `.hermes/skills/content-creation/self-media-content/` | 顺德凉菜店自媒体全流程（含Seedance模板、工具链） |
| hyperframes | Hermes 内置 hub skill | HTML合成视频（片头/字幕/叠画/动效卡片/口播合成） |
| manim-video | `.hermes/skills/creative/manim-video/` | 3Blue1Brown风格数学/算法动画 |
| comfyui | `.hermes/skills/creative/comfyui/` | ComfyUI 生图/视频/音频（本机或远程） |
| ascii-video | `.hermes/skills/creative/ascii-video/` | 视频/音频转彩色ASCII MP4/GIF |
| kling-3-0 | `.hermes/skills/agentspace-so-runcomfy-agent-skills/kling-3-0/` | 可灵Kling 3.0视频生成（RunComfy） |
| video-edit | `.hermes/skills/agentspace-so-runcomfy-agent-skills/video-edit/` | RunComfy视频编辑（Wan 2.7重绘/Kling 2.6运动控制） |

## .agents 侧（C:\.agents\skills\）

### Seedance 系列
- seedance-cli — CLI生成/跟踪/下载/管理Seedance视频
- seedance-prompt-en — 即梦Seedance 2.0 英文提示词编写
- seedance-2.0-prompter — Seedance 2.0 多模态提示词构建

### 通用视频生成
- ai-video-generation — Veo/Seedance/Wan/Grok多平台视频生成
- veo-3.2-prompter — Google Veo 3.2 提示词
- text-to-video — 文生视频
- image-to-video — 图生视频
- prompt-optimizer — 57种框架优化提示词，A/B对比测试

### 视频制作工作室
- videoagent-director — AI视频导演（分镜设计）
- videoagent-video-studio — AI视频制作工作室
- videoagent-image-studio — AI视频图像素材制作
- videoagent-audio-studio — AI视频音频/配乐制作

### 场景化视频
- explainer-video — 解说视频制作
- founder-video — 创始人出镜视频
- launch-video — 产品发布视频
- make-a-video — 通用视频制作
- product-video — 产品展示视频
- saas-video — SaaS产品视频
- startup-video — 创业公司视频

### 广告/平台视频
- tiktok-video-ad — 抖音/TikTok广告视频
- video-ad — 通用视频广告
- youtube-short-maker — YouTube Shorts制作

## Codex 侧（.codex/skills/）

无独立视频skill，但 `dbskill` 包内有内容/文案相关（dbs-content, dbs-hook, dbs-xhs-title等）。

## 外部工具

- **cheat-on-content**: https://github.com/XBuilderLAB/cheat-on-content — 内容创作辅助，用户已安装
- **VideoCuts-skills**: 口播视频自动剪口误/静音/语气词（Claude Code）
- **Video-Use**: 对话式视频编辑（粗剪/调色/字幕，Claude Code）

## 模型调度建议

| 任务 | 首选 | 备选 |
|------|------|------|
| 写剧本/口播稿 | Claude | — |
| 视频生成 | Seedance 2.0 | 可灵Kling |
| 视频后期合成 | HyperFrames | 剪映 |
| 语音克隆/配音 | MiniMax speech 2.8 HD | 千问3 TTS |
| 数字人口播 | 十六数字人（4K） | — |
| 音视频转逐字稿 | Gemini Flash | 通义听悟 |
| 生图高品质 | Midjourney Pro | — |
| 生图中文字 | GPT Image 2 | Nobanana2(Flux) |
| 需求路由 | 千问3（硅基流动） | — |
