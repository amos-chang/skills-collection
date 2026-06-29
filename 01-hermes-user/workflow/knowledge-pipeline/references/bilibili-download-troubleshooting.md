# Bilibili Download Troubleshooting

## Common Error: HTTP 412 Precondition Failed

### Symptoms
```
ERROR: [BiliBili] BVxxxxxxxx: Unable to download JSON metadata: HTTP Error 412: Precondition Failed
```

### Root Cause
Bilibili actively blocks scraping from non-Chinese IP ranges. The 412 is a geographic/content-delivery restriction, not a simple header issue. Adding User-Agent or Referer headers alone does NOT fix it.

### Solutions (try in order)

#### 1. Use browser cookies (if you have a Bilibili account)
```bash
yt-dlp --cookies-from-browser chrome "https://www.bilibili.com/video/BVxxxxxx"
```
Requires Chrome/Edge with a logged-in Bilibili session. Works because authenticated requests bypass the 412 check.

**Note:** `--cookies-from-browser` only works if the browser's profile is accessible (won't work from WSL2 pointing at a Windows browser). Use Method 2 instead for WSL2.

#### 2. Cookie file (manual export) — MOST RELIABLE
1. Install "Get cookies.txt" (Chrome/Edge extension)
2. Log into bilibili.com in browser
3. Export all cookies → save as `cookies_all.txt`
4. **Clean the cookie file** (critical step — prevents Netscape format parsing failures in Python 3.14):
   ```bash
   head -4 cookies_all.txt > cookies.txt
   grep -i bilibili cookies_all.txt >> cookies.txt
   ```
5. Run:
   ```bash
   yt-dlp --cookies cookies.txt "https://www.bilibili.com/video/BVxxxxxx"
   ```

**Why cleaning is necessary:** The exported file contains cookies for other domains (msn.cn, etc.) with empty values that trigger an assertion in Python 3.14's cookiejar parser (`domain_specified == initial_dot` AssertionError). Only Bilibili entries are clean.

#### 3. Download from Windows directly (not WSL2)
Windows may have a different IP route. Use Hermes venv Python:
```powershell
C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python -m yt_dlp --cookies cookies.txt -x --audio-format m4a "https://space.bilibili.com/xxxxxx/video"
```

#### 4. Use a China-based proxy/VPN
Route traffic through a mainland China exit node.

#### 5. Alternative tools
- **lux** (Go-based downloader, may handle auth differently)
- **bilili** (dedicated Bilibili CLI tool)
- **BBDown** (C# Bilibili downloader for Windows)

### If downloading is blocked
**Fallback**: use 通义听悟 (Tongyi Tingwu) or browser screen recording (OBS) to capture content, then transcribe. This is slower but bypasses all technical blocks.
