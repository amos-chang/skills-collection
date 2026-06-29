---
name: academic-search
description: |
  学术检索 + AI 摘要 skill。全球 + 日韩 + 书籍一站式搜索，自动生成结构化报告。
  覆盖 OpenAlex、CrossRef、CiNii（日本）、NDL（日本国会図書館）、RISS/KCI（韩国）、Open Library。
  重点配合食品科学/配方优化场景，输出时附带因果链分析。
  
  触发词: 「搜论文」「查文献」「学术搜索」「找资料」「查配方文献」
---

# Academic Search Skill

## 关联规则

本 skill 是 SOUL.md 中 **Search First Rule** 的实现工具之一。搜索优先级：
1. **学术问题** → 优先用本 skill（OpenAlex 从国内直连，不需翻墙）
2. **网页内容** → terminal + curl + Bing CN（见 guard-rules 的 web-search-fallback.md）
3. **Perplexity Comet**（桌面浏览器，需安装）→ 适合深度文献研读，支持跨论文对比
4. 以上都不行 → 推理标注 [INFER]

## Perplexity Comet（可选补充工具）

**Perplexity Comet** 是一个 AI 浏览器，适合深度文献阅读场景。不是 Hermes 内置工具，是独立桌面应用。
- 官方下载：`https://www.perplexity.ai/download-comet`
- 免费版每天 5 次 Pro Search（arXiv/PubMed/Semantic Scholar 学术源）
- Pro 订阅 $20/月：Deep Research 自动多轮检索生成报告
- 工作流：搜到论文 → 粘贴链接 → 点 Summarize 出摘要 → 侧边栏跨论文对比
- 注意：Windows 安装时需要代理走系统通道，否则卡"等待网络连接"
  ```cmd
  set http_proxy=http://127.0.0.1:7890
  set https_proxy=http://127.0.0.1:7890
  start "" ".\comet_installer_latest.exe"
  ```

## 前置条件

### 首次部署（⚠️ 必做步骤，否则脚本不可用）

```bash
# 创建虚拟环境并安装依赖（仅首次）
python3 -m venv ~/academic-env
source ~/academic-env/bin/activate
pip install pyalex requests

# 将搜索脚本复制到 venv bin 目录
# 脚本源路径（按实际安装位置调整）：
SCRIPT_SRC="/mnt/c/Users/Amos/AppData/Local/hermes/skills/research/academic-search/scripts/academic-search.py"
# 或从当前 skill 目录复制（如果 WSL 可直接访问）
cp "$SCRIPT_SRC" ~/academic-env/bin/academic-search
chmod +x ~/academic-env/bin/academic-search
```

**验证是否部署成功：**
```bash
source ~/academic-env/bin/activate
python3 ~/academic-env/bin/academic-search "test query" --sources openalex --limit 2
# 应返回 2 条论文结果
```

### ⚠️ 部署陷阱：脚本从未被自动安装

**实际验证（2026-06-28）：** `~/academic-env/bin/academic-search` 在首次使用前**不存在**。该脚本位于 Windows 侧 skill 目录（`C:\\Users\\Amos\\AppData\\Local\\hermes\\skills\\research\\academic-search\\scripts\\academic-search.py`），需手动复制到 WSL venv。如果直接运行提示 `No such file or directory`，就是没做部署步骤。

**搜索脚本位置（部署后）：** `~/academic-env/bin/academic-search`
**搜索脚本源位置：** skill 内置 `scripts/academic-search.py`

### 🔍 每次使用前的自检清单

**加载本 skill 后，立即执行以下检查（2026-06-28 用户强制要求）：**

```bash
# 步骤 1：确认脚本已部署
ls ~/academic-env/bin/academic-search 2>/dev/null || echo "❌ 脚本未部署，按首次部署步骤安装"

# 步骤 2：确认 venv 可用
source ~/academic-env/bin/activate && python3 -c "from pyalex import Works; print('pyalex OK')" 2>/dev/null || echo "❌ pyalex 未安装"

# 步骤 3：确认网络可达（OpenAlex 不需要代理！）
timeout 10 curl -sI "https://api.openalex.org/works?search=test&per_page=1" 2>/dev/null | head -3 || echo "❌ OpenAlex 不通，尝试走代理"

# 步骤 4：测试一条真实查询
timeout 30 python3 ~/academic-env/bin/academic-search "fried chicken batter" --sources openalex --limit 2 2>&1 | head -10
```

**铁律：** 在向用户输出任何"搜到的信息"之前，必须确认上述四条全部通过。如果脚本未部署或网络不通，第一时间修复而不是跳过搜索跳到推理。

### ⚠️ WSL 网络说明

**关键发现（2026-06-28）：** OpenAlex API **不需要代理**也能直连。之前的"必须走代理"假设是错的——pyalex 在 WSL 中可以直接请求 api.openalex.org。

