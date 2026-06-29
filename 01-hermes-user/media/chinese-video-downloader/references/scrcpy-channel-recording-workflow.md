# Scrcpy 手机投屏录屏方案（ADB 自动录制）

当微信视频号 API 下载失效、PC 微信视频号 feed 随机排序无法定点抓取时，通过 **scrcpy 投屏 + ADB 自动点击** 录制手机端视频号主页内容。

## 适用场景

- 需要全量录制某视频号账号的短视频（一屏 3列×4行 = 12条）
- API 下载工具已失效（wx-dl.exe 无法拦截流）
- PC 微信 feed 随机排序无法定点获取
- 用户有 Android 手机，可 USB 连接电脑投屏

## 工具链

```
D:\scrcpy\scrcpy-win64-v3.2\
  ├── scrcpy.exe            ← 手机投屏 + 录屏 (--record)
  ├── adb.exe               ← 控制手机（tap, keyevent 返回）
  ├── channel-recorder.ps1  ← 自动化主脚本
  ├── calibrate.ps1         ← 坐标校准辅助
  └── configs\
       └── 频道名.json       ← 频道配置（坐标 + 时长）
```

### 模板文件

`templates/channel-config-template.json` — 频道配置骨架，新建频道时复制修改。
`templates/channel-recorder.ps1` — 自动化主脚本模板（见上方工具链说明）。
`templates/calibrate.ps1` — 坐标校准辅助脚本模板。

## 工作原理

### 坐标网格系统

基于视频号主页缩略图网格布局（3列 × N行）：

| 列 | X 坐标 |
|----|--------|
| 第1列 | 180 |
| 第2列 | 540 |
| 第3列 | 900 |

| 行 | Y 坐标（1080p 手机） | 间距 ~450px |
|----|---------------------|-------------|
| 第1行 | 380 | |
| 第2行 | 830 | +450 |
| 第3行 | 1280 | +450 |
| 第4行 | 1730 | +450 |

> 这些坐标基于 **1080×2460 分辨率手机**（如 Redmi）。不同分辨率需重新校准。

### 校准流程

1. 手机 USB 连接电脑，开启 USB 调试
2. 运行 `calibrate.ps1` 测试指定坐标：
   ```
   .\calibrate.ps1 180 380    # 点击第1行第1列
   ```
3. 观察手机是否点中目标缩略图
4. 如果偏离，调整 X/Y 值

### 录制流程

```
channel-recorder.ps1 频道名
```

1. 读取 `configs\\频道名.json` 配置
2. 启动 scrcpy `--record raw.mp4 --max-size=720 --video-bit-rate=1M --no-audio`
3. 遍历配置中的时长列表：
   - `adb shell input tap x y` → 点击缩略图
   - 等待 2s 加载 + 视频时长 + 3s 缓冲
   - `adb shell input keyevent 4` → 返回主页（按两次以应对自动推荐）
4. 每录完一屏（vps = cols×rows 条），自动翻页：`adb shell input swipe 540 2000 540 500 400`
5. scrcpy 停止后，ffmpeg 按时间戳将原始录像切成独立文件
6. 输出到 `D:\\videos\\频道名\\频道名_01.mp4` 等

⚠️ 自动翻页 + 续录逻辑虽内嵌但未充分测试。如果翻页后首页错位/点不到缩略图，建议手动翻页后换配置重跑。

### 配置格式

```json
{
    "channelName": "频道名",
    "durations": [187, 176, 150, ...],     ← 每条视频时长（秒）
    "columns": [180, 540, 900],            ← 列 X 坐标
    "rows": [380, 830, 1280, 1730],        ← 行 Y 坐标
    "minWait": 15,
    "maxWait": 300,
    "scrollCycles": 10                     ← 翻页次数（脚本中未使用，翻页为自动触发）
}
```

### 画质参数

| 参数 | 值 |
|------|-----|
| 分辨率上限 | 720p (`--max-size=720`) |
| 视频码率 | 1M (`--video-bit-rate=1M`) |
| 音频 | 关闭 (`--no-audio`) |
| 输出格式 | 原始 mp4 切分后保持原编码（`-c copy`） |
| 文件名 | `频道名_01.mp4` ~ `频道名_12.mp4` |

### Kimi AI 协作流程

当前方案需要一张手机截图 + 多模态 AI（如 Kimi）读取信息：

1. 用户截取手机视频号主页全屏（确保 12 条缩略图可见）
2. 发送给 Kimi → Kimi 输出：
   - 每条视频的时长（秒）
   - 网格行列坐标（如果分辨率不同）
3. 将数据填入 config JSON
4. 运行 `channel-recorder.ps1 频道名`

## ⚠️ 已知坑点（已踩过）

### 坑 1：scrcpy Kill() 导致 MP4 文件烂尾

