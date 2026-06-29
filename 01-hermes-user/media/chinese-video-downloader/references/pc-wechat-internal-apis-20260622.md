# PC 微信视频号内部 API 探针记录 (2026-06-22)

## 背景

用户需要扒取"卢哥学调味"视频号全部视频。公开 API 受限，尝试从 PC 微信内部提取端点和调用方式。

## PC 微信 xworker JS 发现

### 位置
```
C:\Users\Amos\AppData\Roaming\Tencent\xwechat\radium\users\{userHash}\xworker\finder\12\worker
```

这是一个 ZIP 包，内含 `dist/xworker.js` (~7KB 压缩后的 JS bundle)。

### 关键端点

```js
class O extends x {
    async getPcRecommend(t) {
        // 首页推荐流
        return this.post({
            url: "/cgi-bin/micromsg-bin/pc_findergetpcrecommend",
            id: 6638,       // CGI command ID
            scope: "finderLive",
            data: t
        });
    }
    async pcFlow(t) {
        // 账号视频流/个人主页
        return this.post({
            url: "/cgi-bin/micromsg-bin/pc_finderpcflow",
            id: 11597,      // CGI command ID
            scope: "finderProfile",
            data: t
        });
    }
}
```

### 请求方式

不走 HTTP POST 直调，而是通过 WeChat 内部桥接：

```js
class x {
    async post(t) {
        const s = "finderH5ExtTransfer";   // 调用名
        const c = {
            url: t.url,                     // CGI URL
            cgi_cmdid: t.id,                // 命令ID
            scope: t.scope,
            req_json: JSON.stringify(g(t.data)),  // 请求体（camelCase→snake_case）
            is_security_check: false
        };
        const o = await I.invoke(s, c);     // 走 xwebCore.invoke
        // 返回值从 jsapi_resp.resp_json 中提取
    }
}
```

`xwebCore.invoke` 是 WeChat 的 Chromium Embedded Framework 原生桥接，外部无法直接调用。

### 直接 HTTP 试探结果

```
POST https://channels.weixin.qq.com/cgi-bin/micromsg-bin/pc_finderpcflow
→ Status: 200
→ Body: {"errCode":-1,"errMsg":"Cannot POST /cgi-bin/micromsg-bin/pc_finderpcflow"}
```

CGI 端点存在但拒绝外部 POST，需要 WeChat 会话签名/鉴权。

## 公开 API 可用性

| 接口 | 状态 | 说明 |
|------|------|------|
| `feed/get_feed_info` | ✅ 可用 | 需 shortUri + 正确 Referer/Origin |
| `feed/get_userpage` | ❌ 请求异常 | 各种参数组合均无效 |
| `feed/search` | ❌ 请求异常 | 需登录态 |
| `search/search` | ❌ 请求异常 | 需登录态 |

### get_feed_info 成功示例

```python
headers = {
    "User-Agent": "Mozilla/5.0 ...",
    "Content-Type": "application/json",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://channels.weixin.qq.com",
    "Referer": "https://channels.weixin.qq.com/finder-preview/pages/sph?id={shortUri}",
}
r = requests.post(
    "https://channels.weixin.qq.com/finder-preview/api/feed/get_feed_info",
    json={"shortUri": SHORT_URI, "baseReq": {}},
    headers=headers,
    timeout=10,
)
```

返回数据包含：`authorInfo.nickname`, `feedInfo.description`, `feedInfo.favCountFmt`, `feedInfo.likeCountFmt`, `feedInfo.forwardCountFmt`, `feedInfo.commentCountFmt`, `feedInfo.createtime` (unix timestamp), `feedInfo.coverUrl`.

## PC 微信视频号的技术限制

1. **视频号页面是 Chromium SPA 空壳** — 浏览器直接打开 `channels.weixin.qq.com/finder-preview/pages/sph?id=X` 返回空 HTML，无 SSR
2. **PC 微信内 feed 排序随机** — 不是时间倒序，官方故意的
3. **开发者工具** — 不确定 PC 微信界面能否按 F12 打开 DevTools（可能被禁用）
4. **本地缓存** — WeChat 用 MMKV 存储数据（位置：`mmkv/xweb_user_storage/`），格式为二进制键值存储，不易直接提取
5. **没有公开的账号搜索 API** — 目前无法通过公开 API 根据昵称找到账号

## 当前可行路径

| 路径 | 可行性 | 方法 |
|------|--------|------|
| 单条视频元数据 | ✅ | `get_feed_info` API |
| 账号全量视频列表 | ❌ | 所有已知公开 API 均需鉴权 |
| 视频文件下载 | ❌ | MITM 代理已封、CGI 需内部鉴权 |
| PC 微信内录屏 | ⚠️ | 可看到视频但排序随机，需手动翻找 |

## 未来可能的突破点

- PC 微信的 Chromium 调试端口（`--remote-debugging-port`）如果可开启，可连接 DevTools Protocol 控制页面、提取 API 调用和 Cookie
- WeChat 的 Cookie 提取（`mmkv/xweb_user_storage` 加上 MMKV 解码）
- 扫码授权：视频号页面有扫码入口，扫完后浏览器会话可用
