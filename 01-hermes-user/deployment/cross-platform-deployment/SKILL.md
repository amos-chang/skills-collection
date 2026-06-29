---
name: cross-platform-deployment
description: Deploy tools across WSL2 and Windows hosts — cross-compile Go binaries, transfer files, fix encoding issues, and validate before building complex pipelines. For when dev happens in WSL2 but the target runtime is Windows.
category: deployment
---

# Cross-Platform Tool Deployment (WSL2 ↔ Windows)

## When to Load
- Building/installing a tool that must run on Windows but compilation is easier in WSL2
- User's Windows can't reach GitHub but WSL2 (or phone) can
- Need to cross-compile Go, Rust, or other binaries for Windows
- Running into encoding issues with .bat/.ps1 files
- WSL2 has no internet / can't reach Windows-bound proxy
- Chinese Windows IME (Ctrl+Space) conflicts in terminal
- Need to set up port forwarding between WSL2 and Windows services

## GitHub Access Workarounds

When Windows/WSL2 can't reach GitHub (port 443 timeout):

1. **Phone VPN**: Open GitHub on phone via VPN → Download ZIP → Transfer to PC via USB/WeChat
2. **WSL2 fallback**: Check if WSL2 has a different network path (`curl -sI https://github.com`)
3. **Gitee mirror**: Check if a mirror exists on gitee.com
4. **execute_code Python download (WSL internet bypass)** — when WSL2 has no internet, `execute_code` (Hermes server on Windows) has TWO possible routes:

   **Route A: Direct GitHub API access (try this first — no proxy needed)**
   ```python
   import urllib.request, json, io, zipfile, os, shutil
   
   # GitHub API zipball — no proxy required, Windows Python can reach api.github.com directly
   url = "https://api.github.com/repos/owner/repo/zipball/main"
   req = urllib.request.Request(url, headers={"User-Agent": "Hermes-Agent"})
   resp = urllib.request.urlopen(req, timeout=120)
   data = resp.read()
   
   # Extract to target directory
   target = r"C:\Users\<user>\repo-name"
   if os.path.exists(target):
       shutil.rmtree(target)
   os.makedirs(target, exist_ok=True)
   
   z = zipfile.ZipFile(io.BytesIO(data))
   root_dir = next(n for n in z.namelist() if n.endswith("/"))
   for name in z.namelist():
       if name == root_dir: continue
       rel = name[len(root_dir):]
       out = os.path.join(target, rel)
       if name.endswith("/"):
           os.makedirs(out, exist_ok=True)
       else:
           os.makedirs(os.path.dirname(out), exist_ok=True)
           with open(out, "wb") as f:
               f.write(z.read(name))
   
   print(f"✅ Downloaded to {target}")
   ```
   **Why this works:** `execute_code` runs Python on the Windows host (Hermes server), which has its own network stack independent of WSL2. On this user's machine, api.github.com is directly reachable from Windows without any proxy. The GitHub API zipball endpoint returns a tarball as zip with a UUID-versioned root directory — the code above strips that to get clean files.

   **Route B: Via Clash proxy (fallback when direct fails)**
   ```python
   import urllib.request, os
   proxy = urllib.request.ProxyHandler({
       'http': 'http://127.0.0.1:7897',
       'https': 'http://127.0.0.1:7897'
   })
   opener = urllib.request.build_opener(proxy)
   urllib.request.install_opener(opener)
   
   url = "https://github.com/user/repo/archive/refs/heads/main.zip"
   resp = urllib.request.urlopen(url, timeout=30)
   data = resp.read()
   # ... same extraction logic
   ```
   **Why this works:** The Windows host can reach `127.0.0.1:7897` (Clash/verge-mihomo). WSL2's `127.0.0.1` points to the WSL VM, not Windows — so the same proxy that's unreachable from WSL2 terminal is reachable from execute_code.

**Discovery path:** When terminal (WSL2 bash) returns "Connection timed out" but you need GitHub, try execute_code next. On this user's machine, direct GitHub API access was confirmed working (2026-06-28) with zero proxy configuration. The same approach works for PyPI, npm, and other HTTPS endpoints the WSL2 terminal can't reach.

