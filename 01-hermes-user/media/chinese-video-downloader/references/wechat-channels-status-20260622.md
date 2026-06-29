# WeChat Channels Status — 2026-06-22 Probe Results

## Summary

微信视频号内容获取管道大幅收窄。以下为当天的完整探测记录。

## scribe-transcribe / wx-dl.exe

| Item | Status |
|------|--------|
| wx-dl.exe binary | Exists at `C:\Users\Amos\scribe-transcribe\bin\wx-dl.exe` (~37MB) |
| API port 2022 | Responds: `{"code":0,"data":{"channels":{"available":false},"version":"260507"},"msg":"ok"}` |
| MITM proxy port 2023 | Accepts connections but no download interception works |
| User confirmation | "微信的技术已经升级了，没办法下载视频了" |
| **Verdict** | ❌ Broken — don't attempt to use for new downloads |

### Past Downloads (16 completed, June 11-12)
All in `C:\Users\Amos\scribe-transcribe\downloads\`. Mix of MP4 (video) and MP3 (audio-only). Includes content from accounts like 奶牛Denny, dontbesilent, 美食账号等.

## Public API Endpoints

| Endpoint | URL | Status | Response |
|----------|-----|--------|----------|
| get_feed_info | `POST /api/feed/get_feed_info` | ✅ Works | Full metadata with shortUri + correct Referer |
| get_userpage | `POST /api/feed/get_userpage` | ❌ Needs auth | `{"error":{"name":"ServerError","message":"请求异常"}}` |
| search | `POST /api/search/search` | ❌ Needs auth | Same error |
| feed/search | `POST /api/feed/search` | ❌ Needs auth | Same error |

Tried payloads:
- `{"nickname":"卢哥学调味","baseReq":{}}`
- `{"username":"卢哥学调味","baseReq":{}}`
- `{"exportId":"卢哥学调味","baseReq":{}}`
- `{"keyword":"卢哥学调味","searchType":2,"scene":0,"baseReq":{}}`

All failed with "请求异常" regardless of payload shape. The API requires a valid WeChat session cookie (`generalToken` in the JS code).

## Browser Scraping

| Approach | Result |
|----------|--------|
| `channels.weixin.qq.com/finder-preview/search?query=...` | SPA empty shell, no content renders without WeChat login |
| Baidu search for "卢哥学调味 视频号" | No WeChat Channels link found in results |
| Google (via Puppeteer sandbox) | `net::ERR_CONNECTION_TIMED_OUT` — blocked in sandbox |
| Bing | SPA did not render |

## PC WeChat

The user **can** access the account's profile page in PC WeChat, but:
- Feed is randomly sorted, not chronological
- No way to extract account ID / shortUri from the UI
- No way to programmatically scrape the feed

## PC WeChat Internal CGIs (discovered via xworker reverse-engineering)

The PC WeChat video号 worker (`.../xworker/finder/12/worker`, a ZIP with `dist/xworker.js`) reveals internal CGI endpoints called via the WeChat native bridge (`xwebCore.invoke`):

| Endpoint | CGI ID | Scope | Purpose |
|----------|--------|-------|---------|
| `/cgi-bin/micromsg-bin/pc_finderpcflow` | 11597 | `finderProfile` | Account profile video feed |
| `/cgi-bin/micromsg-bin/pc_findergetpcrecommend` | 6638 | `finderLive` | Recommended/feed tab |

**These ARE NOT accessible via plain HTTP.** The JS code:
```js
class x {
    async post(t) {
        // Uses xwebCore.invoke("finderH5ExtTransfer", {...}) native bridge
        // req_json wraps the payload, cgi_cmdid identifies the endpoint
    }
}
```

Direct `POST` to `/cgi-bin/micromsg-bin/pc_finderpcflow` returns `{"errCode":-1,"errMsg":"Cannot POST /cgi-bin/micromsg-bin/pc_finderpcflow"}` regardless of content-type (JSON, form-urlencoded, binary). The endpoint only accepts requests from the WeChat Chromium Embedded Framework's internal IPC, not external HTTP.

**Not exploitable without a WeChat session injection into the browser context.**

## What Still Works

1. **Single video metadata lookup** — if you have a `shortUri` (from shared link), `get_feed_info` returns full metadata
2. **PC WeChat screen recording** — `record-ref.ps1` can capture the window, but feed randomness is a problem
3. **Bilibili** — yt-dlp with cookies still works fine (see main skill)

## What's Blocked

1. ❌ Video file download (MITM proxy patched)
2. ❌ Account video list retrieval (API needs auth)
3. ❌ Browser-based scraping (SPA empty shell without WeChat login)
4. ❌ Chronological feed in PC WeChat (random sort)

## Open Questions

- Does a valid WeChat session cookie (from PC WeChat browser inspect or cookie export) work with the public API?
- Can we extract the account's `exportId` from PC WeChat's internal HTTP requests (via Fiddler/Charles proxy)?
- Does the PC WeChat video号 page use a predictable URL pattern we can tap into?
