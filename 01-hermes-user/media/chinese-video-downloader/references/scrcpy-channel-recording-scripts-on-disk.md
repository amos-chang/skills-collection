# Scrcpy 录制脚本 — 实际在盘状态

## 脚本位置

```
D:\scrcpy\scrcpy-win64-v3.2\
  ├── scrcpy.exe               ← 1.27.1
  ├── adb.exe                  ← platform-tools 35.0.1
  ├── channel-recorder.ps1     ← 主自动化脚本（已稳定可用）
  ├── calibrate.ps1            ← 坐标校准辅助
  ├── configs\                 ← 频道配置（JSON）
  │   └── 卢哥学调试.json
  └── ... (各种 .dll)
```

## channel-recorder.ps1 逻辑

```
param([string]$Channel)

→ 读取 configs\<Channel>.json
→ 启动 scrcpy --record raw.mp4 --max-size=720 --video-bit-rate=1M --no-audio
→ 遍历 durations[]：
   - adb shell input tap columns[i%3] rows[i/3]  # 按网格点击
   - 等 2s 加载 + 时长 + 3s 缓冲
   - adb shell input keyevent 4  # 返回主页
→ 停止 scrcpy → ffmpeg -ss 按时间戳切分 → D:\videos\<Channel>\<Channel>_01.mp4 ...
```

关键参数：
- `bufferPerVid = 5`（3s 播放缓冲 + 2s 返回）
- 视频时长从 `durations[]` 读取，每条精确等待
- 切分时：前 N-1 条取 `dur + 3` 长度，最后一条取 `dur + 1`
- 累积时间 = 所有时长 + 每条5s缓冲 + 翻页3s

## calibrate.ps1 用法

```powershell
# 快速测试某个坐标是否点对
.\calibrate.ps1 180 380
.\calibrate.ps1 540 830
```

## 关于 scrollCycle

`channel-recorder.ps1` 中有翻页逻辑：
- 每 `vps` 条（= cols×rows）触发一次 `adb shell input swipe 540 2000 540 500 400`
- 但自动翻页 + 自动续录**未充分测试**
- config 里有 `scrollCycles` 字段但脚本未使用——翻页逻辑走的是 `pos % vps == 0` 自动触发

## 注意事项

- 坐标基于 **1080×2460 分辨率手机**（Redmi 系常见）
- 不同分辨率需重新校准（截图 → Kimi 读坐标）
- `adb shell input keyevent 4` 返回主页后需要 2s 等待页面渲染
- 视频时长 + 3s 缓冲 来自 durations[]，由截图 + Kimi 多模态 AI 提供
- Kimi 协作流程：用户截图 → Kimi 读时长和坐标 → 更新 config → 运行 `.\channel-recorder.ps1 频道名`
