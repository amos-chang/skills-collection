# Windows Setup for MCP Servers

## Installing MCP Package

The Hermes venv is at:
```
C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\
```

Install mcp:
```powershell
C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\pip install mcp
```

Or via terminal (WSL2) using cmd.exe /c wrapper:
```bash
cmd.exe /c "C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe -m pip install mcp"
```

**Pitfall — execute_code sandbox timeout:**
`pip install mcp` downloads 6.9MB pywin32 wheel plus 10+ dependencies. The execute_code sandbox has a limited timeout (~60s) and WILL get interrupted mid-download. **Do NOT use execute_code for pip install mcp.** Instead use terminal with background=true:

```bash
terminal(command="cmd.exe /c \"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe -m pip install mcp\"", background=true, notify_on_complete=true, timeout=600, workdir="C:\Users\Amos")
```

This runs the install in the background and notifies when complete (~2-3 minutes). The cmd.exe /c wrapper is required because the WSL2 terminal can't directly run Windows Python without MSYS path translation issues.

## Config YAML — Windows Paths

In `C:\Users\Amos\.hermes\config.yaml`, Windows paths in double-quoted YAML strings need escaped backslashes:

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "C:\\Users\\Amos"]
    timeout: 30
    connect_timeout: 120
```

## connect_timeout Tuning

First-time npx runs download npm packages; puppeteer additionally downloads Chromium (~300MB). Set generous timeouts:

| Server | connect_timeout | Reason |
|--------|----------------|--------|
| filesystem | 120s | npx downloads @modelcontextprotocol/server-filesystem |
| puppeteer | 300s | npx download + Chromium (~300MB) |

After packages are cached (one successful run), subsequent connections are near-instant.

## Config Backup Before Changes

Always backup before editing config:
```powershell
Copy-Item "$env:USERPROFILE\.hermes\config.yaml" "$env:USERPROFILE\.hermes\config.yaml.bak.$(Get-Date -Format 'yyyyMMdd_HHmmss')"
```

## YAML Backslash Escaping

In YAML double-quoted strings, `\` must be escaped as `\\`. In single-quoted strings, `\` is literal.

- In config.yaml: `"C:\\Users\\Amos"` → parsed as `C:\Users\Amos`
- In the file on disk: `C:\\Users\\Amos` (4 chars: C, \, \, U...)

## Verification

After starting a new Hermes session, check if MCP tools are available:
- Filesystem: `mcp_filesystem_read_file`, `mcp_filesystem_list_directory` etc.
- Puppeteer: `mcp_puppeteer_navigate`, `mcp_puppeteer_screenshot` etc.

If MCP servers fail, check:
1. npx is in PATH (`where npx`)
2. connect_timeout is sufficient
3. The node_modules cache exists at the default npx location
