# Env Bridge False Positive: "mapping values are not allowed here"

## Symptom

Hermes starts with a warning:
```
Warning: Failed to load config: mapping values are not allowed here
  in "C:\Users\Amos\.hermes\config.yaml", line 435, column 18
Warning: config.yaml → env bridge failed: ScannerError: mapping values are not allowed here
  in "C:\Users\Amos\.hermes\config.yaml", line 435, column 18
Gateway will fall back to .env values, which may not match your current config.yaml.
```

## Reality: the config.yaml may be perfectly valid

This error can appear on startup even when config.yaml is 100% valid YAML. In one real case:
- `ruamel.yaml` (safe mode) → parses OK
- `PyYAML safe_load` → parses OK
- `hermes doctor` → "Config version up to date (v23)"
- `hermes config check` → passes
- All 60+ YAML keys load correctly

## Root Cause

Two distinct mechanisms cause this error:

### 1. False positive (env bridge line-counting bug)

The "env bridge" is a separate Hermes component (`gateway/config.py` function `load_gateway_config()`) that reads config.yaml and maps certain values to environment variables. It uses a different code path than the main config parser, and it appears to have a line-counting mismatch with CRLF (`\r\n`) line endings on Windows.

The error is caught by a broad `except Exception as e:` at line 1052 of `gateway/config.py`:
```python
    except Exception as e:
        logger.warning(
            "Failed to process config.yaml — falling back to .env / gateway.json values. "
            "Check %s for syntax errors. Error: %s",
            _home / "config.yaml",
            e,
        )
```

The error propagates up as "Warning: config.yaml → env bridge failed" and appears in both:
- Gateway log: `WARNING gateway.config: Failed to process config.yaml`
- CLI startup banner: `Warning: Failed to load config: mapping values are not allowed here`

In one case:
- Line 435 in the file was **empty** (`b'\r'` — just the CR from a CRLF pair)
- Column 18 doesn't even exist on an empty line
- Yet the env bridge reported a ScannerError at that position

The main config parser (ruamel.yaml / PyYAML) handles CRLF fine. The env bridge apparently does not.

### 2. Real corruption (trailing YAML content)

If the config.yaml actually HAS corrupt trailing lines (added by a model switch, `hermes config set`, or other process that writes to the file), the env bridge will also fail — and in this case the error is legitimate.

The user's fix: delete the last 2 lines of config.yaml. This resolves the ScannerError.

## Diagnostic Protocol (when you see this warning)

```python
# 1. Quick sanity check: run hermes doctor
# If hermes doctor shows "Config version up to date", the config IS valid.

# 2. Check the supposedly-broken line
with open(r'C:\Users\Amos\.hermes\config.yaml', 'rb') as f:
    content = f.read()
lines = content.split(b'\n')
# Error says line 435 → index 434
print(repr(lines[434]))  # Likely just b'\r' or b'' — empty line

# 3. Verify with both YAML parsers
import yaml
from ruamel.yaml import YAML
data1 = yaml.safe_load(content)         # PyYAML
yaml2 = YAML(typ='safe')
data2 = yaml2.load(content.decode())    # ruamel.yaml
# Both should succeed

# 4. Diff against last backup
# Check ~/.hermes/ for config.yaml.bak* files and compare

# 5. Trace the error to source code
# The env bridge is at: hermes-agent/gateway/config.py function load_gateway_config()
# grep for "Failed to process config" to find the exact line
```

## When to panic vs ignore

| Signal | Action |
|--------|--------|
| `hermes doctor` passes, config check passes | **Ignore the warning.** It's an env bridge false positive. The gateway falls back to .env values, which is fine if your .env is configured correctly. |
| `hermes doctor` fails on config | Config IS corrupted. Use config-corruption-recovery.md. |
| File has line-number prefixes (` 236\|  key: value`) | Line-number corruption from read_file. Use config-corruption-recovery.md. |
| Model switching still works | Env bridge false positives don't affect model switching or session operation. |

## Diagnostic Pitfall: "Already fixed?" trap

When the user reports a config problem:
1. **Ask first: "Did you already fix something before this?"**
2. If yes, you're analyzing the POST-FIX state — don't claim the error doesn't exist
3. Check gateway logs for the original error timestamp vs file modification time

Real case (2026-06-18): User deleted the last 2 lines of config.yaml to fix the ScannerError. Then the assistant analyzed the clean file and claimed the error was a false positive. It wasn't — it was a real corruption that was already resolved.

## Real Case Transcript

Date: 2026-06-18
Model: deepseek-v4-flash
Platform: Windows 10, CRLF line endings
Config: 9910 bytes, 435 lines (after fix: 9909 bytes, 434 lines)
Gateway error history: seen 3 times since 2026-06-10

### Timeline
1. Old gateway ran fine for days
2. Gateway re-read config at 02:32:32 → ScannerError at line 435, column 18
3. Something modified config.yaml at 02:34:48 (persistent_shell: true→false, +2 trailing lines)
4. User deleted trailing lines at ~02:34:50
5. Gateway restarted at 02:35:23 → no error (config now clean)
6. Session started at 02:36:19 with the warning banner (from the error during step 2's gateway)

### Code Location
- File: `hermes-agent/gateway/config.py`
- Function: `load_gateway_config()` (lines 640-1060)
- Error handler: `except Exception as e:` at line 1052
- CLI echo: `hermes_cli/config.py` line 4057: `print(f"Warning: Failed to load config: {e}")`

### Diff from last backup (2026-06-17)
- `terminal.persistent_shell: true` → `false`
- One trailing blank line added (potentially from the same corruption event)

## Persistent History (gateway.log)

```
2026-06-10 18:35:36  WARNING gateway.config: Failed to process config.yaml
2026-06-10 22:12:15  WARNING gateway.config: Failed to process config.yaml
2026-06-16 02:48:03  WARNING gateway.config: Failed to process config.yaml
2026-06-18 02:32:32  WARNING gateway.config: Failed to process config.yaml (final occurrence)
```

The warning appeared intermittently for over a week and was always resolved by the same mechanism (gateway falling back to .env values). It was only noticed on June 18 because the model switch triggered a visible banner.
