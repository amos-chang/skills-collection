# 数据源参考手册

## 全球

### OpenAlex
- URL: https://openalex.org/
- API: https://api.openalex.org/
- Python: pyalex (pip install pyalex)
- 覆盖: 2.5 亿学术作品，250K 期刊，全球机构
- 免费: ✅ 完全免费，无需 API Key
- 限制: 无 key 每秒 10 请求，提供邮箱得到 100/秒
- 支持语言: 英文为主，但索引中日韩论文的英文 metadata

### CrossRef
- URL: https://www.crossref.org/
- API: https://api.crossref.org/
- 覆盖: 1.5 亿+ DOI 记录，所有正规学术期刊
- 免费: ✅ 完全免费
- 限制: 无 key 每秒 50 请求，含 email 更高

### Open Library
- URL: https://openlibrary.org/
- API: https://openlibrary.org/developers/api
- 覆盖: 全球出版书籍
- 免费: ✅ 完全免费

## 日本

### CiNii (国立情报学研究所)
- URL: https://cir.nii.ac.jp/
- API: https://cir.nii.ac.jp/api/opensearch
- 覆盖: 日本大学论文、学会誌、博士論文
- 免费: ✅ API 完全公开，无 key
- 注意: 需要科学上网（GFW 可能阻断）

### NDL (国立国会図書館)
- URL: https://www.ndl.go.jp/
- API: https://developer.ndl.go.jp/
- 覆盖: 日本书籍、雑誌、官報、博士論文
- 免费: ✅ 但需免费注册 API key
- 注册: https://developer.ndl.go.jp/ 申请

### JAIRO/IRDB
- URL: https://jairo.nii.ac.jp/
- 覆盖: 日本大学机构库联合目录，100万+ 论文
- 协议: OAI-PMH
- 工具: oai-pmh-tools Python 库

## 韩国

### RISS (한국교육학술정보원)
- URL: http://www.riss.kr/
- 覆盖: 韩国国内大学论文、学位论文
- 限制: 部分内容需韩国 IP
- Python: riss-py (pip)

### KCI (한국학술지인용색인)
- URL: https://www.kci.go.kr/
- 覆盖: KCI 登载期刊论文
- 限制: 浏览器访问为主
- 替代: OpenAlex 搜索 Korean-affiliated 机构论文

## 中国

### CNKI (中国知网)
- URL: https://www.cnki.net/
- 覆盖: 中国学术期刊 5000+ 种
- 限制: 需要机构订阅
- GitHub: cnki-downloader (~500⭐)

## 下载全文

### Sci-Hub
- 覆盖: 付费期刊论文（Elsevier, Springer, Nature, IEEE 等）
- 工具: sci-hub-py (pip), sci-hub-manager (Java GUI)

### Library Genesis (LibGen)
- 覆盖: 学术书籍 + 论文
- 工具: libgen-api (pip), papis (自带 LibGen 后端)

### Anna's Archive
- 覆盖: LibGen + Z-Library + Sci-Hub + 读秀（中文）
- 工具: annas-archive-cli (GitHub 安装)
- 特点: 亚洲书籍/论文覆盖最广

## 综合工具

| 工具 | 类型 | 推荐理由 |
|------|------|---------|
| papis | CLI | 命令行一站式搜索/下载/管理，多后端 |
| pyalex | Python | OpenAlex Python 客户端 |
| Zotero | GUI | 文献管理 + 浏览器抓取 + 插件生态 |
| paperlib | GUI | 现代桌面端多源搜索 |
