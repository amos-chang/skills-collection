# FFmpeg Windows Setup for yt-dlp

yt-dlp requires ffmpeg for audio extraction/conversion. Here's how to set it up on Windows.

## Method 1: winget (preferred, may fail on network issues)
```powershell
winget install Gyan.FFmpeg
```
If this fails with `InternetReadFile() failed. 0x80072ee2 : unknown error`, the download was interrupted. Retry or use Method 2.

## Method 2: Manual download from GitHub

When winget fails, download the latest FFmpeg build directly:
1. Visit: https://github.com/yt-dlp/FFmpeg-Builds/releases/
2. Download the win64-gpl.zip asset (e.g., `ffmpeg-N-xxxxx-gxxxxxxx-win64-gpl.zip`, ~210MB)
3. Extract the zip

## Setup (automatic PATH)

Use Python to add ffmpeg to the user PATH via registry:

```python
import subprocess, os, winreg

ffmpeg_dir = r"C:\path\to\extracted\ffmpeg\bin"

key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ)
current_path = winreg.QueryValueEx(key, "Path")[0]
winreg.CloseKey(key)

if ffmpeg_dir not in current_path:
    new_path = current_path + ";" + ffmpeg_dir
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, new_path)
    winreg.CloseKey(key)

subprocess.run(["powershell", "-Command", 
    "[System.Environment]::SetEnvironmentVariable('Path', [System.Environment]::GetEnvironmentVariable('Path', 'User'), 'User')"],
    capture_output=True)
```

## Quick alternative: Drop ffmpeg.exe alongside yt-dlp

Copy `ffmpeg.exe` and `ffprobe.exe` to the same directory where you run yt-dlp commands. yt-dlp checks the current working directory.

## Verification

```powershell
# Close and reopen PowerShell, then:
ffmpeg -version
```

## Passing ffmpeg location explicitly to yt-dlp

If ffmpeg is in a non-standard path, use:
```powershell
yt-dlp --ffmpeg-location "C:\path\to\ffmpeg\bin" -x --audio-format m4a [URL]
```
