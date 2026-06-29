# 微信视频号录屏

## 快速命令

录35分钟（2100秒）全屏：
```powershell
C:\Users\Amos\Videos\record-ref.ps1 -Seconds 2100 -FullScreen
```

## 为什么用 -FullScreen

微信不是 Chrome，默认参数 `-WindowTitle "Chrome"` 找不到微信窗口，报：
```
Can't find window 'Chrome', aborting.
```

`-FullScreen` 录整个桌面，把微信窗口放最前激活即可，不用管窗口标题。

## 找窗口标题（如果想精确录制）

```powershell
ffmpeg -f gdigrab -framerate 10 -i title="" -t 1 -f null - 2>&1 | findstr "Window"
```

输出类似 `Window: '微信'` 或 `Window: 'xxx的聊天'`，然后：
```powershell
C:\Users\Amos\Videos\record-ref.ps1 -Seconds 2100 -WindowTitle "微信"
```

注意：微信聊天窗口标题会随正在聊天的对象变化（如"张三"），较难稳定匹配。全屏模式更可靠。

## 长时间录制参考

| 时长 | 秒 | 命令 |
|------|----|------|
| 20分钟 | 1200 | `... -Seconds 1200 -FullScreen` |
| 30分钟 | 1800 | `... -Seconds 1800 -FullScreen` |
| 35分钟 | 2100 | `... -Seconds 2100 -FullScreen` |
| 60分钟 | 3600 | `... -Seconds 3600 -FullScreen` |

文件体积：35分钟全屏1080p ≈ 1.5-2GB（crf 28, ultrafast presets）。
