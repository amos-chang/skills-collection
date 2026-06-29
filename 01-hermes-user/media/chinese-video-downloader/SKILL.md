---
name: chinese-video-downloader
description: Download video/audio from Chinese platforms (WeChat Channels, Bilibili) for content creation pipelines. Covers scribe-transcribe for 视频号和 yt-dlp for B站, plus the end-to-end validation flow.
category: media
---

# Chinese Platform Video Downloader

## When to Load

- User wants to download content from Bilibili (B站) for content creation pipelines
- User needs metadata from WeChat Channels (视频号) — API still works for single-video lookup but actual download is broken
- User is building a content pipeline: download → transcribe → analyze
- User needs to validate source access before building automation

## User Preferences（视频号相关）

- **不要建议手动操作工作流** — 用户厌恶逐个分享视频、手动翻找、手动滑屏定位等人工操作。优先尝试自动化方案（API 探针、Puppeteer、PC 微信内部探针、pyautogui 录制），仅在所有自动方案均确认不可行后才提手动兜底。
- **视频号排序随机已知问题** — PC 微信视频号主页 feed 非时间倒序，不是配置问题。不要在按时间排序上浪费精力。
- **能协作其他 AI 解决的，优先协作** — 用户接受截图后交给其他多模态 AI（如 Kimi）读取信息，再交由本 Agent 写脚本。
- **命令必须一行内** — 需要复制到 PowerShell 运行的命令必须写在一行，不能换行。
- **脚本输出必须 flush** — pyautogui 等脚本的 `print()` 必须加 `flush=True`，否则 PowerShell 下输出不可见。

## Validation-First Principle

**Always validate in phases — never build automation on top of a broken pipeline:**

```
Phase 1: Source access — can I download a single video? (bottleneck)
Phase 2: Processing — can I transcribe/convert it?
Phase 3: Integration — can I feed into Hermes/knowledge base?
```

**Golden rule:** Do NOT build tooling or automation until Phase 1 is proven.

---

## ⚠️ 微信视频号现状 (2026-06-22 确认)

| 手段 | 状态 | 说明 |
|------|------|------|
| scribe-transcribe MITM 代理下载 | ❌ 已失效 | 微信升级了技术栈，wx-dl.exe 无法拦截视频流。`channels.available: false` 且 API 返回空 |
| 公开 API 搜索账号 | ❌ 需鉴权 | `feed/search`、`feed/get_userpage`、`search/search` 均返回"请求异常" |
| `get_feed_info` 查单条元数据 | ✅ 仍可用 | 需有效 shortUri + 正确的 Referer/Origin 头 |
| PC 微信视频号主页 feed | ⚠️ 随机排序 | 非时间倒序，无法定点录指定视频 |
| 浏览器打开 channels 页面 | ⚠️ SPA 空壳 | 无 SSR，需 WeChat 登录才能渲染 |

**核心判断：微信视频号的内容管道已经大幅收窄，不要依赖任何下载工具。** 替代方案见下方"替代方案"章节。

---

## WeChat Channels (视频号) — ⚠️ DEPRECATED: scribe-transcribe

