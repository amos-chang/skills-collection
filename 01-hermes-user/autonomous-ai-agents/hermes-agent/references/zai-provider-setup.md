# Zhipu AI (ZAI / GLM) Provider Setup

## Quick Reference

| Item | Value |
|------|-------|
| Hermes provider name | `zai` |
| Env var | `ZAI_API_KEY` |
| Standard base URL | `https://open.bigmodel.cn/api/paas/v4/` |
| Chat completions | `https://open.bigmodel.cn/api/paas/v4/chat/completions` |
| Coding plan base URL | `https://open.bigmodel.cn/api/coding/paas/v4/` |
| API key format | `{id}.{secret}` (e.g., `728d8ffd...9Cxa4V6`) |
| Model list endpoint | `GET https://open.bigmodel.cn/api/paas/v4/models` |

## Current Free / Flash Models (verified 2026-06-22)

| Display name | API model name | Type | Context |
|-------------|---------------|------|---------|
| GLM-4.7-Flash | `glm-4.7-flash` | Text | 200K |
| GLM-4.6V-Flash | `glm-4.6v-flash` | Vision + Text | Best for image understanding |
| GLM-4.1V-Thinking-Flash | `glm-4.1v-thinking-flash` | Vision + Reasoning | 64K, built-in chain-of-thought (`` tags) |

> **Note:** The `glm-4-flash` and `glm-4v-flash` model names (without version numbers) also exist but are older aliases. The versioned names (`glm-4.7-flash`, etc.) are the current recommended ones.

## Config YAML Structure

```yaml
providers:
  zai:
    models:
      - glm-4.7-flash
      - glm-4.6v-flash
      - glm-4.1v-thinking-flash

model_catalog:
  enabled: true
  providers:
    deepseek: {}
    dashscope: {}
    zai: {}
```

## Discovering Available Models

Zhipu provides a model list API. Call it to see all models available to your API key:

```bash
curl https://open.bigmodel.cn/api/paas/v4/models \
  -H "Authorization: Bearer YOUR_API_KEY"
```

Returns: `{"object":"list","data":[{"id":"glm-4.5","object":"model",...}, ...]}`

> Caveat: This endpoint only lists main models, **not** all aliases like `glm-4.7-flash` (which exist and work despite not appearing in the list). Always test the model with a small API call to confirm.

## Testing a Model

```python
import urllib.request, json

url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
payload = json.dumps({
    "model": "glm-4.7-flash",
    "messages": [{"role": "user", "content": "ping"}],
    "max_tokens": 10
}).encode()

req = urllib.request.Request(url, data=payload, headers={
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
})
resp = urllib.request.urlopen(req, timeout=15)
result = json.loads(resp.read())
print(result['choices'][0]['message']['content'])
```

## Coding Plan Endpoint

If the user has purchased Zhipu's "GLM 编码套餐 (Coding Plan)", the base URL changes:

```
https://open.bigmodel.cn/api/coding/paas/v4/
```

Session-level model switch still works (`/model`), only the URL differs. Detect by asking the user or trying both URLs.

## The `thinking` Parameter (Deep Thinking Mode)

Zhipu models support a `thinking` parameter in the request body to control chain-of-thought reasoning. **This is NOT a standard OpenAI parameter** and must be sent as extra_body when Hermes routes requests.

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `thinking.type` | enum | `enabled` (default), `disabled` | Enable/disable thinking |
| `thinking.clear_thinking` | bool | `true` (default), `false` | Clear reasoning from previous turns |
| `reasoning_effort` | enum | `max`, `xhigh`, `high`, `medium`, `low` | Control reasoning depth (GLM-5.2+ only) |

**Example request with thinking enabled:**
```json
{
  "model": "glm-4.7-flash",
  "messages": [{"role": "user", "content": "Explain quantum computing"}],
  "thinking": {"type": "enabled"},
  "max_tokens": 4096
}
```

**When thinking is enabled** (and the model supports it), the response includes a `reasoning_content` field inside `message`:
```json
{
  "choices": [{
    "message": {
      "content": "Final answer here...",
      "reasoning_content": "Let me reason step by step..."
    }
  }]
}
```

**Model-specific behavior:**
- `glm-4.1v-thinking-flash`: Thinking is **always on by default** (built-in). Output comes as `` tags embedded in `content`, not as `reasoning_content`.
- `glm-4.7-flash` / `glm-4.6v-flash`: Need explicit `thinking: {type: "enabled"}` to get `reasoning_content`. Without it, response is direct.
- `glm-4.6v-flash` (tested 2026-06-22): Returns `reasoning_content` in the API response even without explicit thinking parameter, suggesting vision models may auto-enable some level of reasoning.

**In Hermes**, the `thinking` parameter must be configured via `extra_body` in the model config or the provider's request headers. The standard `/model` switch alone will NOT send it.

## Pitfalls

- **API key format:** Zhipu keys look like `id.secret` — the dot is part of the key, not a separator. Pass the whole string as the Bearer token.
- **Model list incomplete:** The `/v4/models` endpoint may not list all valid model IDs (e.g., `glm-4.7-flash` works but doesn't appear in the list). Always test unknown model names directly.
- **Rate limits:** Zhipu's free tier has aggressive rate limiting. On burst requests you'll get "您的账户已达到速率限制". Back off and retry.
- **Thinking models:** The `glm-4.1v-thinking-flash` model outputs reasoning in `\u003cthink\u003e...\u003c/think\u003e` XML tags in the content field (not in a separate `reasoning_content` field like DeepSeek).