ZIP naming convention: `repo-master.zip` (master branch) or `repo-main.zip` (main branch). GitHub API zipball creates a root folder named `owner-repo-<commit_sha>/`.

## Cross-Compile Go for Windows from WSL2

```bash
# Install Go if missing
sudo apt install golang-go -y

# Set Go proxy for faster deps (China)
go env -w GOPROXY=https://goproxy.cn,direct

# Cross-compile Windows amd64 binary
cd /path/to/go/source
GOOS=windows GOARCH=amd64 go build -o /path/to/output/binary.exe .
```

Key env vars:
- `GOOS=windows` — target OS
- `GOARCH=amd64` — 64-bit Intel/AMD
- Output should have `.exe` extension for Windows

## Windows Chinese IME Ctrl+Space Conflict

**Symptom:** Pressing Ctrl+Space in terminal changes font/cursor appearance instead of passing through to the application (e.g., Hermes Agent chat, WSL input).

**Root cause:** Chinese Windows 10/11 IME (微软拼音输入法) uses Ctrl+Space as the default hotkey to toggle Chinese/English input mode. When activated in a terminal, the cursor changes (thick cursor for Chinese composition) and font rendering may appear different — perceived as "font change."

**Fix (change IME hotkey):**

**Windows 10:**
1. 设置 → 时间和语言 → 语言 → 中文(中华人民共和国) → 选项
2. 微软拼音 → 选项 → 按键
3. 更改"切换中英文输入模式"的快捷键（推荐改为 Shift 或 Ctrl+`，或直接关闭）

**Windows 11:**
1. 设置 → 时间和语言 → 语言和区域 → 中文(简体) → ... → 语言选项
2. 微软拼音 → 键盘选项 → 按键
3. 同样改掉 Ctrl+Space

**Verification:** After changing, restart the terminal. Ctrl+Space should no longer be intercepted by the IME.

**Note:** Third-party IMEs (搜狗输入法, 百度输入法) also use Ctrl+Space by default. Same fix applies — check the IME's key binding settings.

## Python Path Note (Windows)

This user's Windows does NOT have Python in system PATH. Python is available via Hermes venv:
```
C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python
```
Use the full path when running Python scripts from PowerShell, or check with `where python` first.

If `python --version` returns nothing, PATH is broken — use the full venv path.

## File Transfer: WSL2 → Windows

WSL2 mounts Windows drives under `/mnt/c/`. Use `cp`:

```bash
cp -r /tmp/project-name /mnt/c/Users/<username>/project-name
```

Verify the copy:
```bash
ls -lh /mnt/c/Users/<username>/project-name/bin/binary.exe
```

## Command Format Preference

This user wants commands in copy-paste ready format — present each command as a separate code block the user can click to copy. Do NOT inline commands in prose or bury them in paragraphs.

## Fix .bat Encoding for Windows

`.bat` files with Chinese characters saved as UTF-8 (no BOM) will garble in Windows cmd/PowerShell.

**Symptoms:** batch of errors like `'o' 不是内部或外部命令`, garbled Chinese text.

**Fixes (pick one):**
1. **Rewrite .bat in pure English** — strip all Chinese text
2. **Use manual PowerShell commands** instead of .bat
3. **Save with GBK encoding** from Windows

For scribe-transcribe specifically, the working startup sequence is:
```powershell
cd C:\Users\<username>\scribe-transcribe
# Use Python from Hermes venv if system Python not found
C:\Users\<username>\AppData\Local\hermes\hermes-agent\.venv\Scripts\python main.py serve
```

The `python main.py serve` command handles both wx-dl.exe launch and download monitoring.
The proxy runs on port 2023; the API is on port 2022.

**To test the download:**
1. Keep the terminal with `python main.py serve` running
2. On the same computer OR phone (same WiFi), configure HTTP proxy to `DEVICE_IP:2023`
3. Open WeChat Channels (channels.weixin.qq.com) in browser (or phone WeChat app)
4. A download button should appear injected into the page

**To find local IP for phone proxy:**
```powershell
ipconfig | findstr IPv4
```

## Validate-Before-Build Framework

For any content pipeline (download → process → analyze), validate in phases:

```
Phase 1: Source access — can I get the source file? (download works?)
Phase 2: Processing — can I transform it? (transcription works?)
Phase 3: Integration — can I feed into downstream tools? (Hermes/knowledge base?)
```

**Golden rule:** Do NOT build tooling or automation until Phase 1 is proven. The bottleneck is always the source access.

### find on /mnt/c/ is extremely slow — timeout risk

Searching `/mnt/c/Users/Amos/` recursively with `find` is VERY slow because WSL2 traverses the Windows filesystem through the FUSE/9P mount. A broad `find /mnt/c/Users/Amos/ -name '*foo*'` can time out at the 300s sandbox hard limit.

**Fix:** Be as specific as possible with `-maxdepth` and target paths:
```bash
# BAD — will timeout on large searches
find /mnt/c/Users/Amos/ -name '*cheat*'

