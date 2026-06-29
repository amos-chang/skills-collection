---
name: seedance2-api
description: End-to-end AI video generation from storyboard concept to final output. Uses Seedream 4.5 (text-to-image / image editing) and Seedance 2.0 (video generation) via xskill.ai API. Supports multiple aspect ratios, durations, and two function modes (omni_reference / first_last_frames).
license: MIT
---

# Seedance 2.0 Storyboard & Video Generation

End-to-end workflow from concept to final video: Storyboard → Reference images → Submit video task → Get results.

## Prerequisites

Set your xskill.ai API key:

```bash
export XSKILL_API_KEY="***"
```

Get your API Key: https://www.xskill.ai/#/v2/api-keys

The Python API client is at `~/.hermes/skills/seedance2-api/scripts/seedance_api.py`. If it's missing, clone it from https://github.com/hexiaochun/seedance2-api or source it from xskill.ai.

## Step 1: Understand the User's Idea

Collect the following information (proactively ask if anything is missing):

- **Story concept**: one-sentence summary of the video
- **Duration**: 4–15 seconds
- **Aspect ratio**: 16:9 / 9:16 / 1:1 / 21:9 / 4:3 / 3:4
- **Visual style**: realistic / animation / ink wash / sci-fi / cyberpunk, etc.
- **Assets**: existing images/videos/audio, or need AI generation
- **Function mode**: first & last frame control (`first_last_frames`) or default omni mode (`omni_reference`)

## Step 2: Deep Dive (5 Dimensions)

Guide the user through each dimension for richer detail:

- **Content** – Who is the subject? What are they doing? Where?
- **Visuals** – Lighting, color palette, texture, mood
- **Camera** – Push in / pull out / pan / tilt / track / orbit / crane
- **Motion** – Subject actions and pacing
- **Audio** – Music style, sound effects, dialogue

## Step 3: Build Storyboard Structure

Break down shots along the timeline using this formula:

```
[Style] _____ style, _____ seconds, _____ ratio, _____ mood

0-Xs: [Camera movement] + [Visual content] + [Action description]
X-Ys: [Camera movement] + [Visual content] + [Action description]
...

[Audio] _____ music + _____ SFX + _____ dialogue
[References] @image_file_1 _____, @video_file_1 _____
```

## Step 4: Generate Reference Images (If Needed)

If the user has no existing assets, use Seedream 4.5 to generate character art, scenes, first/last frames, etc.

### Text-to-Image

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py submit \
  --model "fal-ai/bytedance/seedream/v4.5/text-to-image" \
  --params '{"prompt":"An astronaut in a white spacesuit...","image_size":"landscape_16_9","num_images":1}'
```

### Image Editing (Modify Existing Images)

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py submit \
  --model "fal-ai/bytedance/seedream/v4.5/edit" \
  --params '{"prompt":"Change the background to a forest","image_urls":["https://..."],"image_size":"landscape_16_9"}'
```

### Poll Image Results

Images typically complete in 1–2 minutes.

Auto-poll (recommended for images, interval 10s, timeout 180s):

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py poll \
  --task-id "TASK_ID_HERE" --interval 10 --timeout 180
```

Single query:

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py query \
  --task-id "TASK_ID_HERE"
```

### `image_size` Reference

| Aspect Ratio | Recommended `image_size` | Note |
|---|---|---|
| 16:9 | `landscape_16_9` | Landscape |
| 9:16 | `portrait_16_9` | Portrait |
| 4:3 | `landscape_4_3` | Landscape |
| 3:4 | `portrait_4_3` | Portrait |
| 1:1 | `square_hd` | Square |
| 21:9 | `landscape_16_9` | Approximate ultrawide |

## Step 5: Compose the Final Prompt

Merge the storyboard structure and reference images into the final prompt:

- Use `@image_file_1`, `@image_file_2`, etc. to reference images in the `image_files` array
- Use `@video_file_1`, etc. to reference videos in the `video_files` array
- Use `@audio_file_1`, etc. to reference audio in the `audio_files` array

Reference syntax example:

```
@image_file_1 as character reference, follow @video_file_1 camera movement, with @audio_file_1 as background music
```

**Important:** The Nth URL in `image_files` maps to `@image_file_N`. `video_files` and `audio_files` are independently numbered.

## Step 6: Submit Video Task

### Upload Local Images

```bash
# Upload from URL
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py upload \
  --image-url "https://example.com/image.png"

# Upload local file
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py upload \
  --image-path "/path/to/local/image.png"
```

### Submit Seedance 2.0 Task (Omni Reference Mode)

- `model_id`: `st-ai/super-seed2`
- `parameters`:
  - `prompt`: the full prompt from Step 5
  - `functionMode`: `omni_reference` (default, can be omitted)
  - `image_files`: reference image URL array (up to 9, order matches `@image_file_1/2/3...`)
  - `video_files`: reference video URL array (up to 3, total duration ≤ 15s)
  - `audio_files`: reference audio URL array (up to 3)
  - `ratio`: aspect ratio (`16:9` / `9:16` / `1:1` / `21:9` / `4:3` / `3:4`)
  - `duration`: integer length (4–15)
  - `model`: `seedance_2.0_fast` (default, faster) or `seedance_2.0` (standard quality)

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py submit \
  --model "st-ai/super-seed2" \
  --params '{
    "prompt": "Cinematic realistic sci-fi style, 15 seconds, 16:9...",
    "functionMode": "omni_reference",
    "image_files": ["https://img1.png", "https://img2.png"],
    "ratio": "16:9",
    "duration": 15,
    "model": "seedance_2.0_fast"
  }'
