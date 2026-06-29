# B站批量下载 + Cron 续批模式

## 模式说明

对于大容量频道（32+ 视频），用 cron 每日分批下载，避免触发 B站 限流封号。

## 工作流

```
Day 1: 首次手动启动 → 下载 10 个视频（含 5 分钟批次间隔）
Day 2: cron 凌晨 2:00 自动检查 → 下载剩余批次
Day N: cron 继续 → 直到 archive 计数 = 32
       ↓
   cron 检测到全部完成 → 跳过并报告 "All done"
```

## 关键组件

### 1. 下载脚本 (download_32.py)

```python
import subprocess, os, time, sys

venv_py = r"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe"
cookies = r"C:\Users\Amos\bili_cookies.txt"
output_dir = r"C:\Users\Amos\Videos\bilibili\{UID}"
archive = os.path.join(output_dir, "archive.txt")
url = "https://space.bilibili.com/{UID}/video"

env = {**os.environ, "HTTP_PROXY": "", "HTTPS_PROXY": ""}
batch_size = 10

if os.path.exists(archive):
    with open(archive) as f:
        done = len([l for l in f if l.strip()])
else:
    done = 0
remaining = total - done
if remaining <= 0:
    print("All done.")
    sys.exit(0)

for i in range((remaining + batch_size - 1) // batch_size):
    start = done + i * batch_size + 1
    end = min(start + batch_size - 1, total)
    cmd = [
        venv_py, "-m", "yt_dlp",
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
        "--write-info-json",
        url
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)
    if i < batches - 1 and result.returncode == 0:
        time.sleep(300)  # 5 min between batches
```

### 2. Cron job 配置

创建 cron 任务，每天凌晨运行，自动检查 archive：

```yaml
# Hermes cron job config
schedule: "0 2 * * *"      # 每天凌晨 2:00
repeat: 30                  # 最多跑 30 天（足够下载完）
command: cmd.exe /c "...\\python.exe ...\\download_32.py"
```

### 3. 启动方式（WSL2 环境）

```bash
# 从 WSL2 terminal 启动 Windows Python：
cmd.exe /c "C:\Users\Amos\...\python.exe C:\Users\Amos\...\download_32.py"

# 后台运行：
terminal(background=true, notify_on_complete=true, workdir='/tmp')
```

## 反限流策略

| 参数 | 值 | 原因 |
|------|-----|------|
| 批次大小 | 10 个视频 | 不会触发限流 |
| 批次间隔 | 5 分钟 | 模拟人类行为 |
| 下载速率 | --limit-rate 2M | 别打爆服务器 |
| 请求间隔 | --sleep-requests 3 | 避免连续请求 |
| 断点续传 | --download-archive archive.txt | 中断后不重下 |
| 每日上限 | ~30 个（3 批） | 不会触发账号风控 |

## 验证清单

- [ ] cookies 文件存在且包含有效 SESSDATA
- [ ] HTTP_PROXY/HTTPS_PROXY 为空（避免与 wx-dl 代理冲突）
- [ ] --download-archive 路径可写
- [ ] 首次下载前先用 `--flat-playlist` 数数量
- [ ] 测试单视频下载通过