# GOOD — limit depth, target specific directories
find /mnt/c/Users/Amos/.codex/skills/ -maxdepth 3 -name '*cheat*'
find /mnt/c/Users/Amos/.hermes/skills/ -maxdepth 3 -name '*cheat*'
```

For broad searches, use multiple targeted queries in parallel (separate terminal calls), not one deep recursive find. Or use `locate` if the WSL2 mlocate db is updated.

## Hermes File Writing: Sandbox vs Real Filesystem

**Critical quirk: Files written via `write_file` or `execute_code` (sandbox) do NOT persist to the real Windows filesystem.** The sandbox runs in an isolated temp directory. Files appear written (confirm by `os.path.exists()`) but vanish when the Hermes process or session ends.

### Reliable file-writing approaches (in order of reliability)

### WSL Snap/Cwd Cache: Performance Issue (Not Just Noise)

**Symptoms:** Every `terminal()` call shows:
```
/bin/bash: line 5: C:/Users/Amos/.hermes/cache/terminal/hermes-snap-...: No such file or directory
/bin/bash: line 6: C:/Users/Amos/.hermes/cache/terminal/hermes-cwd-...: No such file or directory
```

**Impact:** This is NOT harmless. Each terminal call sources these non-existent files via bash, adding **3-5 seconds of latency per call**. Over a session with 10+ terminal calls, this adds 30-60 seconds of cumulative delay. The user notices and gets very frustrated.

**Root cause:** The Hermes terminal tool embeds `source "C:/Users/Amos/..."` into the bash init sequence at process startup. In WSL2, `C:/...` paths work for ordinary commands (like `cat`, `ls`) but **not for bash's `source` builtin during shell initialization** — the `source` command in WSL2 bash cannot resolve `C:`-prefixed paths. Creating the files at `/mnt/c/Users/Amos/...` does NOT fix it because bash init looks for the literal `C:/...` path, not the `/mnt/c/...` equivalent.

**Fix (immediate — run first when terminal feels slow):**
```bash
rm -rf /mnt/c/Users/Amos/.hermes/cache/terminal/
```

**DEFINITIVE fix (works every time):**
Only a **new Hermes session** (`/reset`) fully clears the stale snap/cwd reference. The hash is baked into the running process at startup — no amount of file creation or deletion in the current session will fix it. Tell the user: `/reset` and the error disappears for the restarted session.

**Workaround during session if /reset is not an option:**
- Pass `workdir=/tmp` to bypass cwd-snap machinery
- **CRITICAL: When terminal is slow, do NOT keep hammering it with more terminal() calls.** Each call adds 3-5s. Switch to `execute_code` (Python) for quick file/path queries — it runs on the Windows host directly and bypasses WSL2 bash init entirely:
  ```python
  # Instead of: terminal("ls /mnt/c/...", workdir="/tmp")
  # Use:
  from hermes_tools import execute_code
  # Then use os.listdir(), glob.glob(), os.path.exists() etc.
  ```
  
**User frustration signal:** If the user says "反应太慢了" or "你有病吧" about response speed, check if terminal has the snap/cwd error. If yes, stop using terminal and either fix it or switch to execute_code immediately. Continuing to hammer a broken terminal makes things worse.

### C:/... path format: source fails but redirect and cat work

In WSL2 bash, `C:/Users/...` paths behave differently depending on the operation:

| 操作 | 结果 | 说明 |
|------|------|------|
| `cat "C:/..."` / `ls "C:/..."` | ✅ 通 | 普通命令解析正常 |
| `echo > "C:/..."` (redirect) | ✅ 通 | 文件写入到 `/mnt/c/Users/...` |
| `source "C:/..."` (bash builtin) | ❌ 不通 | bash 的 source 内建命令不解析 `C:/` 路径 |

**根因**：Hermes 终端工具生成 bash 脚本时使用 Windows 格式路径 `C:/Users/...`，但 WSL2 的 bash 对 `source` 内建命令使用不同的路径解析机制。

**Hermes 源码根因（`tools/environments/local.py`，第 396-409 行）：**
```python
# LocalEnvironment.get_temp_dir() 在 _IS_WINDOWS 为 True 时：
if _IS_WINDOWS:
    cache_dir = get_hermes_home() / "cache" / "terminal"
    # → 结果是 C:/Users/Amos/.hermes/cache/terminal
    return str(cache_dir).replace("\\", "/")