### Tool Overview
- **Local path**: `C:\Users\Amos\scribe-transcribe\`
- **Downloader binary**: `bin\wx-dl.exe` (Go MITM proxy, ~36MB)
- **Python launcher**: `main.py serve` (via Hermes venv Python)
- **Proxy port**: 2023 (MITM)
- **API port**: 2022 (status/tasks)

### Prerequisites
- `wx-dl.exe` compiled (Go cross-compile from WSL2: `GOOS=windows GOARCH=amd64 go build`)
- `requests` Python package (usually already installed via Hermes)
- ffmpeg (for audio extraction, optional for download phase)

### Service Persistence (Critical)

wx-dl.exe runs as a persistent Windows process — it stays alive across Hermes sessions. **The service is likely already running** even if you haven't started it this session. Do not blindly restart.

### Check if Already Running

Before starting, verify the service is alive:

```powershell
netstat -ano | findstr 2022       # check if port 2022 is LISTENING
```

Then confirm API response (use Python/execute_code, not bash curl — MSYS garbles binary responses):
```python
import requests
r = requests.get("http://127.0.0.1:2022/api/status", timeout=5)
print(r.json())  # {"code":0,"data":{"channels":{"available":false},"version":"260507"},"msg":"ok"}
```

If the API responds, **the service is already running** — skip startup.

### Startup (Only When Service Is Down)

**Approach A: Direct wx-dl.exe (recommended — simpler, more reliable)**

```bash
# From WSL2 bash via terminal:
cmd.exe /c "C:\Users\Amos\scribe-transcribe\bin\wx-dl.exe"
```

This launches the Go MITM proxy directly. No Python wrapper, no subprocess management. The service starts on port 2022 (API) + port 2023 (MITM proxy). Avoids all Python wrapper fragility.

**Approach B: Python main.py serve (alternative)**

```powershell
# Use full Python path if system Python is not in PATH
C:\\Users\\Amos\\AppData\\Local\\hermes\\hermes-agent\\.venv\\Scripts\\python main.py serve
```

**Important:** If `python --version` returns nothing in PowerShell, system Python is not in PATH. Use the Hermes venv Python path above. The `where python` command will also show nothing in this case.

**Important:** `main.py serve` spawns wx-dl.exe as a subprocess, then polls the API (`wait_ready`). This can fail silently if:
- The subprocess stdout capture (`_stream_output` thread) produces no visible output in Hermes background process logs
- `wait_ready` times out (15s default) and the script exits without warning
- The child wx-dl.exe dies while the Python wrapper stays alive

**When `main.py serve` fails (no API response after 15-20s), fall back to Approach A (direct wx-dl.exe).**

Keep this terminal window open — closing it stops the service.

**Note on background process stdout:** Whether using Approach A or B, when launched as a Hermes background process (`terminal(background=true)`), stdout from both the Python wrapper AND wx-dl.exe itself does NOT appear in the Hermes process log. This is normal — the service is still running. **Do not rely on process log output to verify the service.** Use the API endpoint instead.

### Testing Download (DEPRECATED — WeChat has patched this)
The MITM proxy approach (port 2023) no longer works for intercepting WeChat Channels video streams. This section is kept for reference only.
1. Service is running with `python main.py serve`
2. Configure HTTP proxy on phone or browser to `DEVICE_IP:2023`
   - **Phone**: same WiFi → WiFi settings → HTTP proxy → Manual → server=PC IP, port=2023
   - **Browser**: Settings → Proxy → Manual → 127.0.0.1:2023
3. Find local IP: `ipconfig | findstr IPv4`
4. Open WeChat Channels → download button should appear on videos

### Common Issues
- **start.bat encoding broken**: `.bat` file with Chinese characters saved as UTF-8 garbles in Windows cmd. Use `python main.py serve` directly instead.
- **No download button**: Proxy not configured in browser/phone, or proxy port is wrong.
- **wx-dl.exe not found**: Need to cross-compile. See cross-platform-deployment skill.
- **Service already running on port 2022**: Check before starting (see "Check if Already Running" above). See `references/scribe-transcribe-api-reference.md` for diagnostic commands.
- **Background process shows no output**: Normal — the Python wrapper's subprocess stdout capture doesn't flush to Hermes process log. Verify via API instead.

### 替代方案（下载已失效时的出路）

**首选：pyautogui 自动录屏（多视频时推荐）**
当需要全量获取某账号所有视频时，协同另一多模态 AI（如 Kimi）完成自动化：
1. 用户逐屏截图账号主页 → 发给 Kimi
2. Kimi 读取每屏视频时长 + 窗口布局参数
3. AI Agent 根据参数写 pyautogui + ffmpeg 脚本
4. 用户运行脚本，自动挨个点视频→录屏→关闭→循环
5. 自动滚动加载更多 → 直到全部录完

详见 `references/pc-wechat-pyautogui-recording-workflow.md`。

**可选方案 B：scrcpy 手机投屏 + ADB 自动录制（侧重手机端）**

当用户在手机上浏览视频号（而非 PC 微信）时，scrcpy 方案更直接：
- 手机 USB 连接电脑 → scrcpy 投屏并录像
- ADB 模拟点击缩略图 + 返回键
- 一次录 12 条（3列×4行），ffmpeg 切割成独立文件
- 坐标和时长依赖截图 + Kimi 多模态 AI 读取

详见 `references/scrcpy-channel-recording-workflow.md`。
模板文件：`templates/channel-recorder.ps1`（自动点击）、`templates/record-simple.ps1`（纯录屏，需手动停止）、`templates/auto-record.ps1`（纯录屏 + 自动停止）、`templates/calibrate.ps1`、`templates/channel-config-template.json`

**用户偏好：** 不要建议手动操作工作流。先尝试自动化方案（API 探针、Puppeteer、PC 微信内部探针），只有确认所有自动方案不可行后才提手动/录屏兜底。脚本应设计为可复用的 CONFIG 字典模式（见 `templates/pyautogui-wechat-recording-template.py`），换账号只需改配置参数，不修改代码逻辑。

当用户需要获取微信视频号内容但下载不可行时，按优先级尝试：

**1. 用户已有 PC 微信主页 → 录屏兜底**
   - 用 `C:\Users\Amos\Videos\record-ref.ps1` 录指定窗口
   - 问题：PC 微信视频号主页 feed 随机排序，非时间倒序
   - 解法：在主页搜关键词或逐页翻，录到目标视频后手动剪辑

**2. 用户有目标账号名 → 找 shortUri**
   - 让用户在 PC 微信中点开账号任意一个视频 → 分享 → 复制链接
   - 链接格式：`https://weixin.qq.com/sph/{shortUri}` 或 `channels.weixin.qq.com/...?id=...`
   - 拿到 shortUri 后调 `get_feed_info` 拿元数据