**现象**：录完后的 raw.mp4 无法播放，`ffprobe` 报 `moov atom not found`，33MB 文件全废。

**原因**：`channel-recorder.ps1` 的 `finally` 块用 `$proc.Kill()` 直接砍 scrcpy 进程。scrcpy 在录制过程中将 MP4 的 moov atom（文件索引元数据）保存在内存中，只在**正常退出**时才写入文件尾部。Kill() 相当于拔电源——正在录的数据都还在，但索引没了，MP4 打不开。

**修复**：改成 `CloseMainWindow()` 先发关闭请求，让 scrcpy 正常收尾写入 moov atom。2 秒后如果还没退出再 Kill() 兜底：

```powershell
if ($proc -and -not $proc.HasExited) {
    $proc.CloseMainWindow()              # 优雅关闭 → 写入 moov atom
    Start-Sleep 2
    if (-not $proc.HasExited) { $proc.Kill() }  # 兜底强杀
}
```

**后果**：如果忘了这条，一次 30 分钟的录制会**全部报废**，没有抢救办法（`ffmpeg -movflags +faststart` 对缺失 moov 的文件无效）。

### 坑 2：微信视频号自动推荐相关视频

**现象**：录到一半，脚本开始点歪——点到了"霍尔木兹海峡"之类的推荐视频上，后续坐标全部错位。

**原因**：微信视频号在单个视频播完后，会自动推荐相关视频并全屏播放。脚本在视频时长 + 缓冲结束后只按一次 `keyevent 4`（back），但此时手机处于推荐视频界面，按一次 back 不一定回到频道主页。后续的 `adb tap` 落到推荐视频的缩略图上。

**修复**：播完一个视频后按两次 back：

```powershell
& $ADB shell input keyevent 4   # 第一次：退出推荐/详情页
Start-Sleep 1
& $ADB shell input keyevent 4   # 第二次：回到频道主页
```

**注意**：如果遇到多层推荐（视频播完 → 推荐 → 再点进去一个 → 又推荐），可能需要按 3 次 back。当前脚本固定按 2 次，大多数场景够用。

### 坑 3：坐标依赖手机分辨率

网格坐标（X=180/540/900, Y=380/830/1280/1730）仅适用于 1080×2460 的红米手机。换手机必须重新校准。

**校准方法**：截图 → 丢 Kimi 读坐标 → 或者手动调 `calibrate.ps1` 试错。

### 坑 4：WSL2 bash 环境不稳定

通过 terminal 工具调 PowerShell 脚本时，如果 WSL2 Ubuntu distro 处于 `Stopped` 状态，所有命令都会返回 UTF-16 乱码（`E_UNEXPECTED`）或直接超时。

**检查方法**：
```powershell
wsl -l -v    # 看 Ubuntu 状态是 Running 还是 Stopped
```

**修复方法**：
```powershell
wsl --shutdown    # 重启 WSL2
# 然后重新执行任意 wsl 命令让 distro 自动启动
wsl echo test
```

### 坑 5：PowerShell 脚本中文字符编码

PowerShell 默认不识别 UTF-8（无 BOM）编码的中文字符。用 Python `open(path, 'w', encoding='utf-8')` 直接写 .ps1 文件，PowerShell 执行时会解析失败，报乱码 + 语法错误（如 `表达式或语句中包含意外的标记"杈撳嚭"`）。

**修复**：写文件时使用 `encoding='utf-8-sig'`（带 BOM 的 UTF-8）：
```python
# ❌ 会乱码 — PowerShell 认不出无 BOM 的 UTF-8
with open('script.ps1', 'w', encoding='utf-8') as f:
    f.write(script)

# ✅ 正常 — BOM 让 PowerShell 正确识别编码
with open('script.ps1', 'w', encoding='utf-8-sig') as f:
    f.write(script)
```

**更安全的做法**：脚本内避免任何非 ASCII 字符（中文、特殊符号），全部用纯英文 + 变量替代。这样无论编码如何都不会乱码。


## 简单录屏模式（推荐 — 比自动点击更可靠）

当自动点击方案出现以下问题时，退化到**纯录屏 + 手动翻页 + 后分割**模式：

- 坐标偏差导致点歪
- 微信自动推荐干扰导航
- 不想花时间校准坐标
- 只录一轮（12 条以内），不值得写自动化

### 与原方案区别

| 维度 | 自动点击方案 (channel-recorder.ps1) | 简单录屏模式 (record-simple.ps1) |
|------|------|------|
| 翻页方式 | ADB 自动 tap + keyevent | **用户手动在手机上翻** |
| 坐标依赖 | ❌ 必须校准 | ✅ 无坐标需求 |
| 自动推荐干扰 | ⚠️ 易跑偏 | ✅ 用户手控，无此问题 |
| 分割时机 | 录完后 ffmpeg 自动切 | 录完后 ffmpeg 自动切（如果配置有时长） |
| 进度提示 | 有 | 有（进度条 + 倒计时 + 响铃） |
| 可靠性 | 中（受坐标/推荐/页面状态影响） | **高**（人工操作唯一瓶颈） |
| 适用场景 | 多次录制同一频道 | 一次录制，求稳不求快 |