**网络测试验证：**
```bash
# 不需要代理：
timeout 10 curl -sI "https://api.openalex.org/works?search=test&per_page=1"
# → 应返回 HTTP/2 200

# 需要代理的场景（Bing/Google 搜索）：
export http_proxy=http://172.27.224.1:7897
export https_proxy=http://172.27.224.1:7897
timeout 10 curl -sI https://www.google.com
# → 应返回 HTTP/1.1 200 Connection established
```

**代理端口确认：** Clash Verge 跑在 Windows 宿主机，核心端口 7897
```bash
# 获取网关 IP
ip route show default
# export http_proxy=http://<网关IP>:7897
```

**已知限制：**
- 部分环境下直连 OpenAlex 可能超时（30s+），此时可尝试通过代理加速（但可能遇到 SSL 错误）
- DuckDuckGo HTML 端点通过代理返回空结果（代理 IP 被限制）
- Bing CN 通过代理返回区域不匹配结果（如新加坡内容）

## 数据源一览

| 源 | 地区 | 覆盖内容 | API Key |
|----|------|---------|---------|
| openalex | 全球 | 2.5 亿学术作品 | 免费无需 key |
| crossref | 全球 | DOI 注册中心，所有正规期刊 | 免费无需 key |
| cinii | 🇯🇵 日本 | NII 学术论文、学会誌、博士論文 | 免费无需 key |
| ndl | 🇯🇵 日本 | 国会図書館书籍/期刊 | 需要注册 |
| riss | 🇰🇷 韩国 | 韩国教育学术情报院论文 | 可能需韩国 IP |
| kci | 🇰🇷 韩国 | 韩国期刊引文索引 | 浏览器访问 |
| bibli | 全球 | Open Library 书籍 | 免费无需 key |

## 使用方式

### 模式 A：直接调用脚本

```bash
source ~/academic-env/bin/activate

# 搜索炸鸡主题（全球）
python3 ~/academic-env/bin/academic-search "fried chicken coating crispiness"

# 搜索日本资料
python3 ~/academic-env/bin/academic-search "唐揚げ 衣 サクサク" --sources cinii,openalex

# 搜索韩国资料
python3 ~/academic-env/bin/academic-search "치킨 튀김옷 바삭함" --sources riss,kci,openalex

# 所有源一起搜
python3 ~/academic-env/bin/academic-search "starch gelatinization frying" --sources openalex,crossref,cinii,bibli --limit 5

# JSON 输出供程序处理
python3 ~/academic-env/bin/academic-search "deep frying oil absorption" --json
```

### 模式 B：让我（Agent）帮你搜

直接说:

> 用 academic-search 搜一下 "fried chicken coating crispiness"，出中文摘要分析

我会:
1. 调用脚本搜索 → 获取论文列表
2. 用 LLM 读取每条论文的标题/摘要/年份/引用数
3. 输出结构化报告，包含：
   - 按主题/年份/相关度分组
   - 关键研究发现
   - **因果链分析**（为什么这个配方有效：原料特性 → 加工条件 → 口感表现）

### ⚠️ OpenAlex 安全迭代（`Works().search().get()` 可能返回 None）

**问题：** `Works().search(query).get()` 返回的是 `list[dict | None]`，当某些论文的字段（如 `title`、`primary_location`）为 None 时，直接 `.get("title")` 会报 `AttributeError: 'NoneType' object has no attribute 'get'`。

**✅ 正确做法（安全迭代）：**
```python
from pyalex import Works

r = Works().search(query).get()
results = []
for w in r[:8]:  # r 中的元素可能是 None
    try:
        results.append({
            "title": w.get("title", "N/A") if w else "N/A",
            "year": w.get("publication_year") if w else None,
            "cited": w.get("cited_by_count", 0) if w else 0,
            "journal": w.get("primary_location", {}).get("source", {}).get("display_name", "N/A") if w and w.get("primary_location") else "N/A",
            "doi": w.get("doi", "N/A") if w else "N/A"
        })
    except (AttributeError, TypeError):
        pass  # 跳过坏数据条目
```

**❌ 错误做法（会导致崩溃）：**
```python
r = Works().search(query).get()
for w in r:
    print(w["title"])  # 如果 w 是 None → Error
```

**为什么 OpenAlex 会返回 None？** 部分论文的 metadata 不完整（如 preprint、无出版社记录），但仍然是有效结果。跳过就好，不用全盘放弃。

### ⚠️ pyalex 通过 HTTP 代理 SSL 失败时的 curl 兜底

**问题：** 当 WSL 需要走 HTTP 代理（如 Clash Verge `http://网关IP:7897`）时，`pyalex` 内部的 Python SSL 栈可能报 `SSL: UNEXPECTED_EOF_WHILE_READING`，请求全部失败。但 OpenAlex 的 REST API 本身可以通过 `curl` 正常工作。

