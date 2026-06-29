# 屏幕录制工作流（对标参考视频采集）

## 脚本

`C:\Users\Amos\Videos\record-ref.ps1`（由 ffmpeg gdigrab 驱动）

## 依赖

- **ffmpeg** ✅ 已装（PATH 可找到）
- **VB-Cable** ✅ 已装（虚拟音频设备，用于捕获系统声音）

## 用法

```powershell
cd C:\Users\Amos\Videos

# 基本：录 Chrome 30 秒
.\record-ref.ps1

# 指定窗口 + 时长
.\record-ref.ps1 -WindowTitle "抖音" -Seconds 15

# 全屏录制
.\record-ref.ps1 -FullScreen -Seconds 60

# 带音频
.\record-ref.ps1 -FullScreen -WithAudio -Seconds 120

# 带文件名标签
.\record-ref.ps1 -Label "对标_金毛蛋黄" -Seconds 20
```

## 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `-Seconds` | 30 | 录制时长 |
| `-WindowTitle` | Chrome | 窗口标题关键字 |
| `-FullScreen` | 关 | 全屏录制 |
| `-WithAudio` | 关 | 同时录制系统声音 |
| `-Label` | 空 | 文件名标签 |

## 输出位置

`C:\Users\Amos\Videos\references\` — 自动按时间戳命名：`yyyyMMdd_HHmmss[_标签].mp4`

## 音频设备

VB-Cable 装好后设备名为 `CABLE Output (VB-Audio Virtual Cable)`。脚本中 `-WithAudio` 使用此设备名。如果将来换虚拟音频软件，需更新脚本中 `audio=` 后的设备名。

查看设备列表：
```powershell
ffmpeg -list_devices true -f dshow -i dummy
```

## 注意事项

- 3 秒倒计时后自动开始，倒计时期间无屏幕提示（仅控制台输出 + 终端响铃）
- 全屏模式不挑窗口，直接录整个桌面
- 窗口模式通过标题匹配，部分浏览器窗口需精确标题（如 "抖音 - Google Chrome" 而非 "抖音"）
- 7 分钟 454 秒的视频约 180MB（全屏 1080p）
- 已装 VB-Cable，如重装系统需要重新安装
