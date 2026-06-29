# Web Search Fallback (无 Portal 时使用)

> 实战验证于 2026-06-27，WSL2 + Windows 10 环境
> 当 web_search 工具不可用时（无 Nous Portal 订阅），用 terminal + curl 替代

## 方案 A：Bing CN（国内直连，推荐）

从 WSL2 直连 cn.bing.com 无需翻墙，TCP/TLS 正常。

```bash
# 搜索（返回完整 HTML）
curl -s --connect-timeout 5 --max-time 10 \
  -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  "https://cn.bing.com/search?q=URL_ENCODED_QUERY"
```

**解析结果：** Bing 返回标准 `<h2><a>` 结构，可在结果中提取标题+链接。如果通过 `execute_code` 调 Python，用 `re` 或 `BeautifulSoup` 更好处理。

**已验证 2026-06-27：** "test" 搜索返回了包括中国科学技术大学测速站、speedtest.cn、百度百科等真实结果。Bing CN 在中国可用。

```bash
# 快速提取结果标题
curl -s ... | grep -oP '<h2><a[^>]*href="([^"]*)"[^>]*>.*?</a></h2>' | head -10
```

## 方案 B：OpenAlex（学术论文，全球直连）

OpenAlex API（api.openalex.org）从国内可直连，无需翻墙。2.5亿篇学术作品。

已在 `academic-search` skill 中封装。通过 `execute_code` 调 `pyalex` 库或直接 urllib 请求。

```python
import urllib.request, json
url = "https://api.openalex.org/works?search=YOUR_QUERY"
req = urllib.request.Request(url, headers={"User-Agent": "Hermes Agent"})
data = json.loads(urllib.request.urlopen(req, timeout=15).read())
```

## 方案 C：DuckDuckGo Lite（需翻墙）

海外环境可用，纯 HTML 无 JS，终端友好：
```
https://lite.duckduckgo.com/lite?q=QUERY
```
**注意：从中国直连不通。** 需要 Clash 代理。

## 各方案对比

| 方案 | 国内可用 | 需翻墙 | 内容覆盖 | 解析难度 |
|------|---------|--------|---------|---------|
| Bing CN | ✅ | ❌ | 中英文混合，偏国内 | 中（HTML） |
| OpenAlex | ✅ | ❌ | 学术论文（全球） | 低（JSON API） |
| DuckDuckGo Lite | ❌ | ✅ | 全球网页 | 低（纯HTML） |
| Baidu | ❌(CAPTCHA) | ❌ | 国内 | 高（验证码墙） |

## execute_code 中搜索的最佳实践

```
execute_code 中调 terminal() 的 curl 可以搜
         ↓
execute_code 中调 urllib.request 可以调 OpenAlex API
         ↓
两者选其一，不必两轮
```

## 已知限制
- Bing CN 搜索海外技术内容（GitHub、Stack Overflow）效果不如 Google
- 不翻墙无解：GitHub、Google、Stack Overflow、npm registry 直连不通
- 大段 HTML 解析费流量和 token，优先 JSON API
