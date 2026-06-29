# Gateway Crash Diagnostics

When the Hermes gateway "doesn't start" — it may start, connect, then crash silently after processing one message. This reference captures the systematic diagnostic path.

## Symptoms

- `hermes gateway status` says "not running" or the gateway loop dies silently
- Log files show a clean startup + connection, then abrupt silence (no cron ticker, no kanban dispatcher entries)
- Gateway appears to start, process one message, then exit without recording a clean shutdown

## Diagnostic Procedure

### 1. Check the gateway connection log

```bash
grep -E "(✓ feishu connected|Gateway running with|Starting Hermes Gateway)" ~/.hermes/logs/gateway.log
```

If you see a successful connection line, the gateway can connect. The problem is post-connection.

### 2. Check multiple log files in sequence

The gateway writes to several files; each tells part of the story:

| File | What it shows |
|------|--------------|
| `~/.hermes/logs/gateway.log` | Main gateway log — startup, connection, message processing, cron ticker |
| `~/.hermes/logs/agent.log` | Agent session processing — API calls, tool errors per session |
| `~/.hermes/logs/errors.log` | Error-level and warning entries across all components |
| `~/.hermes/logs/gateway-stdio.log` | Raw stdout/stderr from the gateway process (tracebacks, unhandled exceptions) |
| `~/.hermes/logs/gateway-exit-diag.log` | Startup/exit lifecycle events (JSON lines) — shows if the process exited cleanly |

### 3. Check for silent crash patterns

A silent crash means **no exit entry** in `gateway-exit-diag.log`. Look for:

- **gateway.log tail**: If the last entries are "kanban dispatcher: embedded in gateway" or "Cron ticker started" with no subsequent ticker entries (every 60s), the process died.
- **agent.log**: If a session completed processing shortly before the log goes silent, the crash likely happened during session finalization or cleanup.
- **errors.log**: Check for repeated warnings (tirith, cwd mismatch) — these are usually non-fatal but can indicate resource pressure.

### 4. Confirm with file timestamps

```bash
stat --format='%y %n' ~/.hermes/logs/gateway.log ~/.hermes/logs/agent.log ~/.hermes/logs/errors.log
```

If the modification times are more than a few minutes old (and the process should be running), the gateway is dead.

### 5. Check lock and state file staleness

```bash
cat ~/.hermes/gateway.lock
cat ~/.hermes/gateway_state.json
```

On Windows with Chinese-username home directories, these files can become stale — the PID in the lock file may not match any running process (known false-negative issue). The file timestamps tell you whether the state was updated during the current session's startup.

### 6. Confirm by attempted message

Send a test message through Feishu. If no response comes back, the gateway is genuinely down (not just the false-negative status bug).

## Known Causes

- **Session save crash**: Processing completes successfully but saving the session state throws an unhandled exception.
- **Kanban dispatcher crash**: If embedded kanban dispatcher fails on startup (e.g., missing database), it can take down the main loop.
- **Cron ticker failure**: A malformed cron job can crash the ticker thread.
- **OOM**: Large sessions (50+ turns) combined with memory pressure.
- **tirith binary missing**: Spam of `tirith spawn failed: [WinError 2]` is annoying but non-fatal (config: `tirith_enabled: false` to silence).

## After Diagnosis

Once you confirm the gateway is genuinely down:

1. `hermes gateway restart` — handles lock file cleanup
2. If restart fails with "lock held", manually check and remove stale `~/.hermes/gateway.lock`
3. Check `~/.hermes/logs/gateway.log` after restart to confirm clean startup
4. Send a test message to verify two-way communication
