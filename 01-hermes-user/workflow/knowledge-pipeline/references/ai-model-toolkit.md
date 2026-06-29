# AI Model Toolkit Reference

## Usage Principle
永远用最好的模型做对应的事。这个工具箱覆盖视频/内容创作全链路。

## Model Matrix

| Role | First Choice | Alternative | Notes |
|------|-------------|-------------|-------|
| **LLM / 写作 / 剧本** | Claude (Sonnet 3.5/3.6/4.6) | 千问3 (需求路由) | Claude官方订阅，非API。千问3走硅基流动（低成本+免费额度） |
| **音视频转字幕** | Gemini Flash (2.5/3.5) | 通义听悟（偶尔） | 原生多模态，几乎无错，成本低 |
| **视频生成** | 即梦 C320 | 可灵 Kling (阿里云百炼) | C320是国货第一，1元/秒720P。除Google Veo外首选 |
| **视频特效** | Google Veo 3.1 | - | 换背景、手里变物品等特效编辑 |
| **语音合成/克隆** | MiniMax speech 2.8 HD | 千问3 TTS | 音色克隆、跨语种、情绪表达、呼吸唇齿音 |
| **数字人** | 十六数字人（向量方程） | - | 4K精度，嘴型匹配国内最好，大量合作 |
| **生图(品质)** | Midjourney Pro (Nobanana Pro) | - | 原生4K，提示词遵循极佳，中文会乱码 |
| **生图(性价比/中文)** | Nobanana 2 (Flux) | - | 速度快，中文渲染好，细节略低于Pro |
| **生图(复杂信息图)** | GPT Image 2 | - | 最多16张参考图，文字/logo修复强，有"机感" |
| **生图(成本优先)** | C Dream 4.0 | - | 火山方舟，已少用 |
| **模型测试** | OpenRouter | - | 测新模型用，接Claude Code会出问题 |

## Cost Reference
- 每月API费用（不含官方订阅）：约几千美金
- 用于几个小产品的生成量级

## Quick Decision Flow

```
内容创作需求
├── 写稿/剧本 → Claude
├── 视频生成 → 即梦 C320
├── 音频转文字 → Gemini Flash
├── 语音合成 → MiniMax
├── 数字人 → 十六
├── 生图
│   ├── 高品质 → Midjourney Pro
│   ├── 中文/快出 → Nobanana 2
│   └── 复杂信息图 → GPT Image 2
└── 需求路由/意图判断 → 千问3
```
