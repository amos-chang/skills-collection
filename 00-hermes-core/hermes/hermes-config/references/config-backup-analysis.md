# Config Backup Audit — 2026-06-24 Session

## Backup timeline

| Backup file | Date | Default model | base_url | persistent_shell | memory_char_limit |
|---|---|---|---|---|---|
| bak-20260610-215634 | Jun 10 | deepseek-v4-flash | https://api.deepseek.com | true | 2200 |
| bak.20260610_220523 | Jun 10 | deepseek-v4-flash | https://api.deepseek.com | true | 2200 |
| bak.20260610_221046 | Jun 10 | deepseek-v4-flash | https://api.deepseek.com | true | 2200 |
| bak.20260610_222423 | Jun 10 | deepseek-v4-flash | https://api.deepseek.com | true | 2200 |
| bak.20260614_220515 | Jun 14 | **deepseek-v4-pro** | removed | true | 2200 |
| bak.20260617_003437 | Jun 17 | deepseek-v4-pro | removed | true | 2200 |
| bak.20260618_031909 | Jun 18 | deepseek-v4-pro | removed | **false** | 2200 |
| bak.zai.20260622_033012 | Jun 22 | deepseek-v4-pro | removed | true | 2200 |
| **CURRENT (after edit)** | Jun 24 | **deepseek-v4-flash** | removed | true | **8000** |

## Key observations

1. **base_url was removed deliberately** — It existed in all 4 Jun 10 backups, gone from Jun 14 onward. Not an accident. DeepSeek provider has a default endpoint so it's unnecessary.
2. **persistent_shell anomaly** — Was `false` only in bak.20260618_031909. All other versions are `true`. Current is `true` (correct).
3. **model switch point** — Jun 14 is when user switched from Flash to Pro. Jun 24 is when user switched back to Flash.
4. **New sections added by Hermes upgrades**: openrouter, mcp_servers, session_reset, xai TTS, model_catalog.providers — all additions, not conflicts.

## User config iron rules

- Always backup before modifying config.yaml
- Use dual-agent (delegate_task) for independent review after changes
- Default to deepseek-v4-flash over pro (cost sensitivity)
