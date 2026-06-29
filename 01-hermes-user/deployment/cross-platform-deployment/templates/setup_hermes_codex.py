"""
Hermes + Codex 一步到位安装器
运行: python setup_hermes_codex.py
"""
import os, json, subprocess
from pathlib import Path

BASE = Path.home() / "hermes_system"
WSL_CORE = "~/hermes_core"

def run_cmd(cmd, shell=False):
    if isinstance(cmd, str) and not shell:
        cmd = cmd.split()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=shell)
    return r.returncode, r.stdout.strip(), r.stderr.strip()

def step(n, total, msg):
    print(f"[{n}/{total}] {msg}...")

TOTAL = 5

# 1. Create directory
step(1, TOTAL, "creating directory structure")
BASE.mkdir(parents=True, exist_ok=True)

# 2. Write WSL network probe
step(2, TOTAL, "writing WSL network probe")
hermes_net_py = '''\
"""Hermes network probe — runs in WSL, outputs context.json"""
import requests, json, time
from pathlib import Path

TARGETS = [
    ("https://google.com", "google"),
    ("https://api.github.com", "github_api"),
]
OUTPUT = Path.home() / "hermes_core" / "context.json"

def run():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    result = {}; ok = True
    for url, name in TARGETS:
        try:
            r = requests.get(url, timeout=10)
            result[name] = {"status_code": r.status_code, "ok": r.ok}
        except Exception as e:
            result[name] = {"error": str(e)}; ok = False
    out = {
        "status": "OK" if ok else "FAIL",
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "detail": result,
    }
    OUTPUT.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    run()
'''
(BASE / "hermes_net.py").write_text(hermes_net_py, encoding="utf-8")

# Copy to WSL
subprocess.run(
    ["wsl", "bash", "-c", f"mkdir -p {WSL_CORE} && cp /mnt/c/Users/Amos/hermes_system/hermes_net.py ~/hermes_core/hermes_net.py"],
    capture_output=True, text=True, timeout=15
)

# 3. Write Windows bridge batch
step(3, TOTAL, "writing Windows bridge")
bat = BASE / "run_hermes.bat"
bat.write_text(
    f'@echo off\nwsl bash -c "cd {WSL_CORE} && python3 hermes_net.py"\necho Hermes network probe completed.\n',
    encoding="utf-8"
)

# 4. Init context.json
step(4, TOTAL, "initializing context.json")
(BASE / "context.json").write_text(
    json.dumps({"status": "init", "time": ""}), encoding="utf-8"
)

# 5. Register scheduled task
step(5, TOTAL, "registering scheduled task")
task_name = "HermesCodexSync"
subprocess.run(
    f'schtasks /Delete /TN "{task_name}" /F',
    capture_output=True, text=True, timeout=10, shell=True
)
rc, out, err = run_cmd(
    f'schtasks /Create /SC HOURLY /TN "{task_name}" /TR "\\"{bat}\\"" /F',
    shell=True
)
if rc == 0:
    print(f"  ✓ Scheduled task '{task_name}' registered (HOURLY)")
else:
    print(f"  ✗ Failed: {err or out}")

print(f"\n✓ INSTALL COMPLETE — Hermes + Codex bridge at {BASE}")
