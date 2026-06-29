# 国内访问海外学术资源方案对比

> 2026-06-27 实战记录。环境：WSL2 (Ubuntu) on Windows 10, 无代理直连。

## 直连可用的海外资源

| 服务 | 域名 | 是否可直连 | 备注 |
|------|------|-----------|------|
| OpenAlex API | api.openalex.org | ✅ 直连 | 学术作品元数据，2.5亿条 |
| CrossRef API | api.crossref.org | ✅ 直连 | DOI 注册中心 |
| Hermes Docs | hermes-agent.nousresearch.com | ✅ 直连 | Docusaurus 构建的文档站 |
| PyPI | pypi.org | ✅ 直连 | Python 包索引 |
| GitHub API | api.github.com | ⚠️ 有时通 | rate limit 严格 |

## 直连不通的海外资源

| 服务 | 现象 | 替代方案 |
|------|------|---------|
| google.com | TCP 超时 | 无 |
| github.com (raw内容) | TCP 超时 | 用 api.github.com 代替 |
| lite.duckduckgo.com | TCP 超时 | 用 cn.bing.com 代替 |
| huggingface.co | TCP 超时 | 走镜像站 |
| npm registry | TCP 超时 | 走淘宝镜像 |

## 直连策略

1. OpenAlex 是学术搜索首选——JSON API, 结构化数据, 免费, 直连
2. Bing CN (cn.bing.com) 是一般网页搜索首选——国内直连, 中英文结果
3. 翻墙后所有限制解除, 优先 DuckDuckGo Lite 和 Google
