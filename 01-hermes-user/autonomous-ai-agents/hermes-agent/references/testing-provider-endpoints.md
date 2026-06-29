# Testing Provider Endpoints Programmatically

When the `terminal` tool is broken (e.g. non-ASCII Windows home directory) but you need to test whether a provider API is working, use `execute_code` (Python) to call the provider directly.

## DeepSeek R1 / Reasoner Test

```python
import os, json, urllib.request

# 1. Load credential pool from auth.json
cred_path = os.path.expanduser("~/.hermes/auth.json")
with open(cred_path) as f:
    cred = json.load(f)

# 2. Find the first usable token (skip masked "***" entries)
api_key = None
for c in cred.get("credential_pool", {}).get("deepseek", []):
    token = c.get("access_token", "")
    if token and token != "***":
        api_key = token
        break

if not api_key:
    print("No usable API key found")
else:
    # 3. Call the R1 endpoint
    payload = json.dumps({
        "model": "deepseek-reasoner",
        "messages": [{"role": "user", "content": "Reply with: 'R1 is working! 🎉'"}],
        "max_tokens": 50
    }).encode()

    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    )

    resp = urllib.request.urlopen(req, timeout=60)
    result = json.loads(resp.read())
    msg = result['choices'][0]['message']
    print(f"Model: {result['model']}")
    if msg.get('reasoning_content'):
        print(f"Reasoning: {msg['reasoning_content'][:300]}")
    print(f"Response: {msg['content']}")
```

## Key Points

- The `access_token` field in `auth.json` is the actual credential (vs `credential`/`source` which may be masked or env-var references)
- DeepSeek's API returns `deepseek-reasoner` under model name `deepseek-v4-flash` in practice
- The `reasoning_content` field contains the chain-of-thought output
- API base is `https://api.deepseek.com/chat/completions` (not `/v1/chat/completions`)
- HTTP 401 = API reachable but no/invalid key provided
- HTTP 200 = full success

## When to Use This

- Terminal tool is broken (non-ASCII path, missing bash, etc.)
- Need to check if a provider endpoint is up without relying on `hermes doctor`
- Testing whether a specific model variant (e.g. deepseek-reasoner/R1 vs deepseek-chat/V3) works
- Debugging credential pool issues (exhausted keys, rate limits)
