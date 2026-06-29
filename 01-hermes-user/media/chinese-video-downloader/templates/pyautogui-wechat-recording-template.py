#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信视频号 自动录屏模板
用法：
  1. pip install pyautogui
  2. 修改下方配置区的坐标和时长
  3. python 此脚本.py
"""

import pyautogui, time, subprocess, os, sys

# ═══════════════════ 配置区（换账号改这里） ═══════════════════
# 设计为 CONFIG 字典，换账号只需复制此字典改参数，不用改下面代码
CONFIG = {
    "name": "账号名",
    "first_x": 360, "first_y": 395,   # 第一个视频中心坐标
    "cols": 6,                          # 每行几个
    "thumb_w": 220, "thumb_h": 390,     # 缩略图尺寸
    "h_gap": 20, "v_gap": 75,           # 水平/垂直间距
    "click_delay": 2.5,                 # 点后等加载
    "back_delay": 2.5,                  # ESC后等返回
    "extra_sec": 15,                    # 每段缓冲秒数
    "pages": [                          # 每页视频时长列表（秒）
        [187, 176, 150, 194, 135, 125, 83, 87, 161, 93, 291, 127],
    ],
    "output_dir": r"C:\Users\Amos\Videos\references",
    # 录屏方式: "direct" = 直接 ffmpeg, "script" = 用 record-ref.ps1
    "recording_mode": "direct",
    # recording_mode="direct" 时的画质参数
    "ffmpeg_vf": "scale=1280:720",      # 720p，改 scale=1920:1080 为原画
    "ffmpeg_crf": 28,                   # 越小画质越好文件越大 (18-28)
    "ffmpeg_preset": "ultrafast",       # 编码速度
}


# ═══════════════════ 代码（不改） ═══════════════════

def center(row, col, c):
    return (c["first_x"] + col * (c["thumb_w"] + c["h_gap"]),
            c["first_y"] + row * (c["thumb_h"] + c["v_gap"]))

def record(idx, dur, c):
    out_dir = os.path.join(c["output_dir"], c["name"])
    os.makedirs(out_dir, exist_ok=True)
    sec = dur + c["extra_sec"]
    label = f"{idx+1:03d}_{dur//60}m{dur%60:02d}s"
    out = os.path.join(out_dir, f"{label}.mp4")

    if c["recording_mode"] == "script":
        # 方式A：用 record-ref.ps1（用户预制脚本）
        cmd = ["powershell", "-File", r"C:\Users\Amos\Videos\record-ref.ps1",
               "-FullScreen", "-Seconds", str(sec), "-Label", label,
               "-OutputDir", out_dir]
    else:
        # 方式B：直接 ffmpeg（推荐，更稳定，可控画质）
        cmd = ["ffmpeg", "-f", "gdigrab", "-framerate", "30", "-i", "desktop",
               "-t", str(sec), "-c:v", "libx264", "-preset", c["ffmpeg_preset"],
               "-crf", str(c["ffmpeg_crf"]), "-vf", c["ffmpeg_vf"],
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-y", out]

    print(f"  录{sec}s -> {label}.mp4", flush=True)
    subprocess.run(cmd, shell=False, timeout=sec+60,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    c = CONFIG
    pages = [p for p in c["pages"] if p]
    total = sum(len(p) for p in pages)
    out_dir = os.path.join(c["output_dir"], c["name"])

    print("=" * 55, flush=True)
    print(f"自动录屏 - {c['name']} | {total}条 {len(pages)}页", flush=True)
    print(f"输出 -> {out_dir}", flush=True)
    print("=" * 55, flush=True)
    print("前提：微信最大化，运行期间别动鼠标", flush=True)
    print("紧急停止 -> 鼠标移到左上角", flush=True)
    print("=" * 55, flush=True)

    input("按 Enter，5秒后开始...")
    for i in range(5, 0, -1):
        print(f"  {i}...", flush=True)
        time.sleep(1)

    done = 0
    try:
        for pi, durations in enumerate(pages):
            for i, dur in enumerate(durations):
                row, col = divmod(i, c["cols"])
                cx, cy = center(row, col, c)
                idx = done + i
                print(f"[{idx+1:3d}/{total}] ({cx},{cy}) {dur//60}:{dur%60:02d}  ", end="", flush=True)
                pyautogui.click(cx, cy)
                time.sleep(c["click_delay"])
                record(idx, dur, c)
                pyautogui.press("esc")
                time.sleep(c["back_delay"])
            done += len(durations)
            if pi < len(pages) - 1:
                print(f"\n第{pi+1}页录完。滚动截图->Kimi->更新pages->继续", flush=True)
                pyautogui.scroll(-600)
                time.sleep(2)
                input("按 Enter 继续...")
        print(f"\n完成！共 {done} 个", flush=True)
    except pyautogui.FailSafeException:
        print("\n已停止（鼠标移到左上角）", flush=True)
    except KeyboardInterrupt:
        print("\n用户中断", flush=True)

if __name__ == "__main__":
    main()
