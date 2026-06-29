---
name: knowledge-pipeline
description: Process downloaded content (video/audio/PDF/web/course) into structured, searchable knowledge base. Covers the full pipeline from raw media to indexed Markdown.
category: workflow
---

# Knowledge Pipeline

## Overview

Transform raw content into reusable knowledge assets. The pipeline:

```
采集 → 转文字 → 清洗 → 结构化(Markdown) → 分类 → 入库 → 检索
```

## Core Principle

**先跑通流水线，再堆技术栈。**
- 不要囤积：1000个视频/500篇文章不结构化 = 电子垃圾
- 不要过早引入向量库/RAG/Chroma/GraphRAG
- Markdown + 文件夹 + 全文搜索 先跑半年（500-1000篇后再考虑升级）

## Recommended Directory Structure

```
C:\AI\Knowledge\
├── Inbox\           # 所有转录结果先进这里待处理
├── AI\              # AI工具/模型相关
├── Marketing\       # 营销/商业案例
├── Restaurant\      # 餐饮/凉菜店相关
├── Video\           # 视频号/短视频运营
├── Agent\           # Agent相关
├── Prompt\          # Prompt工程
└── Archive\         # 归档旧资料
```

## File Naming Convention

```
YYYY-MM-DD_Source_Topic.md
YYYY-MM-DD_Source_Platform_Topic.md
```

Examples:
- `2026-06-11_AI创业课程.md`
- `2026-06-11_B站_视频号运营.md`
- `2026-06-11_营销案例_蜜雪冰城.md`

## Processing Steps

### 1. Collection (采集)
Sources: video platforms (Bilibili, WeChat Channels), courses, PDFs, web pages.

### 2. Transcribe (转文字)
- Audio/video: Whisper (local) or 通义听悟 (cloud, for occasional use)
- Preferred: anything that produces clean text output

### 3. Clean (清洗)
Remove artifacts, filler words, repetition. Verify key terms are accurate.

### 4. Structure (结构化)
Transform raw transcript into structured Markdown:

```markdown
# Title

## Core Ideas
1. ...
2. ...
3. ...

## Methodology
### Topic A
...
### Topic B
...

## Cases
- ...

## Actionable Items
- [ ] Action 1
- [ ] Action 2

## Key Quotes
- "..."
```

**Why this step matters**: structured markdown is 10x more valuable than raw text. It becomes immediately searchable, quotable, and actionable.

### 5. Classify (分类)
Move from Inbox/ to appropriate subdirectory based on content topic.

### 6. Index (入库)
Maintain a simple index file (INDEX.md) listing all entries with tags.

## User Preferences
- Keep it practical. No theory without execution.
- Commands should be in copy-paste format (独立代码块).
- "先跑通流水线验证方向，再上自动化" — validate the pipeline manually first, then consider automation.
- 不要擦屁股：宁可慢点问清楚，也别替用户做假设然后搞砸。

## Model Toolkit
See `references/ai-model-toolkit.md` for the full model matrix. TL;DR:
- Claude for writing/剧本, Gemini Flash for transcription, 即梦C320 for video
- MiniMax for voice, 十六数字人 for digital human, Midjourney/Nobanana2/GPT Image2 for images
- 千问3 for routing/intent (硅基流动, low-cost)

## Pitfalls to Avoid
- Don't start collecting before the pipeline is defined.
- Don't use start.bat for scribe-transcribe (file has Chinese encoding issues in Windows cmd) — use manual PowerShell commands instead.
- Don't jump to vector databases/RAG too early.
- When the user says "算了", move on — they've decided against this path.
- Always verify current state before assuming anything works.
- B站下载有反爬限制（HTTP 412）：从海外IP/WSL2访问时被拦。需要浏览器cookies或从国内IP下载。参见 `references/bilibili-download-troubleshooting.md`.
  - **Cookie文件必须只保留B站条目**，否则Python 3.14的cookiejar解析器会报错。
  - **WSL2的Python 3.14有cookiejar bug**，Windows/Hermes venv Python可正常解析。
- yt-dlp 装在此系统的 Hermes venv 中（无独立 exe），需用 `python -m yt_dlp` 调用，不能用裸 `yt-dlp` 命令。
- **Proxy冲突**：如果先跑了wx-dl.exe（视频号代理在2023端口），yt-dlp可能继承HTTP_PROXY/HTTPS_PROXY环境变量导致连不上。需要清除环境变量后再跑：
  ```powershell
  $env:HTTP_PROXY=""; $env:HTTPS_PROXY=""; yt-dlp [args]
  ```
- **execute_code sandbox中的ffmpeg**：subprocess.run不继承当前PATH，需用`--ffmpeg-location DIR`显式指定。
- 通义听悟界面操作没实际验证过，不给具体指导。
