# DeepSeek V4 Flash Pricing (2026)

> Source: https://api-docs.deepseek.com/quick_start/pricing
> Verified: 2026-06-26

## Per-Token Cost

| Item | Price per 1M tokens |
|------|-------------------|
| Input (cache hit) | **$0.0028** |
| Input (cache miss) | **$0.14** |
| Output | **$0.28** |

## What This Means for Skill Loading

### loop-workflow skill (~4,000 tokens extra per request)

| Scenario | Per 200 requests/day | Per month |
|----------|---------------------|-----------|
| Always loaded (1st miss + 199 cache hit) | ~$0.003 | ~$0.09 |
| Loaded only when needed | ~$0.0003 | ~$0.01 |

### guard-rules skill (~500 tokens extra per request)

| Scenario | Per 200 requests/day | Per month |
|----------|---------------------|-----------|
| Always loaded (1st miss + 199 cache hit) | ~$0.0003 | ~$0.01 |

## Key Insight

**Token cost is negligible.** The real concern is context window usage — ~4,000 tokens of skill instructions in every request, even for casual chat, is wasteful not because of money but because of space.

## Prompt Caching Behavior

DeepSeek automatically caches repeated system prompt prefixes. The first request in a session hits cache miss ($0.14/1M). All subsequent requests within the same session that share the same system prompt prefix hit cache ($0.0028/1M). This means the cost of always-loading a skill drops to near-zero after the first turn.

## Reference

- DeepSeek API docs: https://api-docs.deepseek.com/
- Pricing page: https://api-docs.deepseek.com/quick_start/pricing
