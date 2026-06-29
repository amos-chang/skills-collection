# Screen Recording Workflow (对标参考素材采集)

## 为什么用录屏代替爬虫
- 很多平台（抖音、小红书）反爬严格，录屏是采集参考素材的更稳定方式
- 不需要维护 cookies/API 认证
- 录制的内容就是最终用户看到的版本

## 脚本
`C:\Users\Amos\Videos\record-ref.ps1` — PowerShell 脚本，依赖 ffmpeg。

## 工作流

```
打开对标账号视频 → 运行录屏脚本 → 3秒倒计时切窗口 →
自动录制 → 存到 references 文件夹 → 有空整理入库
```

## 用法示例

```powershell
# 基本用法：录 Chrome 30秒
cd C:\Users\Amos\Videos
.\record-ref.ps1

# 录抖音 15秒
.\record-ref.ps1 -WindowTitle "抖音" -Seconds 15

# 全屏 60秒 + 标签
.\record-ref.ps1 -FullScreen -Seconds 60 -Label "测试_炸串"

# 录 20秒 + 系统音频
.\record-ref.ps1 -WithAudio -Seconds 20 -Label "对标_金毛蛋黄"
```

## 编码参数说明

| 参数 | 作用 |
|------|------|
| `-draw_mouse 1` | 录制时显示鼠标 |
| `-pix_fmt yuv420p` | 兼容所有播放器 |
| `-movflags +faststart` | 边录制边可拖动进度条 |
| `-crf 28` | 画质与体积的平衡点 |
| `-preset ultrafast` | 最快速编码（CPU友好） |

## 音频捕获（常见陷阱）

`-WithAudio` 参数依赖虚拟音频设备。Windows 上两种方案：

**方案 A：Windows 立体声混音（免费，无需安装）**
1. 右键任务栏喇叭 → 声音 → 录制
2. 右键空白处 → 显示禁用的设备
3. 启用"立体声混音"
4. 录屏脚本自动检测并捕获

**方案 B：VB-Cable（推荐，一次安装永不用管）**
1. 下载 https://vb-audio.com/Cable/
2. 解压，以管理员运行 `VBCABLE_Setup_x64.exe`
3. 点 Install，等待几秒
4. 录屏脚本的 `-WithAudio` 自动使用 `audio=virtual-audio-capturer`

**不装虚拟音频设备的情况下：**
- 视频正常录制，但录音轨为空
- 文件大小不受影响（179MB / 7分钟 正常）
- 后期无法补声音，需要重录

## 倒计时可见性问题

当用户执行录屏后切换到目标窗口时，PowerShell 控制台的 `Write-Host` 倒计时输出不可见。用户不知道还有几秒开始录制。

**当前脚本行为：** 3秒 `Start-Sleep` 后直接开始，无声音提示。

**改进方向：** 加 `[Console]::Beep()` 三次，分别在第3/2/1秒响一声，最后一声长响表示开始录制。

## 常见错误

| 错误 | 原因 | 修复 |
|------|------|------|
| `无法将项识别为 cmdlet` | 不在脚本目录下执行 | `cd C:\\Users\\Amos\\Videos` 或用完整路径 |
| 视频没声音 | 没用 `-WithAudio` 或没装虚拟音频设备 | 装 VB-Cable 或启用立体声混音 |
| `ffmpeg not found` | ffmpeg 不在 PATH | 确认安装或用完整路径 |
| `标记"&&"不是此版本中的有效语句分隔符` | PowerShell 不支持 `&&`（这是 bash 语法） | 改用 `;` 分隔命令，如 `cd 目录; .\\script.ps1` |
| `Unexpected token ')'` / 中文变乱码 | .ps1 文件未保存为 UTF-8 with BOM | 写文件时用 `encoding='utf-8-sig'`（带 BOM） |

## 输出组织

```
C:\Users\Amos\Videos\references\
   ├── 20260614_223012.mp4
   ├── 20260614_223045_对标_金毛蛋黄.mp4
   └── 20260614_223100_测试_炸串.mp4
```

建议标签格式：`{来源}_{内容类型}`
- `对标_金毛蛋黄` — 对标账号
- `参考_炸串镜头` — 具体内容参考
- `素材_店面门头` — 自己的素材
