# DeepSeek V4 Flash Pricing (Verified 2026-06-26)

Source: https://api-docs.deepseek.com/quick_start/pricing (verified via HTTP fetch)

## Flash Pricing

| Item | Price per 1M tokens |
|------|--------------------|
| Input tokens (cache hit) | $0.0028 |
| Input tokens (cache miss) | $0.14 |
| Output tokens | $0.28 |

## Pro Pricing (for reference)

| Item | Price per 1M tokens |
|------|--------------------|
| Input tokens (cache hit) | ~$0.003625 |
| Input tokens (cache miss) | ~$0.435 |
| Output tokens | ~$0.87 (estimate) |

## Cost Impact of Skill Loading

Based on this pricing, loading skill content into system prompt:

| Scenario | Per request (cache hit) | 200 req/day | Monthly |
|----------|------------------------|-------------|---------|
| guard-rules only (~500 tokens) | $0.000001 | $0.00035 | ~$0.01 |
| guard-rules + loop-workflow (~4500 tokens) | $0.000013 | $0.0031 | ~$0.09 |
| Difference | - | $0.0028 | ~$0.08 |

**Conclusion: Token cost is negligible for DeepSeek Flash.** The concern about loading skills is about context window space, not cost.

## Notes

- DeepSeek uses prompt caching automatically — repeated system prompt content hits the cache rate.
- Cache hit rate is $0.0028/1M which is 50x cheaper than cache miss.
- The first request in a session is cache miss; subsequent requests within the same session/context are cache hits.