```
Hermes 进程本身跑在 Windows 上 → `_IS_WINDOWS = True` → snap/cwd 路径用 `C:/...` 格式。但 `_run_bash()` 调的是 WSL2 的 `/usr/bin/bash`，WSL2 bash 的 `source` 不认 `C:/` 路径。**Hermes 需要检测 WSL2 环境并改用 `/mnt/c/...` 路径**。

**修复**：修改 Hermes 源码中 `get_temp_dir()`，在 WSL2 下返回 `/tmp` 或 `/mnt/c/Users/.../.hermes/cache/terminal`。配置层面无法绕过。

**验证**：
```bash
echo "test" > "C:/Users/Amos/test.txt" && cat "C:/Users/Amos/test.txt" && echo "write+read OK"
source "C:/Users/Amos/test.txt" 2>&1 && echo "source OK" || echo "source FAIL"
```

### Stat Birth Time Returns 0 on /mnt/c/

WSL2 mount of Windows drives (`/mnt/c/`) does NOT support birth time (`stat %W` / creation time). `stat --format='%W'` always returns `0`.

**Fix:** Use `%Y` (mtime / last modification time) instead. For directories, `ctime` (`%Z`) also works as an approximation of creation time.

```bash
# Wrong — always returns 0 on /mnt/c/
stat --format='%W' file.txt

# Correct — use mtime
stat --format='%Y' file.txt

# For human-readable dates:
stat --format='%Y' file.txt | while read ts; do date -d "@$ts"; done
```

When `terminal(workdir='/tmp')` is used, cmd.exe may fail with:
```
当前目录是UNC路径，不支持。默认值设为 Windows 目录。
```
This happens because WSL2's /tmp maps to `\\wsl.localhost\Ubuntu\tmp`, and cmd.exe cannot start from a UNC path. **Fix:** Always set `workdir='C:\Users\Amos'` or a local Windows drive path when running cmd.exe.

**Approach A: Terminal → WSL2 /tmp → cp to Windows (most reliable for any file)**
```bash
# 1. Write to WSL2 /tmp via write_file
write_file(path="/tmp/myfile.txt", content="...")

# 2. Copy to Windows via terminal
terminal(command="cp /tmp/myfile.txt /mnt/c/Users/Amos/Videos/myfile.txt")
```

**Approach B: PowerShell Out-File via execute_code (good for .ps1/.txt)**
```python
import subprocess
content = r"""file content here"""
# Use single-quoted here-string @'...'@ when content has $ or "
ps_cmd = "$c = @' " + content + "'@ | Out-File -FilePath \"$env:USERPROFILE\\path\\file.txt\" -Encoding utf8"
subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps_cmd])
```
**Escaping pitfall:** PowerShell double-quoted here-strings `@"..."@` break on unescaped `$` and `"`. Single-quoted `@'...'@` avoids this but disables variable expansion. **Safest for complex content:** Use Approach C (Python open() via venv) or Approach A (WSL2 /tmp → cp).

