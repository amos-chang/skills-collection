# VPS Cron Job Automation Script Pattern

## Scenario

VPS SSH is intermittently blocked by ISP (时段性封锁). You need to:
1. Monitor SSH availability at regular intervals
2. When SSH comes back, execute a multi-step upgrade automatically
3. Only notify the user on success, stay silent otherwise (zero noise)

## ⚠️ User-Specific: Always Report Every Check (Amos)

**This user requires every check result to be reported, including failures.** Do NOT use silent-exit patterns for monitoring cron jobs with this user. Every SSH check must produce output:

| Result | Output |
|--------|--------|
| SSH OK (connected) | ✅ Full execution report with keys |
| SSH FAIL (timeout) | ❌ "SSH 192.227.219.253:22 还是不通（超时）" — one line |

## Architecture

```
cron job (no_agent=True, every 30min)
  └── Python script
       ├── [1] Test SSH → fail? print fail msg and exit
       ├── [2] Check guard condition → already done? print done msg and exit
       ├── [3] Execute multi-step procedure
       └── [4] Print results → delivered to user
```

## Key Patterns

### 1. Connectivity Check (no_agent=True compatible)

Always produce output so the user sees every result.

```python
# SSH check — always report
try:
    r = ssh("echo ALIVE")
    if r.returncode != 0 or "ALIVE" not in r.stdout:
        print("❌ SSH {ip}:22 还是不通（连接失败）")
        sys.exit(0)
except subprocess.TimeoutExpired:
    print("❌ SSH {ip}:22 还是不通（超时）")
    sys.exit(0)
except Exception as e:
    print(f"❌ SSH {ip}:22 检查异常: {e}")
    sys.exit(0)
```

### 2. Guard Check: Already Done?

Before executing the multi-step procedure, check a fingerprint of the target state:

```python
try:
    r = ssh("grep -q reality /path/to/config.json 2>/dev/null && echo DONE")
    if r.returncode == 0 and "DONE" in r.stdout:
        sys.exit(0)  # already done, silent
except:
    pass
```

### 3. Base64 Config Injection Over SSH

Writing multi-line JSON via SSH heredocs is fragile (escaping, quoting, interpolation). Use base64:

```python
config_json = json.dumps(new_config, indent=2)
config_b64 = base64.b64encode(config_json.encode()).decode()
r = ssh(f"echo '{config_b64}' | base64 -d > /path/to/config.json", timeout=10)
```

Benefits:
- No shell escaping issues (no quotes in base64)
- Works with any content (JSON, YAML, binary)
- Single-line remote command

### 4. sshpass for Password Auth in Automated Scripts

For VPS with password-only SSH:

```python
def ssh(cmd, timeout=15):
    full_cmd = [
        "sshpass", "-p", VPS_PASS,
        "ssh", "-o", "ConnectTimeout=10",
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "UserKnownHostsFile=/dev/null",
        f"root@{VPS_IP}", cmd
    ]
    return subprocess.run(full_cmd, capture_output=True, text=True, timeout=timeout)
```

Pitfalls:
- `UserKnownHostsFile=/dev/null` prevents known_hosts conflicts across sessions
- Password in plaintext in script — acceptable for automated VPS with known-password auth
- `-o StrictHostKeyChecking=accept-new` auto-accepts new host key (use only for trusted VPS)
- **`sshpass` 可能未安装（Windows cronjob 环境常见）：** 备选方案为原始 TCP socket + Windows 原生 OpenSSH，见 `references/windows-cron-ssh-fallback-toolkit.md`

### 5. Cron Job Lifecycle

| Step | Action | Notes |
|------|--------|-------|
| Create | `cronjob action=create script=my_script.py no_agent=True schedule="*/30 * * * *" repeat=100` | repeat=100 gives 50h coverage |
| Monitor | Job runs silently when condition not met | Wait for notification |
| Cancel | `cronjob action=remove job_id=xxx` | Manual: user cancels after success |

**Never** omit `repeat` count — without it the job defaults to `once` (one-shot). Set a generous upper bound instead.

## Script Location

Cron jobs use `~/.hermes/scripts/` relative to the Hermes home directory.

- On Windows: `C:\Users\<USER>\.hermes\scripts\`
- In WSL: `/home/<USER>/.hermes/scripts/`

The cron daemon uses the Windows path. Write scripts via MCP `write_file` to `C:\Users\<USER>\.hermes\scripts\` for durability.

## Terminal Corruption Fallback

When terminal produces E_UNEXPECTED (binary garbage from snap/cwd cache corruption):

1. Cache clear: `find /mnt/c/Users/<USER>/.hermes/cache/terminal/ -type f -name 'hermes-*' -delete`
2. If that doesn't resolve: use MCP `write_file` to write the script directly to `C:\Users\<USER>\.hermes\scripts\`
3. New sessions after cache clear are clean

## Real-World Example (2026-06-21)

Upgrade: VLESS TCP → VLESS+Reality+Vision on VPS 192.227.219.253 (ColoCrossing, Ubuntu 22.04)
Upgrade: VLESS TCP → VLESS+Reality+Vision on VPS 192.227.219.253 (ColoCrossing, Ubuntu 22.04)
The script `C:\\Users\\Amos\\.hermes\\scripts\\vps-reality-upgrade.py` implements the full pattern:
- Step 1: SSH check → silent exit if down
- Step 2: Guard check (grep for "reality" in config.json) → silent exit if already upgraded
- Step 3: Generate x25519 keys via `xray x25519`
- Step 4: Backup config.json
- Step 5: Write new VLESS+Reality config via base64 injection (template: `templates/xray-vless-reality-config.json`)
- Step 6: Restart xray
- Step 7: Verify port 443 and Google connectivity
- Step 8: Output Private+Public keys for client update