### 使用方法

前提：手机 USB 连接电脑，已开启 USB 调试。手机打开视频号频道主页。

```powershell
cd D:\scrcpy\scrcpy-win64-v3.2
.\record-simple.ps1 卢哥学调试
```

脚本动作：
1. 显示信息 + 预估时长 → **等待按 Enter** （不再自动倒计时，用户随时准备随时开始）
2. 用户按 Enter → 启动 scrcpy `--record --max-size=720 --video-bit-rate=1.5M --no-audio --no-window`
3. 显示进度条 + 剩余时间 + 预计完成时间
4. 用户手动在手机上逐个点播视频
5. 12 个播完后 **脚本自动停止**（无需 Ctrl+C）
6. 如果配置文件已有 `durations`，自动 ffmpeg 切割成独立文件
7. 如果没有配置，提示用户提供时间点再切

### 自动停止模式（推荐 — 无需用户值守）

当用户不想盯着进度条、不想按 Ctrl+C 时，使用 `auto-record.ps1`：

```powershell
cd D:\scrcpy\scrcpy-win64-v3.2
.\auto-record.ps1 卢哥学调试
```

与 `record-simple.ps1` 区别：

| 方式 | record-simple.ps1 | auto-record.ps1 |
|------|-------------------|-----------------|
| 启动方式 | 按 Enter 开始 | 按 Enter 开始 |
| 停止方式 | 需要用户 Ctrl+C | **自动停止** |
| 计时逻辑 | 无限等待，到预计时间先响铃提醒 | 到预计时间后 **自动关闭 scrcpy** |
| 估算精度 | 响铃后用户自行判断 | 基于 `durations` 数组精确求和 + 96s 操作缓冲 |
| 用户值守 | 需要留意响铃 | ❌ **不需要** |

**原理**：脚本计算所有视频时长总和 + 每条 8 秒操作间隔，然后 `Start-Sleep` 直到总时间到，自动调用 `CloseMainWindow()` 停止 scrcpy。

**注意**：如果用户点播速度慢（播放间隙超过 8 秒），自动停止可能提前结束录制，导致最后几个视频没录全。提供 2 种兜底：
- 脚本会在倒计时最后 60 秒内每 5 秒检查一次
- 如果用户想提前结束，随时 Ctrl+C 即可（不再需要听响铃）

### Progress display

脚本运行时 PowerShell 显示：
```
  [#####---------------] 25%  460s / ~1860s  剩余1400s  预计 01:05:30
```

到预估时间后响铃 3 次提醒。

### 画质参数 vs 文件大小估算

| 参数 | 480P | 720P | 1080P (原画) |
|------|------|------|-------------|
| `--max-size` | 480 | 720 | 1080 |
| 实际分辨率（手机 1080×2460） | ~211×480 | ~316×720 | ~474×1080 |
| 相当于原图比例 | ~19% | ~29% | ~44% |
| `--video-bit-rate` | 800K | 1M-1.5M | 2M-3M |
| 31 分钟估算 | ~186 MB | ~232-350 MB | ~450-700 MB |

**OCR / 小字识别要求**：如果视频中有结构图、数据表格等小字需要识别：
- 480P → ❌ 小字全糊，OCR 不可用
- 720P → ⚠️ 勉强，大标题可读，小注释模糊
- **1080P → ✅ 小字可辨认，结构图 OCR 可行**
- 原画 1080×2460 → ✅ 最佳，但文件较大

**码率建议**：720P 以下用 1M 即可；720P + 小字需求建议升到 1.5M；1080P 建议 2M+。

### 不用 `&&` — PowerShell 不同于 bash

PowerShell **不支持** `&&` 作为命令连接符。正确写法：

```powershell
# 正确 — 分号分隔
cd D:\scrcpy\scrcpy-win64-v3.2; .\record-simple.ps1 卢哥学调试

# 正确 — 换行
cd D:\scrcpy\scrcpy-win64-v3.2
.\record-simple.ps1 卢哥学调试
```

| 限制 | 说明 |
|------|------|
| 自动翻页未充分测试 | 翻页逻辑内嵌但可能因页面状态变化导致点击偏离，建议每屏确认 |
| 坐标固定 | 配置是硬编码坐标，每台手机分辨率不同需重新校准 |
| Kimi 依赖 | 时长和坐标依赖多模态 AI 从截图读取 |
| 无自动重试 | 如果 adb tap 没点中（缩放/偏移），视频会录到空白页面 |
