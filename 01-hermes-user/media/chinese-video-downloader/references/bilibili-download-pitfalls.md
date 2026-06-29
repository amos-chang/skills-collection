# Bilibili Download Pitfalls & Workarounds

## HTTP 412 Precondition Failed

Bilibili blocks requests from certain IP ranges (especially non-Chinese/WSL2 IPs) with HTTP 412. Also blocks unauthenticated requests.

**Fix:** Export cookies from a logged-in browser session. See SKILL.md for the detailed flow.

## Netscape Cookie File Format Issues

### Problem
yt-dlp (via Python 3.14+ cookiejar) has a strict Netscape parser that rejects cookies with:
- Empty values
- Domains without leading dot
- Cross-domain entries mixed in

### Solution: Clean the cookie file
```bash
# Keep only the header + Bilibili entries
head -4 cookies_all.txt > cookies.txt
grep -i bilibili cookies_all.txt >> cookies.txt
```

### Verification
After cleaning, the file should contain only:
- Lines starting with `.bilibili.com` or `.www.bilibili.com`
- Key login cookies: SESSDATA, bili_jct, DedeUserID, buvid3, buvid4

## Proxy Conflict with wx-dl.exe

### Problem
If `wx-dl.exe` (scribe-transcribe proxy on port 2023) was previously started, the Windows proxy settings may still point to 127.0.0.1:2023. yt-dlp inherits these proxy settings via HTTP_PROXY/HTTPS_PROXY env vars, causing:
```
WinError 10048 - 通常每个套接字地址(协议/网络地址/端口)只允许使用一次
```

### Fix
```powershell
# Clear proxy before running yt-dlp
$env:HTTP_PROXY = ""
$env:HTTPS_PROXY = ""
yt-dlp [args]

# Or in Python subprocess:
env = os.environ.copy()
env["HTTP_PROXY"] = ""
env["HTTPS_PROXY"] = ""
subprocess.run([...], env=env)
```

## "NA" Titles in Flat Playlist Mode

Bilibili extractor doesn't return titles in `--flat-playlist --print %(title)s`. Titles only resolve during the download phase.

**Workaround:** Test a single video first:
```powershell
python -m yt_dlp --cookies cookies.txt --skip-download --print title "https://www.bilibili.com/video/BVxxxxxxxx"
```

## 1080P Format Missing

"Format(s) 1080P 高码率 are missing; you have to become a premium member to download them."

This is expected for free users. yt-dlp automatically falls back to the next available format (usually 30280 for audio-only). The downloaded audio quality is sufficient for transcription.

## WSL2 Python 3.14 cookiejar Bug

The cookiejar in Ubuntu 26.04's Python 3.14 has a bug where `domain_specified == initial_dot` assertion fails on valid Netscape cookies. Symptoms:
```
http.cookiejar.LoadError: invalid Netscape format cookies file
```

**Fix:** Always use the Windows/Hermes venv Python for cookie-authenticated downloads, not WSL2's system Python.
