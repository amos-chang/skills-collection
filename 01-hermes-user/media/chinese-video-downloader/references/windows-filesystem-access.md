# Windows 文件系统访问 — 双路径策略

## 环境背景

Hermes 在 WSL2 内运行。在不同上下文（CLI 交互 vs cron job）中，可用的工具路径不同：

| 上下文 | MCP filesystem 工具 (`read_file`/`search_files`) | terminal (`/mnt/c/...` 路径) |
|--------|------------------------------------------------|------------------------------|
| CLI 交互会话 | ✅ 可能可用（取决于 MCP 桥接状态） | ✅ 始终可用 |
| Cron job 执行 | ❌ 常不可用（无 MCP 桥接） | ✅ 始终可用 |

## 双路径策略（推荐）

**先用 terminal（最可靠），失败后才尝试 MCP 工具。**

### 路径转换

Windows 路径 `C:\Users\Amos\...` 在 terminal 中对应 WSL 挂载点 `/mnt/c/Users/Amos/...`。

| Windows 路径 | WSL terminal 路径 |
|-------------|-------------------|
| `C:\Users\Amos\Videos\bilibili\` | `/mnt/c/Users/Amos/Videos/bilibili/` |
| `C:\Users\Amos\bilibili_batch_download.py` | `/mnt/c/Users/Amos/bilibili_batch_download.py` |

### terminal 操作速查表

```bash
# 列出目录
ls -la "/mnt/c/Users/Amos/Videos/bilibili/40443579_5603209/"

# 读取日志最后 30 行
tail -30 "/mnt/c/Users/Amos/Videos/bilibili/40443579_5603209/download_log.txt"

# 统计 archive.txt 行数
wc -l "/mnt/c/Users/Amos/Videos/bilibili/40443579_5603209/archive.txt"

# 统计 mp4 文件数
find "/mnt/c/Users/Amos/Videos/bilibili/40443579_5603209/" -maxdepth 1 -name "*.mp4" | wc -l

# 按日期统计日志行（检测当天活动）
grep -c "2026-06-21" "/mnt/c/Users/Amos/Videos/bilibili/40443579_5603209/download_log.txt"

# 检查文件修改时间
stat "/mnt/c/..." | grep Modify
ls -lt "/mnt/c/..."/*.mp4 | head -5
```

### 如果 terminal 也失败

- 检查 `/mnt/c/Users/Amos/` 是否存在：`ls /mnt/c/Users/Amos/`
- 如果 `/mnt/c` 未挂载，尝试 `sudo mount -t drvfs C: /mnt/c`
- 最后手段：用 `execute_code` 工具调用 Python `os.listdir()` / `pathlib` 访问 Windows 路径

## 注意事项

- `cmd.exe /c` 启动下载时，脚本内部使用 Windows 原生路径，不受 WSL 影响
- `read_file` 和 `search_files` 在 cron 上下文中大概率失败，不应作为首选方案
