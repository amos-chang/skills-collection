# Gateway Silent Crash Diagnosis Walkthrough

## Symptom

User reports: "The gateway won't start / Feishu won't start."

But investigation reveals the gateway **does** start and **does** connect to the platform — it processes exactly one message, then crashes silently without a traceback. From the user's perspective, it looks like it's not working because there's never a response.

## Diagnostic Signal Checklist

### 1. Gateway log shows clean startup + connection

```
2026-06-10 13:14:08,951 INFO gateway.run: Starting Hermes Gateway...
2026-06-10 13:14:27,758 INFO gateway.run: Connecting to feishu...
2026-06-10 13:14:29,156 INFO gateway.platforms.feishu: [Feishu] Connected in websocket mode (feishu)
2026-06-10 13:14:29,170 INFO gateway.run: ✓ feishu connected
2026-06-10 13:14:29,181 INFO gateway.run: Gateway running with 1 platform(s)
```

**Conclusion:** Platform connection is fine. Not a DNS/firewall/auth issue.

### 2. Process ONE message, then silence

```
2026-06-10 13:15:23,168 ... Received raw message ...
2026-06-10 13:15:23,169 ... Inbound dm message received: ...
2026-06-10 13:15:25,587 ... Flushing text batch ...
2026-06-10 13:15:27,140 ... inbound message: ... msg='？'
```

Then agent.log shows the API call completes:

```
2026-06-10 13:15:44,216 ... API call #22: ... latency=9.6s ...
```

But **no** `response ready` or `Sending response` log entry follows in gateway.log.
After this, **zero** log activity — no cron ticker (should fire every 60s), no kanban dispatcher tick.

### 3. Check log staleness

```bash
stat --format='%y %n' ~/.hermes/logs/gateway.log ~/.hermes/logs/agent.log
```

If both files show a last-modified time >2 minutes ago and you've sent a test message that got no response, the gateway is dead.

### 4. Check gateway-exit-diag.log

```bash
cat ~/.hermes/logs/gateway-exit-diag.log
```

- If the last entry is `gateway.start` with no `asyncio.run.returned` or `gateway.exit_nonzero` entry after it → the crash was severe (SIGKILL, unhandled native exception, or process was killed externally).
- If you see `asyncio.run.returned` with `"success": false` → the gateway crashed with a Python exception that was caught but not properly logged.

### 5. Check stale lock file

```bash
cat ~/.hermes/gateway.lock
```

Compare the PID in the lock file against the last `gateway.start` entry in gateway-exit-diag.log. If they differ, the lock file is stale — the process that held it died, but a newer process started and also died without cleaning up.

### 6. False-negative risk

Even when the gateway IS alive, `hermes gateway status` may falsely report "not running" on Chinese-username Windows (known MSYS2 path encoding issue). See `windows-gateway-status-false-negative.md` for the full reproduction. Always verify via log file timestamps and heartbeat signals, not just the status command.

## Common Non-Fatal Warnings (Ignore These)

| Warning | Significance |
|---------|-------------|
| `tirith spawn failed: [WinError 2] 系统找不到指定的文件` | Tirith security binary not found. Harmless — warning only, doesn't crash. |
| `LocalEnvironment cwd '/mnt/c/...' is missing on disk` | Container/WSL path mismatch. Harmless — tool falls back to `/`. |
| `Tool memory returned error: exceeds limit` | Memory tool hit 2,200 char limit. Session-level issue, not gateway-level. |

These warnings appear hundreds of times in the error log but are **not** the cause of the crash.

## Resolution

```bash
# Force restart (handles stale lock)
hermes gateway stop     # may fail with "not running" — ignore
hermes gateway start

# Or start foreground to see crash live:
hermes gateway stop && hermes gateway run
```

If the crash reproduces reliably on the first incoming message, run foreground and watch the output. The unsaved crash traceback will appear in the terminal.