**3. 需要全部视频列表 → 目前无解**
   - 账号搜索 API 需要 WeChat 登录鉴权（返回"请求异常"）
   - PC 微信不暴露账号 ID/exportId 给外部
   - 浏览器打开 channels 页面是 SPA 空壳
   - PC 微信 feed 随机排序无法批量抓取

### Metadata API (No Download Needed)

Before committing to a full download, you can inspect video metadata (author, description, engagement stats, timestamps) via the Channels API directly — no proxy or authentication required. See `references/weixin-channels-metadata-api.md` for the full reverse-engineering guide, including endpoint discovery, request format, and Python example.

Quick start:
```bash
curl -s -X POST 'https://channels.weixin.qq.com/finder-preview/api/feed/get_feed_info' \
  -H 'Content-Type: application/json' \
  -H 'Origin: https://channels.weixin.qq.com' \
  -H 'Referer: https://channels.weixin.qq.com/finder-preview/pages/sph?id=ALT4nXSJOb' \
  -d '{"shortUri":"ALT4nXSJOb","baseReq":{}}' | python -m json.tool
```

---

## Bilibili (B站) — yt-dlp

### Install

**Windows (winget):**
```powershell
winget install yt-dlp.yt-dlp
```

**Windows (pip, Hermes venv):**
```powershell
C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\pip install yt-dlp -i https://pypi.tuna.tsinghua.edu.cn/simple
```
Then run via: `python -m yt_dlp [args]`

**WSL2 (pip with --break-system-packages):**
```bash
pip install yt-dlp --break-system-packages -i https://pypi.tuna.tsinghua.edu.cn/simple
```
yt-dlp will be at `~/.local/bin/yt-dlp`. Add to PATH or use full path.

**Note:** `sudo apt install yt-dlp` requires sudo password and may time out in background processes. Pip install is preferred in WSL2.

### Prerequisites

1. **ffmpeg** — required for audio extraction (`-x` flag). Install via winget or download from GitHub releases. See `references/ffmpeg-windows-setup.md`.
2. **Bilibili cookies** — many Bilibili pages return HTTP 412 without logged-in cookies. Export cookies from browser (Netscape format).

### Bypassing Bilibili 412 Errors

Bilibili blocks unauthenticated requests with HTTP 412. Solution: export cookies from a logged-in browser session.

