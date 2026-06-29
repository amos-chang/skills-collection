# 视频制作技能清单（2026-06-17）

## Hermes（.hermes/skills/）

| 技能 | 类型 | 说明 | 加载方式 |
|------|------|------|---------|
| seedance-forge | 提示词库 | 2,269条真实Seedance提示词参考 | `skill_view(name='seedance-forge')` |
| seedance2-api | API生成 | xskill.ai API: Seedream 4.5生图+Seedance 2.0成片 | `skill_view(name='seedance2-api')` — 缺seedance_api.py脚本 |
| self-media-content | 自媒体 | 顺德凉菜店专属: 剧本/标题/提示词/工具链 | `skill_view(name='self-media-content')` |
| hyperframes | 视频合成 | HTML合成: 片头/字幕/叠画/动效/口播 | `skill_view(name='hyperframes')` — Hermes内置hub skill |
| manim-video | 动画 | 3Blue1Brown风格数学/算法动画 | `skill_view(name='manim-video')` |
| comfyui | 多模态 | ComfyUI生图/视频/音频（本机或远程） | `skill_view(name='comfyui')` |
| ascii-video | ASCII视频 | 视频/音频转彩色ASCII MP4/GIF | `skill_view(name='ascii-video')` |
| kling-3-0 | 视频生成 | 可灵Kling 3.0（RunComfy） | `skill_view(name='kling-3-0')` |
| video-edit | 视频编辑 | RunComfy: Wan 2.7/Kling 2.6 | `skill_view(name='video-edit')` |

## .agents（C:\.agents\skills\）

| 技能 | 说明 |
|------|------|
| seedance-cli | Seedance CLI: 生成/跟踪/下载/管理视频 |
| seedance-prompt-en | 即梦Seedance 2.0英文提示词编写 |
| seedance-2.0-prompter | Seedance 2.0多模态提示词构建 |
| ai-video-generation | 多平台视频生成（Veo/Seedance/Wan/Grok） |
| veo-3.2-prompter | Google Veo 3.2提示词 |
| text-to-video | 文生视频 |
| image-to-video | 图生视频 |
| prompt-optimizer | 57种框架优化提示词, A/B测试 |
| videoagent-director | AI视频导演（分镜设计） |
| videoagent-video-studio | AI视频制作 |
| videoagent-image-studio | AI视频图像素材 |
| videoagent-audio-studio | AI视频配乐/音效 |
| explainer-video | 解说视频 |
| founder-video | 创始人出镜视频 |
| launch-video | 产品发布视频 |
| make-a-video | 通用视频制作 |
| product-video | 产品展示视频 |
| saas-video | SaaS产品视频 |
| startup-video | 创业公司视频 |
| tiktok-video-ad | 抖音/TikTok广告 |
| video-ad | 通用视频广告 |
| youtube-short-maker | YouTube Shorts制作 |
| cheat-on-content | 内容创作辅助（文案结构/钩子/框架）— https://github.com/XBuilderLAB/cheat-on-content |

## 工作流推荐

```
灵感/对标录屏 → self-media-content写剧本 → Seedance生镜头
    → HyperFrames合成（加字幕/片头/配乐）→ 成片发布
```

### 模型调度

| 任务 | 首选 | 备选 |
|------|------|------|
| 写剧本/口播稿 | Claude | — |
| 视频生成（实拍素材） | Seedance 2.0 | 可灵Kling |
| 视频后期合成 | HyperFrames | 剪映 |
| 语音克隆/配音 | MiniMax speech 2.8 HD | 千问3 TTS |
| 数字人口播 | 十六数字人（4K） | — |
| 音视频转逐字稿 | Gemini Flash | 通义听悟 |
| 生图 | Midjourney Pro | GPT Image 2 / Nobanana2(Flux) |