```

### Submit Seedance 2.0 Task (First & Last Frames Mode)

- `model_id`: `st-ai/super-seed2`
- `parameters`:
  - `prompt`: video description prompt
  - `functionMode`: `first_last_frames`
  - `filePaths`: image URL array (0 = text-to-video, 1 = first frame, 2 = first & last frames)
  - `ratio`: aspect ratio
  - `duration`: integer length
  - `model`: `seedance_2.0_fast` or `seedance_2.0`

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py submit \
  --model "st-ai/super-seed2" \
  --params '{
    "prompt": "Camera smoothly transitions from first frame to last frame, fluid motion",
    "functionMode": "first_last_frames",
    "filePaths": ["https://first-frame.png", "https://last-frame.png"],
    "ratio": "16:9",
    "duration": 5,
    "model": "seedance_2.0_fast"
  }'
```

## Step 7: Poll for Video Results

Video generation takes approximately 10 minutes.

**Polling strategy:**
- After submission, inform the user: "Video is generating, estimated ~10 minutes"
- First query after 60 seconds
- Then every 90 seconds
- Report status to the user after each query

Recommended: auto-poll (runs in foreground, interval 30s, timeout 600s):

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py poll \
  --task-id "TASK_ID_HERE" --interval 30 --timeout 600
```

Progress is printed to stderr; final JSON result is printed to stdout when complete.

Manual single query:

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py query \
  --task-id "TASK_ID_HERE"
```

**Status reference:**

- `pending` → "Queued..."
- `processing` → "Generating..."
- `completed` → Extract the video URL and present to the user
- `failed` → Report the error; suggest adjusting the prompt and retrying

## Model Parameters Quick Reference

### Seedream 4.5 Text-to-Image

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt` | string | Yes | Image description |
| `image_size` | string | No | `auto_2K` / `auto_4K` / `square_hd` / `portrait_4_3` / `portrait_16_9` / `landscape_4_3` / `landscape_16_9` |
| `num_images` | int | No | 1–6, default 1 |

### Seedream 4.5 Image Editing

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt` | string | Yes | Editing instructions, reference images as Figure 1/2/3 |
| `image_urls` | array | Yes | Input image URL list |
| `image_size` | string | No | Same as above |
| `num_images` | int | No | 1–6, default 1 |

### Seedance 2.0 Video (Omni Reference Mode)

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt` | string | Yes | Storyboard prompt, use `@image_file_N` / `@video_file_N` / `@audio_file_N` |
| `functionMode` | string | No | `omni_reference` (default) |
| `image_files` | array | No | Reference image URL array (up to 9) |
| `video_files` | array | No | Reference video URL array (up to 3, total ≤ 15s) |
| `audio_files` | array | No | Reference audio URL array (up to 3) |
| `ratio` | string | No | `21:9` / `16:9` / `4:3` / `1:1` / `3:4` / `9:16` |
| `duration` | integer | No | 4–15, default 5 |
| `model` | string | No | `seedance_2.0_fast` (default) / `seedance_2.0` |

### Seedance 2.0 Video (First & Last Frames Mode)

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt` | string | Yes | Video description prompt |
| `functionMode` | string | Yes | `first_last_frames` |
| `filePaths` | array | No | Image URL array (0 = text-to-video, 1 = first frame, 2 = first & last) |
| `ratio` | string | No | `21:9` / `16:9` / `4:3` / `1:1` / `3:4` / `9:16` |
| `duration` | integer | No | 4–15, default 5 |
| `model` | string | No | `seedance_2.0_fast` (default) / `seedance_2.0` |

## Seedance 2.0 Limitations

- Realistic human face uploads are not supported
- Maximum 12 files: images ≤ 9 + videos ≤ 3 + audio ≤ 3
- Total video/audio reference duration ≤ 15 seconds
- Video references consume more credits

## API Key & Balance

Check account balance:

```bash
python ~/.hermes/skills/seedance2-api/scripts/seedance_api.py balance
```

---

## 安装备注 & 故障排查

### 环境

- **安装日期**: 2026-06-12
- **Windows 主机**, Hermes Agent 运行在 WSL2
- **网络**: GitHub 被墙，需通过 Windows 系统代理 `127.0.0.1:2023` 访问
- **git 代理配置**（全局）:
  ```
  git config --global http.proxy http://127.0.0.1:2023
  git config --global https.proxy http://127.0.0.1:2023
  ```
  关 VPN 后如 git 报连接错误，需清除：
  ```
  git config --global --unset http.proxy
  git config --global --unset https.proxy
  ```

### 缺失文件

⚠️ **`scripts/seedance_api.py` 缺失** — 原 repo（https://github.com/hexiaochun/seedance2-api）当前版本（2026-06-12 shallow clone）只包含 `SKILL.md`，不含此 Python 脚本。该脚本是调用 xskill.ai API 的核心客户端（submit/query/poll/upload/balance 命令）。

**可能获取途径**:
1. xskill.ai 平台直接下载
2. 等 repo 后续更新
3. 检查是否有其他分支包含此文件

**如果脚本存在但路径不对**：安装路径为 `~/.hermes/skills/seedance2-api/scripts/seedance_api.py`

### API Key

环境变量名: `XSKILL_API_KEY`
获取地址: https://www.xskill.ai/#/v2/api-keys

### 运行时故障排查清单

调用此 skill 遇到问题时，按顺序检查：

1. **脚本是否存在** — `ls ~/.hermes/skills/seedance2-api/scripts/seedance_api.py`
2. **API Key 是否设置** — `echo $XSKILL_API_KEY | head -c 10`
3. **网络是否通** — `curl -sI --connect-timeout 5 https://api.xskill.ai` (如被墙需开 VPN + 确认代理端口 2023)
4. **requests 库是否安装** — `pip install requests`
5. **git 代理是否还在**（关 VPN 后 git 报错时检查）— `git config --global --get http.proxy`