**Export cookies:**
1. Install "Get cookies.txt" (Chrome/Edge extension)
2. Log into bilibili.com in browser
3. Export cookies → save as `cookies.txt`

**Clean cookie file (critical):**
The exported file often contains non-Bilibili domains (msn.cn, msn.com) with empty values, which break yt-dlp's Netscape parser on Python 3.14. Always clean to only Bilibili entries:
```bash
head -4 cookies_all.txt > cookies.txt
grep -i bilibili cookies_all.txt >> cookies.txt
```

**Usage:**
```powershell
python -m yt_dlp --cookies cookies.txt "https://www.bilibili.com/video/BVxxxxxxxx"
```

### Proxy Conflict with wx-dl.exe

If `wx-dl.exe` (WeChat proxy on port 2023) is running, yt-dlp may try to use it as a system proxy, causing connection failures. Fix:
```powershell
# Clear proxy env vars before running yt-dlp
$env:HTTP_PROXY=""
$env:HTTPS_PROXY=""
python -m yt_dlp --cookies cookies.txt [args]
```

### Download Commands

**Full video (mp4):**
```powershell
yt-dlp "https://www.bilibili.com/video/BVxxxxxxxx"
```

**Audio only (for transcription):**
```powershell
yt-dlp -x --audio-format m4a "https://www.bilibili.com/video/BVxxxxxxxx"
```

**Entire user's video list:**
```powershell
yt-dlp -x --audio-format m4a --output "%%(playlist_index)02d-%%(title)s.%%(ext)s" "https://space.bilibili.com/UID/video"
```

**With subtitles (if available):**
```powershell
yt-dlp --write-subs --sub-langs all "https://www.bilibili.com/video/BVxxxxxxxx"
```

### Output Files
- Default: current directory, filename = video title
- Audio: `.m4a` format (Bilibili native AAC, best for Whisper transcription — no conversion needed)
- Subtitles: `.srt` or `.vtt` files (when `--write-subs` is used)
- The `--output` template with `%(playlist_index)02d-` prefix preserves sort order in batch downloads

### Large Playlist Batch Download Strategy (Anti-Ban)

When downloading 100+ videos from Bilibili, DO NOT download all at once -- it triggers rate-limiting and potential account bans. Use batched downloads with artificial delays.

**Core parameters:**

| Parameter | Value | Reason |
|-----------|-------|--------|
| Batch size | 10-15 videos | Won't trigger rate-limiting |
| Inter-batch pause | 5-10 minutes | Mimics human behavior |
| Inter-video delay | 30-60 seconds | Avoids continuous requests |
| Rate limit | 1-2 MB/s (`--limit-rate 2M`) | Don't hammer the server |
| Daily cap | 50-80 videos | Spread across 2-3 days |
| Resume | `--download-archive archive.txt` | Skip already-downloaded videos |
| Per-batch timeout | 900s (15min) | Large files can exceed 600s |

**Critical: Batch timeout tuning.** Individual video downloads can be slow (especially for long videos or throttled connections). A 600s per-batch timeout may not be enough for 10 videos. Use 900s or remove the timeout entirely for safety, since --download-archive handles resume.

**Script timeout pitfall (verified in practice):** When writing a batch download Python script with `subprocess.run(cmd, timeout=600)`, large files (20+ min video at 2MB/s limit) can timeout mid-batch with exit code 124. The archive file won't record partially-downloaded videos — next run retries them, which is acceptable but wastes bandwidth. Fix: set timeout=900 or remove timeout. This happened with 32 videos from a channel where batch 1 (videos 1-10, ~80MB) completed fine but batch 2 timed out at 600s.

**Approach A: Simple batch script (recommended, `--playlist-start/--end`)**

Simpler than the ID-based template. Uses `--playlist-start N --playlist-end M` directly:

