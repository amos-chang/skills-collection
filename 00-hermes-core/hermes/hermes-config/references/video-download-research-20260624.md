# Video Download Research — 2026-06-24

## Context
User needs to batch download ~200-300 WeChat Video Channel (视频号) videos for content research/reference. Previous approach (scribe-transcribe MITM proxy) stopped working after WeChat upgrade.

## Environment
- Windows 10, Hermes Agent
- yt-dlp v2026.06.09 (in Hermes venv)
- FFmpeg installed (WinGet + scribe-transcribe)
- Node.js v24.15
- No Fiddler/Charles/mitmproxy installed
- Hermes venv: `C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe`

## Approaches Evaluated

### 1. ChannelsDownloader (knowing-top)
- GitHub: 24 stars, last release v0.1 (Jul 2024), repo updated May 2026
- Electron desktop app, 84MB installer
- Captures video URLs from PC WeChat in real-time
- Risk: closed-source binary from unknown dev, same pattern as scribe-transcribe (WeChat upgrade can break it)
- Verdict: NOT recommended — same trap as previous tool

### 2. Fiddler + yt-dlp (PC WeChat capture)
- Fiddler Classic (free, 4.4MB installer) downloaded to %TEMP%
- Silent install blocked by UAC — needs manual double-click
- Approach: Fiddler on same PC as WeChat (no phone involved)
- **SSL Pinning risk**: PC WeChat likely has certificate pinning. If Fiddler's root cert is rejected, WeChat may refuse to connect. This would show as CONNECT tunnels only, no .mp4 URLs visible.
- If no pinning: can capture direct .mp4/.m3u8 URLs, feed to yt-dlp
- User's assessment (correct): 20 min test, no permanent damage, worst case Fiddler off = WeChat back to normal
- **Key insight from user**: "微信很可能做了证书锁定" — user knows SSL pinning, don't oversimplify

### 3. 小程序解析法 (WeChat mini-program)
- Works in WeChat ecosystem, no external tools needed
- Copy link -> mini-program -> save
- Some support batch paste
- Safest but slowest for 200-300 videos
- Fallback method for daily accumulation

### 4. Cache extraction (Android file manager)
- Browse `内部存储/Android/data/com.tencent.mm/cache/`
- Find 32-char folder -> finder/video -> rename .mp4
- Unstable, path varies by version

## Useful yt-dlp commands for this user
```powershell
# With video URL (once obtained via Fiddler)
python -m yt_dlp --referer "https://weixin.qq.com/" ^
  --add-header "User-Agent: Mozilla/5.0 ..." ^
  "VIDEO_URL" ^
  -o "C:\Users\Amos\Videos\视频号\%(title)s.%(ext)s"

# For m3u8 streams
python -m yt_dlp --downloader ffmpeg "URL"
```

## Lessons learned
1. Don't propose closed-source tools after user was burned by scribe-transcribe
2. Don't generate generic research docs — user is a single person, not a team
3. User has strong technical knowledge (SSL pinning) — respect it
4. Always check what's already installed before proposing new tools
5. yt-dlp is the universal downloader (1747 extractors, m3u8/cookies/referer support)