**Approach C: Python `open()` from Hermes venv (good for .py/.md)**
```python
import subprocess
venv_py = r"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe"
code = 'with open(r"C:\\Users\\Amos\\path\\file.txt","w",encoding="utf-8") as f: f.write("content")'
subprocess.run([venv_py, "-c", code])
```

**Approach D: cmd.exe /c wrapper (for running scripts that create files)**
```bash
cmd.exe /c "C:\Users\Amos\....venv\Scripts\python.exe C:\Users\Amos\path\script.py"
```
Note: The script.py itself must have been written via Approach A or B first.

### What does NOT work

- `write_file(path="C:\\...")` — writes to sandbox temp dir, not real Windows path
- `execute_code()` with `open()` — same sandbox isolation
- WSL2 Python writing to `/mnt/c/...` — last resort but works if WSL2 mount is healthy

## Hermes + Codex Bridge (One-Shot Deploy)

When Codex sandbox is network-isolated, deploy a WSL2 network probe triggered by Windows Task Scheduler:

```
Windows Task Scheduler (hourly)
  ↓
run_hermes.bat → wsl bash -c "python3 hermes_net.py"
  ↓
context.json (WSL ~/hermes_core/)
```

Full deployment guide and architecture: `references/hermes-codex-bridge.md`
Template setup script: `templates/setup_hermes_codex.py`

## 铁律：修改用户配置前必须获得明确许可

**"你改了啥啊，我让你改了么"**

Hermes agent 在定位 terminal 问题时，擅自修改了 `auto_source_bashrc` 配置项。用户直接批评了这种未经授权的修改。

**规则：**
- 任何 config.yaml 修改、环境变量设置、系统配置调整，必须**先询问用户并获得明确同意**
- 即使修改看起来"无害"或"明显是修复"——用户有自己的优先级和判断
- 改 config 前必须先备份（`cp config.yaml config.yaml.bak.$(date +%Y%m%d_%H%M%S)`）
- 如果用户问"你改了啥"——立刻还原并道歉，不要辩解

## WSL2 → Windows Proxy Port Forwarding

**Problem:** Clash/Clash Verge proxies run on Windows and bind only to `127.0.0.1` (localhost). From WSL2, `127.0.0.1` refers to the WSL2 VM, not the Windows host. The gateway IP (`ip route | grep default`) also doesn't help because the proxy rejects non-localhost connections.

**Symptoms:**
- `curl -x http://127.0.0.1:7897 https://github.com` → "Connection refused" (WSL2's own localhost, not Windows')
- `curl -x http://172.27.x.x:7897 https://github.com` → "Could not connect to server" (proxy bound to 127.0.0.1 only)
- Direct internet access from WSL2 also fails (no route / no proxy in WSL)

### Solution A: Windows Port Proxy (needs admin)

Create a port forwarding rule on Windows so WSL2 can reach the Clash proxy:

```powershell
# Run as Administrator
netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=17897 connectaddress=127.0.0.1 connectport=7897
```

Then from WSL2:
```bash
curl -x http://WINDOWS_GATEWAY_IP:17897 https://github.com
```
Where `WINDOWS_GATEWAY_IP` is found via `ip route | grep default | awk '{print $3}'`.

To verify portproxy is active:
```powershell
netsh interface portproxy show v4tov4
```

To remove:
```powershell
netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=17897
```

### Solution B: execute_code Python bypass (no admin)

When Solution A isn't available, use `execute_code` which runs Python on the Windows host (Hermes server). The Windows host CAN reach `127.0.0.1:7897` directly.

See "GitHub Access Workarounds → execute_code Python download" above for the code pattern.

### Solution C: Clash Verge "Allow LAN" toggle ✅ VERIFIED WORKING (2026-06-28)

In Clash Verge settings, enable "允许局域网连接" (Allow LAN). This makes Clash listen on `0.0.0.0` instead of `127.0.0.1`, making it accessible from WSL2's gateway IP.

**Verified working:** After enabling Allow LAN on Clash Verge (verge-mihomo core, port 7897):

```bash
# From WSL2 — works instantly
GATEWAY=$(ip route | grep default | awk '{print $3}')
export http_proxy="http://$GATEWAY:7897"
export https_proxy="http://$GATEWAY:7897"
curl -s --connect-timeout 3 -x "http://$GATEWAY:7897" https://www.google.com -o /dev/null -w "%{http_code}"
# → HTTP 200 (0.7s response)
```

