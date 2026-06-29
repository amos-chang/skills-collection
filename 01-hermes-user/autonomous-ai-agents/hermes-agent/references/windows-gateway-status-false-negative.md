# Gateway Status False Negative on Chinese-Username Windows

## Reproduction Case (2026-06-09)

**Environment:** Windows 10, username contains Chinese characters (张越然), MSYS2 git-bash terminal.

**Symptom:** Gateway IS running and processing messages, but `hermes gateway status` says "✗ Gateway is not running" and `hermes gateway stop` says "✗ No gateway running for this profile."

## Evidence That the Gateway IS Running

1. **Gateway log shows successful connection:**
   ```
   19:07:54  Connecting to feishu...
   19:07:55  [Feishu] Connected in websocket mode (feishu)
   19:07:55  ✓ feishu connected
   19:07:55  Gateway running with 1 platform(s)
   ```

2. **Real-time message processing visible in log:**
   ```
   19:08:35  Received raw message type=text (user message)
   19:08:38  inbound message: platform=feishu ... msg='又你妈扯淡，我不信。'
   19:10:34  response ready: ... time=116.3s api_calls=3 response=600 chars
   ```

3. **User can send and receive messages through Feishu** — the conversation is happening in real-time through the gateway.

4. **Lock file exists** at `~/.hermes/gateway.lock` with PID from the `--replace` gateway start.

## Root Cause

The `hermes gateway status` CLI reads `~/.hermes/gateway.lock` to determine the running process PID. On Chinese-username Windows:

- The lock file contains a PID (e.g., 17764)
- The status check resolves this against running processes
- Due to MSYS2 path encoding issues with the Chinese username in `$HOME`, the PID comparison/lookup fails, returning "not running"

Meanwhile, the actual gateway process (potentially under a different PID, e.g., 16436) continues running because the gateway itself doesn't rely on the lock file for its runtime — the lock file is only used for inter-instance coordination and CLI status checks.

## How to Actually Verify

```bash
# Check gateway log for connection status (RELIABLE)
grep -E "(✓ feishu connected|Gateway running with)" ~/.hermes/logs/gateway.log

# Check process directly (RELIABLE)
tasklist /FI "IMAGENAME eq python.exe" /FO LIST
# Look for python.exe with ~150MB+ memory usage

# Send a test message through the platform (DEFINITIVE)
# If you get a response, the gateway is alive.
```

## Fixed By

This is a cosmetic issue only — the gateway works correctly. The Windows Chinese username `$HOME` resolution is handled by Hermes's `get_subprocess_home()` mechanism (redirects bash subprocess HOME to `~/.hermes/home/`), but `hermes gateway status` apparently doesn't use the same path resolution path for reading the lock file.
