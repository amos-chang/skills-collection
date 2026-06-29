# Embedding Providers for Chinese Users

当你在国内（受限网络、中文内容为主）配置 gbrain embedding 时，这些方案值得优先考虑。

## TL;DR 推荐

| 场景 | 推荐 | 费用 | 网络要求 |
|------|------|------|----------|
| 零成本，完全离线 | **Ollama + nomic-embed-text** 本地跑 | $0 | 只需下载一次模型 |
| 国产 API，中文最好 | **DashScope（阿里通义）** | 按量计费 | 国内直连 |
| 国产 API 备选 | **Zhipu（智谱）** | 按量计费 | 国内直连 |
| 最便宜的海外方案 | **OpenRouter + text-embedding-3-small** | $0.02/M tokens | 需要翻墙注册 |

## 各方案详解

### 1. Ollama（本地免费）← 推荐

- **费用**: 完全免费，本地运行
- **模型**: `nomic-embed-text`（768d，推荐）、`mxbai-embed-large`（1024d）、`all-minilm`（384d）
- **配置**:
  ```bash
  # 装 Ollama → 拉模型
  ollama pull nomic-embed-text
  # gbrain 初始化时指定
  gbrain init --pglite --embedding-model ollama:nomic-embed-text
  ```
- **优点**: 不联网也能用，没有 API 费用，隐私性好
- **缺点**: 第一次需要下载模型（~200MB，需联网），本地跑需要一点 CPU/RAM
- **验证**: `gbrain providers test --model ollama:nomic-embed-text`

### 2. DashScope（阿里通义）← 国产首选

- **费用**: 按量计费，价格低廉
- **模型**: `text-embedding-v3`（当前版本，Matryoshka 64-1024 维）
- **环境变量**: `DASHSCOPE_API_KEY`
- **国际端点**: `dashscope-intl.aliyuncs.com`（默认）
- **国内端点**: 通过 `provider_base_urls.dashscope` 覆盖
- **对中文优势**: gbrain 文档专门提到 CJK-dominant content tokenizes denser than OpenAI tiktoken，DashScope 的 `chars_per_token: 2` 配置让中文批次预留更多空间
- **优点**: 国内网络直连，中文效果好，阿里云生态方便

### 3. Zhipu（智谱 BigModel）

- **费用**: 按量计费
- **模型**: `embedding-3`（当前版本，Matryoshka 256-2048 维）、`embedding-2`
- **环境变量**: `ZHIPUAI_API_KEY`
- **默认维度**: 1024（HNSW 兼容）
- **注意**: 2048 维超过 pgvector HNSW 上限 2000，会回退到 exact scan（慢但正确）

### 4. OpenRouter（最便宜的海外方案）

- **费用**: `text-embedding-3-small` 仅 $0.02/百万 tokens（比 OpenAI 直连便宜 6 倍）
- **配置**: 设置 `OPENROUTER_API_KEY`，一行 key 通吃多个模型
- **嵌入模型**: `openai/text-embedding-3-small`（1536d 默认，可 Matryoshka 缩到 512/768/1024）
- **额外模型**: `text-embedding-3-large`、`google/gemini-embedding-2-preview`、`qwen/qwen3-embedding-8b`、`bge-m3`
- **缺点**: 注册充值需要翻墙

### 5. Google Gemini（超便宜）

- **费用**: $0.025/百万 tokens
- **模型**: `gemini-embedding-001`（768d 默认，Matryoshka 最高 3072）
- **环境变量**: `GOOGLE_GENERATIVE_AI_API_KEY`（AI Studio 公共 API key）
- **缺点**: Google 在国内可能需要特殊网络

## 完整 provider 列表

gbrain 内置 16 个 embedding provider，运行 `gbrain providers list` 查看完整列表：

| Provider | env vars | 默认维度 | 费用 ($/M tokens) | 本地? |
|----------|----------|----------|-------------------|-------|
| `openai` | `OPENAI_API_KEY` | 1536 | 0.13 | 否 |
| `zeroentropyai` | `ZEROENTROPY_API_KEY` | 2560 (Matryoshka) | 0.05 | 否 |
| `voyage` | `VOYAGE_API_KEY` | 1024 | 0.18 | 否 |
| `openrouter` | `OPENROUTER_API_KEY` | 1536 | 0.02 | 否 |
| `google` | `GOOGLE_GENERATIVE_AI_API_KEY` | 768 | 0.025 | 否 |
| `dashscope` | `DASHSCOPE_API_KEY` | 1024 | 按量 | 否 |
| `zhipu` | `ZHIPUAI_API_KEY` | 1024 | 按量 | 否 |
| `ollama` | (无) | 768 | 0 | ✅ 是 |
| `llama-server` | (无) | 用户自定 | 0 | ✅ 是 |
| `minimax` | `MINIMAX_API_KEY` | 1536 | 0.07 | 否 |

## 当前不花钱的策略

如果用户明确说省钱/不要花钱（常见于本技能用途）：

```bash
# 跳过 embedding，只做关键词搜索
gbrain init --pglite --no-embedding

# 搜索模式选最省钱的
gbrain config set search.mode conservative
```

以后想加 embedding 时，重新初始化：
```bash
gbrain reinit-pglite --embedding-model dashscope:text-embedding-v3 --embedding-dimensions 1024
```
或者用本地方案：
```bash
gbrain reinit-pglite --embedding-model ollama:nomic-embed-text --embedding-dimensions 768
```

## 切换 provider

```bash
# 更换已有 brain 的 embedding（PGLite）
gbrain reinit-pglite --embedding-model <provider>:<model> --embedding-dimensions <N>

# 查看当前配置的 provider
gbrain doctor --json | python -c "import sys,json; d=json.load(sys.stdin); print(d.get('embedding_provider','N/A'))"
```