```python
import subprocess, os, time, sys

venv_py = r"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe"
cookies = r"C:\Users\Amos\bili_cookies.txt"
output_dir = r"C:\Users\Amos\Videos\bilibili\UID_HERE"
archive = os.path.join(output_dir, "archive.txt")
url = "https://space.bilibili.com/UID_HERE/video"

env = {**os.environ, "HTTP_PROXY": "", "HTTPS_PROXY": ""}

# Count remaining
if os.path.exists(archive):
    done = len([l for l in open(archive) if l.strip()])
else:
    done = 0
remaining = TOTAL - done

# Batch loop
for i in range((remaining + 10 - 1) // 10):
    start = done + i * 10 + 1
    end = min(start + 10 - 1, TOTAL)
    cmd = [venv_py, "-m", "yt_dlp",
        "--cookies", cookies,
        "--download-archive", archive,
        "--playlist-start", str(start),
        "--playlist-end", str(end),
        "--output", os.path.join(output_dir, "%(playlist_index)02d-%(title)s.%(ext)s"),
        "--limit-rate", "2M",
        "--sleep-requests", "3",
        "--sleep-interval", "5",
        "--max-sleep-interval", "15",
        "--no-mtime",
        url]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)
    print(result.stdout[-300:])
    print(f"Batch done, exit={result.returncode}")
    if i < batches - 1 and result.returncode == 0:
        time.sleep(300)  # 5 min between batches
```

Run via terminal (cmd.exe /c wrapper for WSL2-terminal-to-Windows):
```bash
cmd.exe /c "C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe C:\Users\Amos\Videos\bilibili\UID_HERE\download.py"
```

**Approach B: ID-based batch script (more control)**

See `templates/bilibili-batch-download.py` for a more complex version that fetches IDs first and has configurable parameters.

**Cron job for daily continuation:**

Set up a cron job to check remaining videos daily and resume:

```yaml
# Cron job config:
# Name: bilibili-batch-download
# Schedule: 0 2 * * * (daily 2am)
# Prompt: check archive count, if remaining > 0 run the script
```

Create via Hermes:
```
cronjob create --name "bilibili-batch-download" \
  --schedule "0 2 * * *" \
  --repeat 30 \
  --prompt "Check C:\Users\Amos\Videos\bilibili\UID\archive.txt. If less than TOTAL videos, run cmd.exe /c ... download script in background. Report results."
```

The `--repeat 30` ensures the cron only runs for 30 days (enough to finish most channels).

**Bilibili playlists (season/series URLs):**
- URL format: `https://space.bilibili.com/{UID}/lists/{LIST_ID}?type=season`
- Flat playlist works WITHOUT cookies for counting
- Actual downloads REQUIRE cookies (412 error without them)
- Use `--playlist-start N --playlist-end M` to download specific ranges

**Pre-flight checklist:**
1. ✅ Cookies file exists (`C:\\Users\\Amos\\bili_cookies.txt`)
2. ✅ ffmpeg in PATH
3. ✅ HTTP_PROXY="" and HTTPS_PROXY="" set (avoid proxy conflict with wx-dl on port 2023)
4. ✅ Test download 1 video first to verify cookies work
5. ✅ Count videos with `--flat-playlist --print %(playlist_index)s` before starting

**Example batch script template:** See `templates/bilibili-batch-download.py`.

### Cron Batch Continuation
See `references/cron-batch-continuation.md` for the verified daily-cron continuation pattern — split large playlists into daily batches with `--download-archive` for resume safety.

### B站批量下载进度监控 (Cron 自动化)

对于正在进行的 B站批量下载任务，通过 cron 定时检查进度并自动续跑。以下为标准化监控流程。

**环境约束：**
- Windows 主机 + WSL2：terminal 工具在 WSL2 内运行，Windows C 盘挂载在 `/mnt/c/`
- 所有路径操作优先用 terminal 的 POSIX 命令（`ls`/`tail`/`grep`/`wc`/`find`/`stat`）
- MCP filesystem 工具在 cron job 上下文中常因缺少 MCP 桥接而失败，作后备

**核心路径（以合集 40443579_5603209 为例）：**

