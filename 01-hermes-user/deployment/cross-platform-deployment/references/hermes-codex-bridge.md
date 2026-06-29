# Hermes + Codex Bridge (One-Shot Deploy)

## What This Is

A single-entry-point deployment that creates a WSL2 network probe triggered hourly by Windows Task Scheduler, writing `context.json` for Codex to consume. The architecture:

```
Windows Task Scheduler (hourly)
  ↓
C:\Users\Amos\hermes_system\run_hermes.bat
  ↓
wsl bash -c "cd ~/hermes_core && python3 hermes_net.py"
  ↓
WSL2 Python: requests.get() → probe Google + GitHub API
  ↓
Output: ~/hermes_core/context.json
```

## Architecture Rationale

- **Hermes (WSL2)** = network brain (has internet access)
- **Codex (Windows sandbox)** = executor (network-isolated)
- **Windows Task Scheduler** = orchestrator

Codex never gets direct internet — Hermes proxies network state via `context.json`.

## Deployment

### Prerequisites
- WSL2 with Python 3 + `requests` installed
- Windows (for schtasks)
- Nothing else — no config files, no env vars needed

### One-Shot Install

Write the setup script via `terminal` (WSL2 → `/mnt/c/` is the only reliable write path):

```bash
python3 -c "
import os, json, subprocess
from pathlib import Path

BASE = Path('/mnt/c/Users/Amos/hermes_system')
BASE.mkdir(parents=True, exist_ok=True)

# WSL probe script
hermes_net_py = '''\
import requests, json, time
from pathlib import Path

TARGETS = [('https://google.com','google'), ('https://api.github.com','github_api')]
OUTPUT = Path.home() / 'hermes_core' / 'context.json'

def run():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    result = {}; ok = True
    for url, name in TARGETS:
        try:
            r = requests.get(url, timeout=10)
            result[name] = {'status_code': r.status_code, 'ok': r.ok}
        except Exception as e:
            result[name] = {'error': str(e)}; ok = False
    out = {'status': 'OK' if ok else 'FAIL', 'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'detail': result}
    OUTPUT.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(out, indent=2, ensure_ascii=False))

if __name__ == '__main__': run()
'''

(BASE / 'hermes_net.py').write_text(hermes_net_py, encoding='utf-8')

# Copy to WSL home
subprocess.run(['mkdir', '-p', str(Path.home() / 'hermes_core')])
subprocess.run(['cp', str(BASE / 'hermes_net.py'), str(Path.home() / 'hermes_core' / 'hermes_net.py')])

# Init context.json
(BASE / 'context.json').write_text(json.dumps({'status': 'init', 'time': ''}), encoding='utf-8')

# Windows bridge batch
(BASE / 'run_hermes.bat').write_text(
    '@echo off\\r\\nwsl bash -c \"cd ~/hermes_core && python3 hermes_net.py\"\\r\\necho Hermes network probe completed.\\r\\n',
    encoding='utf-8'
)
print('hermes_system ready')
"
```

Then register the scheduled task via `execute_code` (Windows host):

```python
import subprocess
bat_path = r"C:\Users\Amos\hermes_system\run_hermes.bat"
task_name = "HermesCodexSync"
subprocess.run(f'schtasks /Delete /TN "{task_name}" /F', capture_output=True, text=True, timeout=10, shell=True)
subprocess.run(f'schtasks /Create /SC HOURLY /TN "{task_name}" /TR "\\"{bat_path}\\"" /F', capture_output=True, text=True, timeout=15, shell=True)
```

### Verification

```bash
# Manual test run via WSL
cd ~/hermes_core && python3 hermes_net.py

# Trigger scheduled task
schtasks /Run /TN "HermesCodexSync"

# Check output after 10s
cat ~/hermes_core/context.json
```

## Expected Output

```json
{
  "status": "FAIL",
  "time": "2026-06-16 05:15:30",
  "detail": {
    "google": {"error": "Network is unreachable"},
    "github_api": {"status_code": 200, "ok": true}
  }
}
```

Google blocked by GFW is normal — the architecture still works because GitHub API proves WSL2 has internet.

## Files Created

| File | Location | Purpose |
|------|----------|---------|
| `hermes_net.py` | `C:\Users\Amos\hermes_system\` + WSL `~/hermes_core/` | Network probe |
| `run_hermes.bat` | `C:\Users\Amos\hermes_system\` | Windows→WSL bridge |
| `context.json` | `C:\Users\Amos\hermes_system\` + WSL `~/hermes_core/` | State file |
| Scheduled task | `HermesCodexSync` (HOURLY) | Trigger |

## Pitfalls

- **`write_file` to `C:\...` doesn't persist** — always write via `terminal` (WSL2 Python to `/mnt/c/...`)
- **`execute_code` sandbox can't see host files** — use it only for Windows-only commands (schtasks, PowerShell)
- **`terminal` is WSL2 bash** — `wsl` and `schtasks` commands don't work from inside WSL2
- **Google is blocked** — this is normal in China. Add more targets (baidu.com, api.github.com) for better coverage