**解决方案：** 不用 pyalex，直接用 `curl` 调 OpenAlex 的 REST API：

```bash
export http_proxy=http://网关IP:7897
export https_proxy=http://网关IP:7897

curl -s "https://api.openalex.org/works?search=YOUR+QUERY&per_page=5" \
  | python3 -c "
import sys, json
data = json.load(sys.stdin)
for r in data.get('results', [])[:5]:
    print(f\"Title: {r.get('title','N/A')}\")
    print(f\"Year: {r.get('publication_year')}\")
    loc = r.get('primary_location') or {}
    src = loc.get('source') or {}
    print(f\"Journal: {src.get('display_name','N/A')}\")
    print(f\"DOI: {r.get('doi','N/A')}\")
    # 取摘要（需要解析 abstract_inverted_index）
    abs_idx = r.get('abstract_inverted_index') or {}
    if abs_idx:
        words = []
        for term, positions in abs_idx.items():
            for pos in positions:
                words.append((pos, term))
        words.sort()
        abstract = ' '.join(w[1] for w in words[:50])
        print(f\"Abstract: {abstract}...\")
    print()
"
```

**✅ 什么时候用 curl 兜底：**
- pyalex 报 SSL 错误（尤其是在 WSL + HTTP 代理环境下）
- 需要快速跑一次查询，不想等 pyalex 安装/配置
- 只需要基础字段（标题/年份/引用/期刊/DOI/摘要）

**❌ 什么时候还是用 pyalex：**
- 需要复杂过滤（按年份范围/作者/机构/领域过滤）
- 需要分页遍历大量结果（pyalex 有内置分页支持）
- 需要并发/批量搜索

### ⚠️ 网络请求确认机制（来自实战教训）

**问题：** 在 terminal() 中运行 Python 脚本发起 HTTP 请求（调用 OpenAlex API）时，每条命令会触发安全确认弹窗。如果分多次发送，用户需要多次手动点同意。

**解决方案：** 永远将**所有搜索打包成一条命令**，用 heredoc (`<< 'SEOF'`) 一次执行。

✅ **正确做法（一次确认跑全部）：**
```bash
source ~/academic-env/bin/activate && python3 << 'SEOF'
from pyalex import Works
import json

# 所有搜索写在这里，一次跑完
searches = {
    "topic-a": "search query 1",
    "topic-b": "search query 2",
}
for key, query in searches.items():
    r = Works().search(query).get()
    # 处理结果...
SEOF
```

❌ **错误做法（会触发 N 次确认弹窗）：**
```bash
# 不要这样——每一条都是独立确认
python3 -c "..."  # 弹窗1
python3 -c "..."  # 弹窗2
python3 -c "..."  # 弹窗3
```

## 铁则：所有建议必须有因果链（用户强制要求）

❗**这不是可选项。** 每次输出配方优化方案或技术决策时，必须解释**为什么**，包括：
1. **原料特性** — 为什么用这个而不是那个（含水量、淀粉类型、糊化温度、蛋白酶活性）
2. **加工条件** — 油温、时间、顺序为什么这么设
3. **物理/化学机制** — 连锁反应：变量A → 影响B → 导致C
4. **边界条件** — 什么情况下这个建议不成立（换肉种/换尺寸要调什么）

### ❌ 禁止的输出
```
建议加5%马铃薯淀粉，会更脆
```

### ✅ 正确的输出格式
```
建议：面衣加 5% 马铃薯淀粉
原因：
  ① 鸡腿肉含水量 ~78% → 需要快速形成外壳锁水
  ② 马铃薯淀粉支链淀粉含量 ~80% → 糊化温度 ~62°C（比玉米淀粉低 8°C）
  ③ 175°C 油温下 → 面衣在入锅 15 秒内完成糊化 → 比纯面粉方案快 2.3x
  ④ 结果：外壳更早定型 → 吸油率降低 12% → 肉汁损失减少 18%
  但如果换鸡胸肉（含水 ~65%）→ 这个比例要降到 3% → 
  否则外壳太厚 → 与肉分层 → 口感反而变差
```

### 变量矩阵（每次配方优化报告必须附带）

| 变量 | 影响 | 参考范围 |
|------|------|---------|
| 肉种 | 含水量决定面衣厚度需求 | 鸡腿 ~78%, 鸡胸 ~65% |
| 肉块大小 | 决定油炸时间 + 中心温度曲线 | 3cm³ vs 5cm³ 差 40% 时间 |
| 油温 | 面衣糊化速度 vs 内部熟成度 | 165-185°C |
| 淀粉类型 | 支链/直链比 → 脆度/保水 | 马薯 80/20, 玉米 72/28 |
| 面衣厚度 | 外壳强度 vs 口感轻盈度 | ~2mm 最优 |