| 用途 | WSL terminal 路径 |
|------|------------------|
| 合集根目录 | `/mnt/c/Users/Amos/Videos/bilibili/{合集ID}/` |
| 日志文件 | `{合集目录}/download_log.txt` |
| 存档文件 | `{合集目录}/archive.txt` |
| 下载脚本 | `/mnt/c/Users/Amos/bilibili_batch_download.py` |

**执行步骤：**

1. **确认目录可达** — `ls` 合集目录，失败说明 `/mnt/c` 未挂载
2. **读取日志和存档** — `tail -30 download_log.txt`、`wc -l archive.txt`、`find -maxdepth 1 -name "*.mp4" | wc -l`
3. **提取关键数据** — `grep -c "YYYY-MM-DD" download_log.txt`（当天活动）、`stat download_log.txt | grep Modify`（最后修改时间）、`tail -5 download_log.txt | grep "Total:"`（总数）
4. **判断是否启动下一批：**
   - 有当天记录 + 无 `Daily limit` → 启动下一批
   - 有当天记录 + 有 `Daily limit` → 不启动（当日限额用尽）
   - 无当天记录 → 不启动，汇报"上次活动 X 天前"
   - 日志末行是 `SESSION END. Today: N. Total: X/Y` 且非今天 → 上次正常结束
   - `archive.txt` 行数 == `mp4` 文件数 → 数据一致，无需修复
5. **启动命令** — `terminal(background=true, notify_on_complete=true, workdir='/tmp')` + `cmd.exe /c "...python.exe ...bilibili_batch_download.py"`

**汇报格式** — 表格化输出合集名、总/已下载/剩余/完成率、最近活动（批次范围、新增、失败、最后活动时间、停止原因）、失败视频列表（HTTP 412 等）、下一批启动判断。

**常见问题：**
- **HTTP 412** — B站 API 限流，日志以 `ERR ERROR: [BiliBili] BV...: Unable to download JSON metadata: HTTP Error 412` 记录，需重试
- **每日限额 60** — 日志中 `Daily limit 60 reached. Stop.` 当日用完，次日自动重置
- **合集总数变化** — 日志 `Total: X/Y` 可能比预估大，以日志为准

参考文件：`references/bilibili-monitoring-40443579_5603209.md`（合集 40443579_5603209 的具体数据），`references/windows-filesystem-access.md`（Windows 环境文件访问限制）。

### Tool Selection on Windows + MSYS Bash

On this host, the `read_file` tool (which shells out to `sed`/`cat` via bash) often returns errors when given Windows-style paths (`C:\Users\...`). **Use `mcp_filesystem` tools instead** — they handle Windows paths reliably:

| Operation | Prefer | Avoid |
|-----------|--------|-------|
| Read file | `mcp_filesystem_read_text_file` | `read_file` |
| List directory | `mcp_filesystem_directory_tree` | `terminal` + `ls` on deep Windows paths |
| Check file existence | `mcp_filesystem_directory_tree` | `read_file` |

This is especially important in cron jobs where there's no user to retry.

