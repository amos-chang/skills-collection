# Multi-Provider Setup Workflow

## Scenario

User wants to use multiple LLM providers in Hermes — e.g., DeepSeek (default), xAI/Grok, and Anthropic — and switch between them in-session.

## Steps

### 1. Add API keys to `.env`

Path: `~/.hermes/.env` (or `hermes config env-path` to find it)

```env
DEEPSEEK_API_KEY=sk-...
XAI_API_KEY=...
ANTHROPIC_API_KEY=sk-ant-...
```

**Security:** Never ask the user to paste keys into the chat. Tell them the exact line to add to their `.env` file.

### 2. (Optional) List models in `config.yaml`

The `providers` section in `~/.hermes/config.yaml` can explicitly list available models:

```yaml
providers:
  xai:
    models:
      - grok-4-3
  deepseek:
    models:
      - deepseek-chat
      - deepseek-reasoner
      - deepseek-v4-flash
```

This is optional — Hermes auto-discovers models from standard providers. Explicit listing gives you control over which models show up in the picker.

### 3. Switch between models

- **In CLI or gateway (Feishu, Telegram, etc.):** `/model` → interactive picker
- **In terminal:** `hermes model` → interactive picker
- **Set a default in config.yaml:**
  ```yaml
  model:
    default: grok-4-3
    provider: xai
  ```

### 4. Apply changes

- Config changes: need `/reset` (new session)
- `.env` changes: need `hermes gateway restart` (for gateway) or new CLI session

## Model Name Reference

| Provider | Common models | Env var |
|----------|--------------|---------|
| DeepSeek | `deepseek-chat`, `deepseek-reasoner`, `deepseek-v4-flash`, `deepseek-v4-pro` | `DEEPSEEK_API_KEY` |
| xAI/Grok | `grok-4-3`, `grok-3`, `grok-3-mini`, `grok-3-latest` | `XAI_API_KEY` |
| Anthropic | `claude-sonnet-4`, `claude-haiku-3`, `claude-opus-4` | `ANTHROPIC_API_KEY` |
| OpenAI | `gpt-4o`, `gpt-4o-mini`, `o3`, `o4-mini` | `OPENAI_API_KEY` |
| OpenRouter | Any supported model | `OPENROUTER_API_KEY` |
| Alibaba / DashScope | `qwen3.5-omni-flash`, `qwen3-omni-flash`, `qwen-plus`, `qwen-max` | `DASHSCOPE_API_KEY` |
| Zhipu AI / ZAI | `glm-4.7-flash`, `glm-4.6v-flash`, `glm-4.1v-thinking-flash` | `ZAI_API_KEY` |

## Removing Providers

When a user wants to **delete** a provider, check ALL of these places — not just the `providers:` block:

1. **`.env`** — remove the `*_API_KEY` line (e.g., `XAI_API_KEY=...`)
2. **`config.yaml` `providers:` block** — remove the provider's model list entry
3. **`config.yaml` `openrouter:` block** (if removing openrouter) — lines like `response_cache`, `response_cache_ttl`, `min_coding_score`
4. **`config.yaml` `tts:` block** (if removing xai) — the `xai:` TTS voice config nested under `tts:`
5. **Memory** — update any memory entries listing the provider as configured

**Common pitfall**: The string `providers: {}` can appear in MULTIPLE places in config.yaml — once at the top level (where explicit provider model lists go) and once nested under `model_catalog:` (an unrelated section). Naive string replacement will corrupt the `model_catalog` section. Always verify after editing that only the intended block was changed.

**Safer editing on Windows**: When `read_file` returns garbled output for `config.yaml` (a known issue on some Windows setups), use `execute_code` with Python's `open()` to read and write the file reliably:
```python
path = os.path.expanduser("~/.hermes/config.yaml")
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()
# ... modify content ...
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
```

## Troubleshooting

**`/model` doesn't show the provider:** the API key might be missing or misconfigured. Check `.env` and run `hermes doctor --fix`.

**Model call fails after switching:** the key may be invalid or the model name may be wrong. Double-check the model name against the provider's docs.

**Config changes not reflected:** you're likely still in the same session. Type `/reset` to start a new session with the updated config.
