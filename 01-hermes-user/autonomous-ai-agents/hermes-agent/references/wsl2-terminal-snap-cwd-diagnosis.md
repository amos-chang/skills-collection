# WSL2 Terminal Snap/CWD Path Mismatch

### Escalated Corruption: Bash/Service/E_UNEXPECTED (2026-06-20 discovery)

When the snap/cwd cache corruption reaches a critical threshold, terminal() calls return **binary garbage** instead of command output — literal `Bash/Service/E_UNEXPECTED` interspersed with control characters and corrupted bytes. All terminal() calls are dead, even `echo test`. This is the same snap/cwd root cause — not a different issue — just the terminal's internal state has degraded to total unusability.

**Key diagnostic:** if ANY terminal output contains `E_UNEXPECTED` or binary garbage, the snap/cwd cache has escalated. `/reset` + new session is the only fix.

**Bypass workaround:** `execute_code` using `from hermes_tools import terminal` can still run terminal commands when the main `terminal()` tool is corrupted — tested and confirmed for SSH operations. This is because execute_code spawns a separate Python process with its own bash context, untainted by the main session's stale cache references.

### Symptom

Every `terminal()` call emits:
```
/bin/bash: line 5: C:/Users/Amos/.hermes/cache/terminal/hermes-snap-<hash>.sh: No such file or directory
/bin/bash: line 6: C:/Users/Amos/.hermes/cache/terminal/hermes-cwd-<hash>.txt: No such file or directory
```

**Critical symptom (escalated 2026-06-19):** After many turns, cumulative delays cause the CLI to completely freeze — user cannot type, has to force-close the terminal. This is NOT "harmless stderr noise"; it's a real UX blocker.

## Root Cause (Confirmed 2026-06-17)

Two mismatched assumptions:

1. **`get_temp_dir()`** (`tools/environments/local.py` L396-409) checks `_IS_WINDOWS = True` and returns `C:/Users/Amos/.hermes/cache/terminal` (Windows-style forward-slash path).

2. **`_run_bash()`** (`local.py` L425) spawns `/usr/bin/bash` inside **WSL2**, where `C:/...` paths do NOT resolve during bash initialization — `source C:/...` fails because bash's `source` builtin in WSL2 cannot translate `C:/` to `/mnt/c/`. Regular commands (`cat`, `ls`) can use `C:/` paths, but shell initialization (`source`, `> redirect`) cannot.

The generated bash script in `base.py` `_wrap_command()` (L437-465) does:
```
source C:/Users/.../hermes-snap-xxx.sh >/dev/null 2>&1 || true   # FAILS at shell init
...
export -p > C:/Users/.../hermes-snap-xxx.sh 2>/dev/null || true   # FAILS on redirect
pwd -P > C:/Users/.../hermes-cwd-xxx.txt 2>/dev/null || true      # FAILS on redirect
```

All failures are swallowed by `|| true`, so commands still run. But each ~2s delay compounds across chained calls.

## Verified Dead Ends (DO NOT try)

| Attempt | Result |
|---------|--------|
| `rm -rf /mnt/c/Users/Amos/.hermes/cache/terminal/` | Path is baked into running bash process; deletion doesn't stop injection |
| Create replacement files at `/mnt/c/...` | bash `source` builtin CANNOT resolve `C:/...` during init |
| `persistent_shell: false` in config.yaml | No effect — this setting controls shell reuse, not path format |
| `auto_source_bashrc: false` in config.yaml | No effect |
| `/reset` | **Temporary fix only.** Gives a clean terminal context (no stale file references from previous crashed session). First few tool calls are snappy. But Hermes immediately creates NEW snap/cwd files using the same `C:/...` path format, so the problem recurs within the session. If user has to close twice in one day, this is the pattern. |

## Fix (Not Applied — User Chose Option B)

The fix belongs in `tools/environments/local.py` `get_temp_dir()`: detect WSL2 and convert `C:/...` to `/mnt/c/...`:

```python
if _IS_WINDOWS:
    cache_dir = get_hermes_home() / "cache" / "terminal"
    # WSL2 detection — if we're running bash from WSL2, paths need /mnt/c/ format
    _wsl_path = os.popen('wslpath -u "' + str(cache_dir) + '" 2>/dev/null').read().strip()
    if _wsl_path:
        return _wsl_path
    return str(cache_dir).replace("\\", "/")
```

## Impact

- ~2s extra latency per `terminal()` call
- User notices and gets frustrated with chained calls
- Workaround: use `execute_code()` (Python sandbox on Windows host) for quick queries instead of `terminal()` when user complains about speed
