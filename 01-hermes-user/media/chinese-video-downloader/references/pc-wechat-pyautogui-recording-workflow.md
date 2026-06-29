# PC 微信视频号 — pyautogui 自动录屏工作流

## 背景

微信视频号下载管道已封（MITM 代理失效、API 需鉴权），全量账号视频列表无自动化公开方案。此工作流是当前唯一可行的全自动化方案：**让其他 AI 读截图 → 获取时长列表 → pyautogui 挨个点 + ffmpeg 录屏**。

## 适用场景

- 用户已通过 PC 微信打开目标账号主页
- 目标账号视频数量较多（几十条），手动操作不可接受
- 用户不接受逐个"分享→复制链接"的手动操作

## 工作流

```
用户截主页图（逐屏） → 用户发给 Kimi/其他多模态 AI
                            ↓
Kimi 读出每屏视频时长列表、窗口坐标
                            ↓
AI Agent 根据坐标+时长写 pyautogui + ffmpeg 脚本
                            ↓
用户双击运行 → 自动点视频 → 录屏 → 关闭 → 点下一个 → 循环 → 滚动加载 → 完成
```

## 需要 Kimi（或其他多模态 AI）提供的参数

### 1. 窗口布局参数

从用户提供的截图分析得出：

| 参数 | 说明 |
|------|------|
| 窗口左上角坐标 `(wx, wy)` | 微信窗口在屏幕上的位置（用户告知：最大化/居中/左侧） |
| 视频缩略图宽 `vw`、高 `vh` | 单个视频缩略图的像素尺寸 |
| 视频间水平间距 `h_gap` | 相邻视频缩略图之间的水平像素差 |
| 视频间垂直间距 `v_gap` | 相邻行视频之间的垂直像素差 |
| 每行视频数 `cols` | 一行几个视频 |
| 第一个视频中心坐标 `(x0, y0)` | 第1行第1个视频缩略图的点击位置 |
| 顶部工具栏高度 `top_h` | 从窗口顶部到第一个视频顶部的距离 |

### 2. 视频时长列表

格式示例：
```
00:30, 01:15, 02:30, 03:45, 05:00, 01:00, ...
```

每张截图的视频**按显示顺序**逐一读取时长，多张截图按**浏览顺序**拼接。

### 3. 协作 AI 输出格式（推荐：结构化 JSON）

让协作 AI（如 Kimi）输出机器可读的 JSON，方便 AI Agent 直接解析。格式示例：

```json
{
  "meta": {
    "screen_resolution": [1920, 1080],
    "window_state": "maximized"
  },
  "grid": {
    "cols": 6,
    "visible_rows": 2,
    "thumbnail_width": 220,
    "thumbnail_height": 390,
    "horizontal_gap": 20,
    "vertical_gap": 75,
    "top_offset": 200
  },
  "videos": [
    {"index": 0, "row": 0, "col": 0, "center_x": 360, "center_y": 395, "duration_sec": 187},
    ...
  ],
  "actions": {
    "click_delay_sec": 1.5,
    "back_key": "esc",
    "back_delay_sec": 2.0
  }
}
```

告诉协作 AI：输出 JSON 格式，AI Agent 直接解析运行。

## pyautogui 脚本逻辑

```python
import pyautogui
import subprocess
import time

# 坐标参数（由窗口布局参数计算得出）
# 第 r 行第 c 列的视频点击坐标：
# click_x = x0 + c * (vw + h_gap)
# click_y = y0 + r * (vh + v_gap)

# 时长列表（由 Kimi 提供）
durations = [30, 75, 150, 225, ...]  # 秒

for i, dur_sec in enumerate(durations):
    # 1. 计算当前视频坐标
    row = i // cols
    col = i % cols
    x = x0 + col * (vw + h_gap)
    y = y0 + row * (vh + v_gap)
    
    # 2. 点击视频
    pyautogui.click(x, y)
    time.sleep(3)
    
    # 3. 开始录屏
    output = f"video_{i+1:03d}.mp4"
    record_dur = dur_sec + 15  # 加15秒缓冲
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "gdigrab",
        "-i", "title=微信",
        "-t", str(record_dur),
        output
    ])
    
    # 4. 关闭/返回
    pyautogui.hotkey("alt", "f4")
    time.sleep(2)
    
    # 5. 需要滚动？
    if (i + 1) % videos_per_screen == 0:
        pyautogui.scroll(-500)
        time.sleep(2)
```

### 用户自定义录屏脚本集成

如果用户有预制的录屏脚本（如 `record-ref.ps1`），使用它替代 raw ffmpeg，因为：
- 封装了窗口选择、文件名、音频等细节
- 用户习惯的格式和输出路径

```python
# 使用 record-ref.ps1（用户预制脚本）
output_dir = r"C:\Users\Amos\Videos\references\账号名"
label = f"{index+1:03d}_{duration//60}m{duration%60:02d}s"
cmd = [
    "powershell", "-File",
    r"C:\Users\Amos\Videos\record-ref.ps1",
    "-FullScreen",
    "-Seconds", str(duration + 15),  # 加15秒缓冲
    "-Label", label,
    "-OutputDir", output_dir,
]
subprocess.run(cmd)
```

### 示例脚本（本会话生成）

完整脚本参考位于用户主机：`C:\Users\Amos\Videos\auto_record_luge.py`。该脚本是真实运行过的示例，可直接作为模板。关键参数：
- **第一视频中心**：(360, 395) — 适用于 1920x1080 下最大化微信窗口
- **网格**：6列 × 每屏2行
- **时长**：Kimi 读出的精确秒数 + 15秒缓冲
- **滚动**：每12个视频后 -600px 滚动

## 注意事项

- **视频时间加缓冲**：实际录屏时长 = 视频时长 + 15~20秒（播放器加载+电脑反应）
- **无音频**：ffmpeg gdigrab 只录画面，音频需额外配置
- **窗口固定**：运行期间不能移动窗口或切应用
- **无反馈机制**：点歪或加载失败会继续执行——必须先做1条验证
- **安装要求**：`pip install pyautogui -i https://pypi.tuna.tsinghua.edu.cn/simple`
- **Python 输出缓冲陷阱**：PowerShell 运行时 `print()` 默认缓冲，无输出可见。所有脚本必须在每个 `print()` 末尾加上 `, flush=True`，或紧跟 `sys.stdout.flush()`。如果用户执行后无反应或只有空行，先检查是否有 print 未 flush。
- **命令格式**：需要用户复制到 PowerShell 执行的命令必须写在一行，不可换行
- **滚动策略**：根据是否有"加载更多"按钮决定滚动方式（pyautogui.scroll 或 pyautogui.click）

## 分屏截图策略

当账号视频超过一屏时：
1. 截第一屏 → Kimi 读时长
2. 向下滚动到底 → 截第二屏 → Kimi 读时长
3. 重复直到全部加载完
4. 时长列表按屏幕顺序合并
