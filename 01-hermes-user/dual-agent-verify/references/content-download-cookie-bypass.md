# Cookie-Based Anti-Scrape Bypass (B站 / 其他平台)

## Problem
yt-dlp from certain IP ranges (WSL2, cloud VPS) hits HTTP 412 Precondition Failed on Bilibili. Standard headers/user-agent changes don't help.

## Solution: Browser Cookies

### Step 1: Export cookies
- Install "Get cookies.txt" (Chrome/Edge extension)
- Log into the target site (bilibili.com, etc.)
- Export cookies → save as `cookies.txt` (Netscape format)

### Step 2: Strip non-target cookies
The exported file often contains cookies from other sites (msn.com, etc.) that cause Python 3.14's http.cookiejar assertion errors:

```bash
# Extract only target-site cookies
grep -i bilibili cookies_raw.txt > cookies_bili.txt
# Add Netscape header
head -4 cookies_raw.txt | head -4 > cookies_header.txt
cat cookies_header.txt cookies_bili.txt > cookies.txt
```

### Step 3: Run yt-dlp with cookies
```bash
yt-dlp --cookies cookies.txt -x --audio-format m4a "URL"
```

### Windows-specific notes
- Hermes venv Python at `C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe -m yt_dlp` works with cookies on Windows
- WSL2 pip-installed yt-dlp may hit Python 3.14 cookiejar assertion bug — use Windows-side Python instead
- Set `HTTP_PROXY="" HTTPS_PROXY=""` to avoid proxy conflicts (e.g., wx-dl proxy on port 2023)

### Verified working command
```powershell
C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python -m yt_dlp --cookies cookies.txt -x --audio-format m4a --output "downloads\%%(playlist_index)02d-%(title)s.%%(ext)s" "URL"
```

## Applicable platforms
- Bilibili (verified ✅)
- Pattern applies to any site that requires login cookies to bypass 412/403