**Port discovery for Clash Verge users:**
```bash
for port in 7897 7890 1080; do
  result=$(curl -s --connect-timeout 3 -x "http://$GATEWAY:$port" https://www.google.com -o /dev/null -w "%{http_code}" 2>&1)
  echo "Port $port: $result"
done
```

**Note on execute_code vs terminal network paths:**
- `execute_code` (Python on Windows): Windows native network — can reach api.github.com, google.com DIRECTLY, no proxy needed
- `terminal` (WSL2 bash): isolated virtual network — cannot reach GitHub/Google without proxy
- When terminal is timing out but network access is needed, switch to execute_code first

**Be aware:** This exposes the proxy to your local network. Only safe on trusted networks.

**Linked reference:** `references/agency-agents-codex-install.md` — full guide for installing GitHub agent repos (like agency-agents) to Codex when convert.sh times out or git clone is blocked.

### WSL2 → Windows Loopback Connectivity

WSL2 uses a virtualized network adapter. By default:
- **Windows → WSL2:** `localhost` forwarding works automatically (newer WSL2 builds)
- **WSL2 → Windows:** `localhost` does NOT reach Windows services bound to `127.0.0.1`

Use the Windows gateway IP (from `ip route | grep default`) to connect to Windows services that listen on `0.0.0.0` or have port forwarding rules.

## Common Pitfalls

- Go binary compiled in WSL2 → Linux ELF, NOT Windows PE. Must set `GOOS=windows`.
- `.bat` files written from WSL2 are UTF-8 → garbage in Windows cmd. Rewrite without Chinese or run manually.
- `/mnt/c/` paths may be slow or timeout intermittently from WSL2.
- `execute_code` sandbox runs on Windows host but uses WSL2 `terminal()` underneath — cannot run Windows binaries directly.
- File write via `write_file` or `execute_code` appears to succeed but file doesn't persist to real filesystem. Always verify with `terminal(ls -la /mnt/c/...)` after writing.

## Pip Install in Hermes Venv (Timing)

When installing Python packages in the Hermes venv via `execute_code`, the 300s sandbox hard limit can cause timeout on large packages (`mcp` with pywin32 is ~9MB). **Fix:** Run pip install via `terminal(background=true, timeout=600)` instead:

```bash
cmd.exe /c "C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe -m pip install <package>"
```

## npx skills add — EPERM and Proxy Issues

### Symptom 1: Proxy conflicts
If git proxy was set (e.g. `http.proxy = 127.0.0.1:2023` for wx-dl), `npx skills add` will try to clone via the dead proxy and fail with:
```
Failed to connect to github.com port 443 via 127.0.0.1
```

**Fix:** Clear git proxy before any GitHub clone:
```bash
git config --global --unset http.proxy
git config --global --unset https.proxy
```

### Symptom 2: EPERM on C:\Windows\.agents
The skills tool auto-detects 71 agents (Codex, Hermes, Cursor, etc.) and tries to install to `C:\Windows\.agents\`, which requires admin.

**Fix:** The tool still executes the install — it just fails to symlink to individual agents. The skill content gets downloaded to a temp dir. For Hermes, skills end up in:
```
C:\Users\Amos\AppData\Local\hermes\hermes-agent\optional-skills\creative\<skill-name>\
```

To make Hermes discover them, add to `external_dirs` in `~/.hermes/config.yaml`:
```yaml
skills:
  external_dirs:
    - "C:\\Users\\Amos\\AppData\\Local\\hermes\\hermes-agent\\optional-skills\\creative\\<skill-name>"
```

### Symptom 3: Config.yaml patch/read_file path issues
`patch` tool fails with "file was modified since you last read it" when the config was written via a different method. **Fix:** Read and write the file via the same Python script using `terminal`:

```python
# Read
with open('/mnt/c/Users/Amos/.hermes/config.yaml', 'r') as f:
    content = f.read()
# Modify
content = content.replace('old', 'new')
# Write
with open('/mnt/c/Users/Amos/.hermes/config.yaml', 'w') as f:
    f.write(content)
```
