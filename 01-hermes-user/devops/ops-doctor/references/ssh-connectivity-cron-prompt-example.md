# SSH Connectivity Monitoring Cron Job — Always-Report Pattern (Amos)

## Created: 2026-06-21

A cron job that checks SSH every 30 minutes and always reports the result — no silent exits.

## Cron Job Prompt Template

When creating a monitoring cron job for this user, use this structure:

```
检测 VPS {IP} 的 SSH 22 端口是否已恢复。

执行：
1. 用 terminal 执行：sshpass -p '{PASS}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@{IP} "echo SSH_OK" 2>&1

2. 如果返回包含 "SSH_OK"：
   汇报 "✅ SSH通了！可以执行{计划名}了！接下来："
   然后按顺序执行升级步骤
   （列出具体步骤）

3. 如果超时或连接失败：
   汇报 "❌ SSH {IP}:22 还是不通（超时）"
   简洁一句，不用多写。
```

## Deliver Mode

Use `deliver: origin` — this delivers results directly into the current conversation so the user sees every check result in real time.

> ⚠️ **DO NOT use `deliver: local`** — local stores the result but doesn't display it in the active conversation. The user will ask "哪里去了？" and you'll have to manually report. Learn from experience: 2026.06.21 the first version used `deliver: local`, cron ran twice with status "ok" but user saw nothing.

## When SSH Connects: Full Execution Flow

The prompt should contain the complete multi-step procedure inline, not just detection logic. This way Hermes executes it immediately on the same run without requiring a separate user confirmation.

## Guard Check Pattern

Add a guard before the upgrade steps to avoid running twice:

```
# Check if already upgraded
grep -q reality /usr/local/etc/xray/config.json 2>/dev/null && echo "ALREADY_DONE"
```
If "ALREADY_DONE" → report "已升级完毕，无需重复执行" + exit.

## Cancellation

After the upgrade succeeds, remove the cron job:
```
cronjob action=remove job_id={id}
```

## Pitfalls

- Do NOT set `no_agent=True` — the user wants Hermes to execute the full upgrade flow when SSH connects, not just run a static script
- Always show every result: success → full report + execute upgrade, failure → one-line "不通"
- Use `deliver: origin` not `deliver: local` — origin delivers to the current conversation, local silently stores with no visible output
- SSH password in the prompt is fine for this user's VPS (known-password auth, single trusted machine)