### Known Pitfalls
- **Script file written by execute_code doesn't persist to Windows filesystem.** The sandbox filesystem is isolated. Always write download scripts via terminal (Python inline or PowerShell) — see `references/cron-batch-continuation.md` for the correct approach.
- **Failsafe: PowerShell subprocess from execute_code sandbox CAN write to real Windows FS.** When terminal is unavailable and MCP filesystem write doesn't persist, use `subprocess.run(['powershell', '-Command', '$content = @"... PYTHON CODE ..."@; $content | Out-File -FilePath "C:\\path\\to\\file.py" -Encoding utf8'])` from within an execute_code sandbox Python call. This bypasses the sandbox filesystem isolation because PowerShell runs as a native Windows process.
- **MCP filesystem write_file reports success but may not persist** — always verify via `cmd.exe /c "dir <path>"` in a separate execute_code call. If the file is missing, fall back to the PowerShell subprocess technique above.
- **412 errors** → cookies needed (see above)
- **Proxy conflicts** → clear HTTP_PROXY/HTTPS_PROXY env vars (see above)
- **Cron continuation** → For playlists with 30+ videos, use `--download-archive` + daily cron job (see `references/batch-download-cron-pattern.md`)
- **Titles show "NA"** in `--flat-playlist --print %(title)s` on Bilibili. Titles only resolve during actual download. Use `--skip-download --print title` on a single URL to test.
- **1080P format missing** → premium membership required. yt-dlp falls back to 30280 (audio-only) or other available formats.
- **WSL2 Python 3.14 cookiejar bug** → the system Python's cookiejar has a Netscape format parser assertion. Use the Windows/Hermes venv Python instead.
- **Ffmpeg not found in sandbox** → subprocess.run sessions don't inherit current PATH. Use `--ffmpeg-location DIR` flag to specify the directory containing ffmpeg.exe.
- **Batch download timeout (large playlists):** `execute_code` sandbox has a 300-second hard limit. For playlists with 59+ videos (especially with audio extraction), this will timeout before completion.
  - **Workaround:** Write a Python download script, then run it from `terminal` with `background=true`. Use the Windows Hermes venv Python.
  - **CRITICAL — `cmd.exe /c` wrapper:** Running Windows Python directly from WSL2 bash mangles paths (MSYS translates `/mnt/c/...` → `C:\mnt\c\...`). Always wrap in `cmd.exe /c`:
    ```bash
    # WRONG (MSYS path translation breaks it):
    /mnt/c/Users/Amos/.../python.exe /mnt/c/Users/Amos/script.py
    
    # CORRECT:
    cmd.exe /c "C:\Users\Amos\...\python.exe C:\Users\Amos\script.py"
    ```
    Use `terminal(background=true, notify_on_complete=true, workdir='/tmp')`.
  - **Batch script essentials:**
    - `--download-archive archive.txt` so interrupted runs resume without redownloading
    - Batch size 10-15 with 5-10min pauses between batches
    - `--limit-rate 1.5M` to avoid rate-limiting
    - `--sleep-requests 3 --sleep-interval 5 --max-sleep-interval 15`
    - Daily limit (e.g., 60) with cron for auto-continuation
  - **File verification:** After download, check that MP4 files are merged (video+audio), not split into separate `.fXXXXX.mp4` + `.fXXXXX.m4a` temp files. yt-dlp normally merges via ffmpeg and cleans up — if split files persist, ffmpeg isn't being found by the subprocess.
  - **Cron continuation pattern:** Create a daily cron job that reads the archive count and log, then re-launches the same batch script via `terminal(background=true, ...)`. Archive ensures only undownloaded videos are fetched.

---

## End-to-End Pipeline (Current)

```
B站                    微信视频号
    ↓                      ↓
yt-dlp               ❌ wx-dl.exe (已失效)
    ↓                  ⬇ 替代方案:
.mp4 / .m4a          PC微信录屏 (record-ref.ps1)
    ↓                  浏览器打开 (SPA空壳)
Whisper (transcription)
    ↓
.txt / .md
    ↓
Hermes (analyze: summarize, extract insights, etc.)
    ↓
Knowledge base
```

**视频号 pipeline 现状：下载管道已断。全量账号视频列表无自动化公开方案**。当前可行方案：
1. **pyautogui 自动录屏**（推荐，适合多视频）— 见 `references/pc-wechat-pyautogui-recording-workflow.md`
2. PC 微信内手动录屏（仅适合少量视频）

## Post-Download Pipeline: Model Selection

See `references/wechat-channels-status-20260622.md` for the full probe session results (API responses, payload attempts, and current limitations).

See `references/pc-wechat-pyautogui-recording-workflow.md` for the pyautogui + ffmpeg recording automation approach (current best available method for 视频号 full-account content).

See `references/video-content-pipeline-models.md` for user-validated AI model choices per pipeline step (transcription, writing, video gen, voice, digital human, image gen).

See `references/batch-download-session-20260614.md` for a real session example (32 videos from a single channel, batch timeout handling, daily cron continuation).

See `references/bilibili-download-pitfalls.md` for detailed workarounds on Bilibili 412 errors, cookie format issues, and proxy conflicts.

See `references/ffmpeg-windows-setup.md` for installing ffmpeg on Windows when winget fails.