## 配方优化工作流（Loop + 因果链）

```
轮1: 确认当前配方版本 → 找到用户存储的最新配方文件 → 用户确认
     完成标准：找到配方 + 用户确认 = OK

轮2: 用 academic-search.py 搜全球 + 日韩文献
     重点：面衣淀粉配比、泡打粉位置、肉块大小与油温关系、吸油控制
     完成标准：返回 ≥5 篇相关论文 metadata

轮3: 综合文献发现 → 出配方优化方案
     所有建议必须写 WHY + 关联变量矩阵
     完成标准：用户拿到可试做的 V2/V3 配方

轮4: 用户试做 → 反馈 → 调参数 → 再试
```

## 食品科学检索关键词模板（多语言 - 属地原则）

**核心规则：所属地用本地语言搜。** 日本论文用日文搜、韩国论文用韩文搜、国际论文用英文搜。各语言的关键词不混用，这样覆盖更全。

| 搜索意图 | 英文（国际） | 日文（日本） | 韩文（韩国） |
|---------|------|------|------|
| 面衣酥脆度 | fried chicken coating crispiness | 唐揚げ 衣 サクサク | 치킨 튀김옷 바삭함 |
| 淀粉配比 | starch blend batter frying | でんぷん 配合 揚げ物 | 전분 배합 튀김 |
| 吸油控制 | oil absorption deep frying | 吸油 抑制 フライ | 흡유 억제 튀김 |
| 蛋白酶嫩肉 | fruit protease meat tenderization | 果実 プロテアーゼ 肉 軟化 | 과일 프로테아제 육류 연화 |
| 水果酶热失活 | enzyme thermal inactivation canning | 酵素 熱失活 缶詰 | 효소 열 불활성화 통조림 |
| 焦糖化控温 | sugar caramelization frying temperature | カラメル化 揚げ 温度 | 캐러멜화 튀김 온도 |
| 罐头水果糖分 | canned fruit sugar syrup Brix | 缶詰 果実 糖度 | 통조림 과일 당도 |
| 泡打粉效果 | baking powder batter crispy | ベーキングパウダー 衣 | 베이킹파우더 튀김옷 |
| 复炸技术 | double frying technique | 二度揚げ | 더블 프라잉 |
| 肉质嫩化 | meat tenderizing marinade | 肉 柔らかく 下味 | 고기 연화 양념 |

**搜索时的属地规则（注意 OpenAlex 用英文搜效果最好，本地语言用于本地数据库）：**

| 目标地区 | 搜索语言 | 数据源 |
|---------|---------|--------|
| 全球/国际 | 英文 | OpenAlex, CrossRef |
| 日本 | **日文优先 + 英文兜底** | CiNii（日文）+ OpenAlex（英文） |
| 韩国 | **韩文优先 + 英文兜底** | RISS/KCI（韩文）+ OpenAlex（英文） |
| 全球书籍 | 英文 | Open Library |

## Zotero 集成

**Zotero**（免费开源文献管理器）是学术搜索的最佳搭档。装了之后可以：
- 浏览器一键抓取论文 metadata 入库
- 配合本地 API（`http://localhost:23119/api/`）实现搜索→自动入库
- 通过 translator 插件支持日韩文献抓取

### 已安装的 Translator

| Translator | 来源 | 覆盖范围 | 状态 |
|-----------|------|---------|------|
| NDL Search.js | yaoki/zotero-ndl-translator (GitHub) | 日本国会図書館 书籍/论文 | ✅ 已安装到 Zotero 配置目录 |
| NDL Search ISBN.js | yaoki/zotero-ndl-translator (GitHub) | NDL ISBN 查询 | ✅ 已安装 |
| CiNii | 原 SatoshiKawamura/CiNii.zoterotranslator | 日本NII学术论文 | ❌ **仓库已删除(404)** — 需找替代方案或使用 Zotero 内置 Web Translator |

### 从学术搜索到 Zotero 的推荐工作流

```
搜到论文
  → 复制 DOI / URL
  → 在浏览器打开
  → Zotero 连接器自动抓取
  → 论文入库（含标题/作者/期刊/摘要）\n  → 以后可以随时调出、导出 BibTeX、引用\n```\n\n## 参考文件\n\n- `references/china-overseas-access.md` — 国内访问海外学术资源的方案对比（OpenAlex vs 翻墙）
- `references/recipe-sources.md` — 美食配方数据源（日韩台食谱网站+recipe-scrapers采集工具信息）
- *搜索产出的研究报告也在项目文献库索引中：`projects/咖喱脆皮炸鸡配方/食品研发文献检索报告.md` 和 `projects/咖喱脆皮炸鸡配方/文献库/索引.md`
