# WSL2 Terminal Snap/CWD Fix — Full Diagnosis & Fix (2026-06-19)

## Symptom

Every terminal/read_file tool call produces:
```
/bin/bash: line 5: C:/Users/Amos/.hermes/cache/terminal/hermes-snap-<hash>.sh: No such file or directory
/bin/bash: line 6: C:/Users/Amos/.hermes/cache/terminal/hermes-cwd-<hash>.txt: No such file or directory
```

Each error adds 2-3s latency. Cumulative delays across turns freeze the CLI — user cannot type, must force-close.

## Root Cause

Hermes on Windows (`_IS_WINDOWS=True`) generates `C:/Users/...` paths in `get_temp_dir()`. But `_find_bash()` on this system returns `C:\Windows\System32\bash.exe` (WSL launcher), which delegates to WSL2's `/usr/bin/bash`. WSL2's bash cannot `source C:/Users/...` paths during init — `C:/` is not a valid Linux path.

### Code Path

1. `tools/environments/local.py:16` → `_IS_WINDOWS = platform.system() == "Windows"` → True
2. `tools/environments/local.py:396-408` → `get_temp_dir()` returns `C:/Users/Amos/.hermes/cache/terminal`
3. `tools/environments/base.py:318-319` → `_snapshot_path = f"{temp_dir}/hermes-snap-{session_id}.sh"`
4. `tools/environments/base.py:370-371,426-427` → `shlex.quote()` wraps paths but doesn't fix format
5. `tools/environments/base.py:453` → `source C:/Users/.../hermes-snap-xxx.sh >/dev/null 2>&1 || true` → fails in WSL2

## Try-And-Fail History

| Attempt | Result |
|---------|--------|
| `rm -rf cache/terminal/` | Stale paths baked into running process, no effect |
| Create stub files at `/mnt/c/...` | `source C:/...` fails even if files exist at mapped path |
| `persistent_shell: false` | No effect on this issue |
| `/reset` | Temporary relief, but C:/ path format re-emerges immediately |

## The Fix

Modify `get_temp_dir()` in `tools/environments/local.py`. When bash is the WSL launcher (`System32\bash.exe` or `WindowsApps\bash.exe`), convert `C:/Users/...` to `/mnt/c/Users/...`.

### Detection Logic

`_find_bash()` on Windows with WSL2 returns paths like:
- `C:\Windows\System32\bash.exe` (primary WSL launcher)
- `C:\Users\Amos\AppData\Local\Microsoft\WindowsApps\bash.exe` (App alias)

Both end in `.exe`, so a naive "not .exe" check is **dead code** on Windows. Correct detection uses path-content matching:

```python
"\\windows\\system32\\bash.exe" in _bash_lower
"\\microsoft\\windowsapps\\bash.exe" in _bash_lower
```

### Path Conversion

```python
import re
path = "C:/Users/Amos/.hermes/cache/terminal"
path = re.sub(r'^([A-Za-z]):/', lambda m: f'/mnt/{m.group(1).lower()}/', path)
# → "/mnt/c/Users/Amos/.hermes/cache/terminal"
```

Verified working: `source /mnt/c/Users/Amos/.hermes/cache/terminal/hermes-snap-xxx.sh` succeeds in WSL2 bash.

### Applied Code

File: `C:\Users\Amos\AppData\Local\hermes\hermes-agent\tools\environments\local.py`

```python
# Before the return in _IS_WINDOWS branch of get_temp_dir():
path = str(cache_dir).replace("\\\\", "/")
_bash = _find_bash()
_bash_lower = _bash.lower() if _bash else ""
if "\\\\windows\\\\system32\\\\bash.exe" in _bash_lower or "\\\\microsoft\\\\windowsapps\\\\bash.exe" in _bash_lower:
    path = re.sub(r'^([A-Za-z]):/', lambda m: f'/mnt/{m.group(1).lower()}/', path)
return path
```

## PITFALL: Editing Hermes Source via `patch` Tool

The `patch` tool can corrupt files when writing to WSL2-mounted `C:\` paths because of CRLF vs LF mismatch. **Always use `execute_code` (Python on Windows host)** instead:

```python
# DO:
import re
filepath = r"C:\Users\Amos\AppData\Local\hermes\hermes-agent\tools\environments\local.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace(old_text, new_text)
with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

# Verify:
import py_compile
py_compile.compile(filepath, doraise=True)
```

## Dual-Agent Verification

Agent B caught a critical flaw in the initial fix proposal:
- **Proposed (flawed):** `if not _bash.lower().endswith(".exe")` → dead code on Windows
- **Actual fix:** Path-content matching for `System32\bash.exe`

Lesson: Always verify source-level fixes with a secondary agent, especially when the fix involves platform-specific path handling.
