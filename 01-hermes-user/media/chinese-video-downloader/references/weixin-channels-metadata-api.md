# WeChat Channels (微信视频号) Metadata API

## When to Use

When you need to inspect WeChat Channels video metadata (author, description, engagement stats, timestamps) **without downloading the video**. This is useful for:
- Pre-screening content before committing to a download
- Content research / competitive analysis
- Automating content discovery from Channels

## How It Works

The Channels SPA loads two JS bundles from `res.wx.qq.com`:
- `feed.*.js` — feed/video component logic
- `merlin.*.js` — API client framework

By reading these bundles you can find the API endpoint, request format, and required headers.

## Steps

### 1. Identify the short URI
From the URL `https://weixin.qq.com/sph/{ID}` or `https://channels.weixin.qq.com/sph/{ID}`, extract the ID (e.g., `ALT4nXSJOb`).

### 2. Call the API endpoint

Send a POST request to:

```
POST https://channels.weixin.qq.com/finder-preview/api/feed/get_feed_info
```

**Required headers:**
- `Content-Type: application/json`
- `Origin: https://channels.weixin.qq.com`
- `Referer: https://channels.weixin.qq.com/finder-preview/pages/sph?id={ID}` or similar channels.weixin.qq.com URL
- `Accept: application/json, text/plain, */*`

**Request body:**
```json
{
  "shortUri": "ALT4nXSJOb",
  "baseReq": {}
}
```

No authentication token (`generalToken`) is needed if the correct headers are set.

### 3. Parse the response

```json
{
  "data": {
    "authorInfo": {
      "nickname": "频道名称",
      "headImgUrl": "...",
      "authIconUrl": "..."
    },
    "feedInfo": {
      "description": "视频描述文本",
      "favCountFmt": "收藏数",
      "likeCountFmt": "点赞数",
      "forwardCountFmt": "转发数",
      "commentCountFmt": "评论数",
      "createtime": 1774193281,
      "coverUrl": "...",
      "picInfo": []
    },
    "sceneInfo": {
      "dynamicExportId": "...",
      "commentScene": 39,
      "entryScene": 64,
      "entryCardType": 48
    }
  }
}
```

- `createtime` is a Unix timestamp (seconds since epoch)
- `isHardAd` indicates if it's a paid ad
- `picInfo` is non-empty for gallery/image posts (mediaType=2)

## Pitfalls

- **Missing Referer/Origin**: The API returns 401 if you omit these headers. `Referer` must point to a `channels.weixin.qq.com` URL.
- **Wrong URL domain**: `weixin.qq.com/sph/...` redirects to `channels.weixin.qq.com/finder-preview/pages/sph?id=...`. Use the channels domain for the Referer header.
- **GET vs POST**: The endpoint only accepts POST. GET requests get 401.
- **No SSR at all**: The SPA returns identical empty HTML for all user agents (Googlebot, Facebook crawler, etc.) — do not bother trying different user agents.
- **Video stream URL**: The `coverUrl` is available but actual video URLs are token-protected. Users must open the link in WeChat to watch.

## Example Request (Python)

```python
import json, urllib.request

url = 'https://channels.weixin.qq.com/finder-preview/api/feed/get_feed_info'
data = json.dumps({"shortUri": "ALT4nXSJOb", "baseReq": {}}).encode()

req = urllib.request.Request(url, data=data, headers={
    'User-Agent': 'Mozilla/5.0 ...',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://channels.weixin.qq.com',
    'Referer': 'https://channels.weixin.qq.com/finder-preview/pages/sph?id=ALT4nXSJOb',
})
with urllib.request.urlopen(req, timeout=10) as resp:
    result = json.loads(resp.read().decode('utf-8'))
    print(json.dumps(result, indent=2, ensure_ascii=False))
```

## Reverse-Engineering Details

### Page Structure

The SPA page (`weixin.qq.com/sph/{ID}`) redirects to `channels.weixin.qq.com/finder-preview/pages/sph?id={ID}`.

Both URLs return identical empty HTML. No SSR for any user agent tested:
- Googlebot: empty SPA shell (~2185 bytes)
- Facebook crawler: empty SPA shell
- Mobile Safari: empty SPA shell

### JS Bundles Discovered

Loaded from `//res.wx.qq.com/t/wx_fed/finder/web/finder-preview/res/assets/`:

| Bundle | Size | Purpose |
|--------|------|---------|
| `feed.{hash}.js` | ~77 KB | Feed/SPH component, video player, UI |
| `merlin.{hash}.js` | ~313 KB | API client, URL resolution, request framework |

### Endpoint Discovery Process

1. In `merlin.{hash}.js`, found the base URL class:
```js
const Ec = "/finder-preview";
class Gm extends _c {
    constructor() { super({ baseURL: `${Ec}/api` }); }
}
class Ym extends Gm {
    getFeedInfo(e) { return this.post({ url: "feed/get_feed_info", data: { ...e } }); }
    getProfileInfo(e) { return this.post({ url: "feed/get_userpage", data: { ...e } }); }
}
const Jm = new Ym;
```

2. Found the call site in `feed.{hash}.js`:
```js
const o = Hr().token || Qm("token") || "",
      a = window.location.pathname.includes("/sph"),
      l = a ? dg(Hr().id) : Hr().eid;
// ...
return o ? (await Ya.getFeedInfo({
    baseReq: { generalToken: n },
    ...a ? { shortUri: o } : { exportId: o }
})).data.sceneInfo : void 0;
```

3. `Hr()` is the component's `useRoute()` — reads URL query params. `Qm()` reads cookies.
4. Two modes: `/sph` path → `shortUri`, `/feed` path → `exportId`.

### Token Not Required

Despite the JS code attempting to pass `generalToken` (from URL params or cookies), the API accepts empty/null values and returns full data when correct headers are set.

### Limitations

- **Only `get_feed_info` works without auth.** The `search/search` and `feed/get_userpage` endpoints return "请求异常" without a valid WeChat session cookie. This was confirmed 2026-06-22.
- Video playback URLs are token-protected — not extractable without WeChat session.
- Image gallery posts (mediaType=2) have picInfo populated with cover images.
- The `sceneInfo.expiredTime` suggests the export link may expire eventually.
- The MITM proxy download approach (scribe-transcribe / wx-dl.exe) no longer works as of 2026-06 — WeChat has patched the video streaming protocol.
