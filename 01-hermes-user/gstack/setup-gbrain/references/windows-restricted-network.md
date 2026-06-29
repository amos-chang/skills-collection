# Windows + Restricted-Network gbrain Setup

When the target machine runs **Windows** (git-bash/MSYS2) and **cannot reach GitHub
HTTPS directly** (common in mainland China), the standard `setup-gbrain` steps fail
because they assume macOS + unrestricted HTTPS. This document captures the workarounds.

## Environment Detection

- **Terminal tool (`terminal()` call)**: On Hermes/Windows, the `terminal` tool runs
  via git-bash/MSYS2. If MSYS2 cannot cd to `C:\Users\<user>`, every terminal call
  fails with `exit_code=126`. **Fix**: use `execute_code()` (Python subprocess) for
  all shell commands — it bypasses the broken cd by spawning `subprocess.run()` directly.
- **Network test**: `ping github.com` may succeed but `HTTPS` to GitHub may time out.
  Always test via Python `urllib.request`:
  ```python
  import subprocess, urllib.request, ssl
  # Ping test
  subprocess.run(["ping", "-n", "1", "github.com"])
  # HTTPS test
  ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
  urllib.request.urlopen("https://github.com", timeout=10, context=ctx)
  ```
  Also test: `npmjs.org`, `registry.npmmirror.com` (taobao mirror), `bun.sh`.

## Step-by-Step Workaround

### 1. Install Bun (npm mirror path)

GitHub-blocked → cannot use `curl -fsSL https://bun.sh/install | bash`.
Instead, install via npm with taobao mirror:

```bash
npm install -g bun --registry https://registry.npmmirror.com
```

Verify: `bun --version` should show 1.x.

### 2. Clone / obtain gbrain source

`git clone` fails (GitHub blocked). Use GitHub's zipball API instead:

```python
import urllib.request
url = "https://api.github.com/repos/garrytan/gbrain/zipball/master"
# Download to C:\Users\<user>\gbrain-repo and extract
```

Or if navigating with `execute_code`, use `subprocess.run` with `curl` or Python
`urllib.request` to download, then `zipfile` to extract.

### 3. Install dependencies

`bun install` may time out. Use npm instead:

```bash
cd C:\Users\<user>\gbrain
npm install --legacy-peer-deps --registry https://registry.npmmirror.com
```

The `--legacy-peer-deps` is required because gbrain's `package.json` has peer
dependency conflicts in the `openai` / `zod` chain.

### 4. Build / Run

**Compiled binary has a PGLite bug on Windows.** `bun build --compile` succeeds
and produces `bin/gbrain.exe`, but PGLite initialization fails because Bun's
virtual filesystem (`B:\~BUN\root\`) is read-only:

```
PGLite failed to initialize its WASM runtime.
ENOENT: no such file or directory, open 'B:\~BUN\root\pglite.data'
```

**Fix**: run via bun directly instead of the compiled binary:

```bash
cd C:\Users\<user>\gbrain
bun run src/cli.ts <args>
```

### 5. Initialize the brain

```bash
cd C:\Users\<user>\gbrain
bun run src/cli.ts init --pglite --no-embedding
```

The `--no-embedding` flag defers embedding model configuration (requires an API
key like OpenAI/Voyage/ZeroEntropy). Without it, init fails with "No embedding
provider configured."

### 6. Wrapper script

Since the compiled binary doesn't work, create a `.bat` wrapper:

```bat
@echo off
set "BUN_DIR=C:\Users\<user>\AppData\Roaming\npm"
set "PATH=%BUN_DIR%;%PATH%"
cd /d "C:\Users\<user>\gbrain"
bun run src\cli.ts %*
```

Save as `C:\Users\<user>\gbrain\gbrain.bat` and add the directory to PATH.

### 7. PATH persistence

```bash
setx PATH "%PATH%;C:\Users\<user>\gbrain"
```

This persists across reboots. After this, `gbrain.bat --version` works from
any command prompt.

## Post-Setup Verification

```python
import subprocess, os
env = os.environ.copy()
env["PATH"] = "C:\\Users\\<user>\\gbrain\\bin;C:\\Users\\<user>\\AppData\\Roaming\\npm;" + env.get("PATH", "")
cwd = "C:\\Users\\<user>\\gbrain"

# Verify version
subprocess.run("bun run src/cli.ts --version", cwd=cwd, shell=True, env=env)
# Doctor check
subprocess.run("bun run src/cli.ts doctor --json", cwd=cwd, shell=True, env=env)
```

## Cost-Sensitive Configuration

When the user wants minimal/no-cost setup:
- Search mode: `conservative` (no LLM expansion, 10 chunks max, 4K budget)
- Embedding: skip (`--no-embedding`) — only keyword search works
- gbrain skill packs: don't install (they use frontier LLMs which cost money)
- PGLite engine: free, no accounts needed

## Embedding for Chinese Users

See `references/embedding-providers-china.md` for China-friendly embedding providers
(DashScope, Zhipu, Ollama) and cost-saving recommendations.

## Known Pitfalls

| Issue | Symptom | Fix |
|-------|---------|-----|
| Terminal tool broken | `cd: C:\Users\<user>: No such file or directory` | Use `execute_code()` (Python subprocess.run) |
| bun install timeout | Script killed after 300s | Use npm with `--legacy-peer-deps` |
| Compiled binary PGLite fail | `ENOENT: B:\~BUN\root\pglite.data` | Use `bun run src/cli.ts` |
| npm peer dependency conflict | `Could not resolve dependency: peerOptional zod` | `--legacy-peer-deps` |
| Docker pull fail | `failed to resolve reference` on pgvector image | Cannot use Docker (registry blocked) |
| Node v24 WASM import fail | `ERR_IMPORT_ATTRIBUTE_UNSUPPORTED` for tree-sitter WASM | Skip node path, use bun run |
