---
name: "ai-agent-proxy-troubleshooting"
description: "Diagnose 502/connection failures from AI coding agents (Codex, Claude Code, etc.) that route through a local API proxy/gateway. Covers the full chain: agent config → proxy status → upstream reachability."
category: "troubleshooting"
triggers:
  - "User reports 502 Bad Gateway from an AI agent"
  - "User reports 'connection refused' from an AI agent tool"
  - "Agent says 'unknown error' with a localhost URL in the trace"
  - "Custom model provider stops working suddenly"
  - "User asks to check network / proxy on Windows"
  - "User reports '国外不通' / '海外连不上' on Windows"
---

# AI Agent Proxy Troubleshooting

适用于 AI 编程助手（Codex CLI、Claude Code 等）通过本地代理 API 时出现 502 或连接失败的问题排查。

## 诊断流程

### 1. 解析错误信息

从错误中提取关键信息：
- **状态码**：502 = 代理活着但上游不通；Connection Refused = 代理进程挂了
- **URL**：`http://127.0.0.1:<port>/v1/...` → 确认端口号，这是关键线索
- **请求路径**：`/v1/responses`（Codex responses API）、`/v1/chat/completions`（标准 OpenAI 格式）

### 2. 检查代理端口状态

确认目标端口是否在监听：

```bash
# Windows
netstat -ano | findstr <port>

# 常见 AI 代理端口：
# 7897 - Clash HTTP 代理
# 10086 - Clash 配置面板
# 其他自定义端口（15721 等）通常是用户自行配置的专用代理
```

### 3. 检查 Agent 配置文件中的自定义 Provider

#### Codex CLI (`~/.codex/config.toml`)
```toml
[model_providers.custom]
name = "deepseek"  # 或其他提供商
base_url = "http://127.0.0.1:15721/v1"  # ← 代理地址
wire_api = "responses"  # Codex 专用，表示使用 responses API
requires_openai_auth = true
```

关键字段：
- `base_url`：代理的目标地址
- `wire_api`：`"responses"` 或 `"chat_completions"` — 决定了请求路径
- `requires_openai_auth`：代理是否管理 API key

#### Auth (`~/.codex/auth.json`)
```json
{"OPENAI_API_KEY": "PROXY_MANAGED"}
```
- `"PROXY_MANAGED"`：代理负责注入 API key
- 如果代理挂掉，即便本地有 key 也无法工作

### 4. 判断代理类型

找到运行在目标端口的软件：

```bash
# 查看占用端口的进程
netstat -ano | findstr <port>
tasklist /FI "PID eq <pid>" /FO LIST

# 常见代理软件：
- **CC Switch**: 位于 `C:\Users\<user>\AppData\Local\Programs\CC Switch\cc-switch.exe`，端口 15721，有图形界面和系统托盘，可管理 Codex/Claude Code 等 agent 的第三方模型。日志在 `~/.cc-switch/logs/cc-switch.log`
- **litellm**: `pip install litellm && litellm --port <port>`，纯命令行
- **one-api / new-api**: Go 编译的 API 网关，web 管理面板
- **Clash/Mihomo 的 mixed-port**：HTTP/SOCKS 代理，不直接做 API 转发
# Clash/Mihomo 的 mixed-port
```

### 5. 验证上游连通性

如果代理进程存在，检查它是否能到达上游：

```bash
# 直接测试上游 API
curl -v https://api.deepseek.com/v1/models

# 测试代理端口是否响应
curl -v http://127.0.0.1:<port>/v1/models

# 检查系统代理环境变量（从 WSL 中测试 Windows 注册表）
powershell.exe -Command "Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' | Select-Object ProxyEnable, ProxyServer"
```

## 6. DB 级诊断（CC Switch 专用）

CC Switch 的 SQLite 数据库包含 provider 配置和代理设置，可直接查询：  ⚠️

```bash
# 复制 DB 到临时目录再查询（避免文件锁定）
cp "C:\Users\<user>\.cc-switch\cc-switch.db" /tmp/ccswitch.db

python3 -c "
import sqlite3
conn = sqlite3.connect('/tmp/ccswitch.db')
cur = conn.cursor()

# 查看所有 provider 配置
cur.execute('SELECT id, name, provider_type, meta FROM providers')
for r in cur.fetchall():
    print(f'{r[0][:12]}... | {r[1]} | type={r[2]}')

# 查看本地代理配置（端口、开关）
cur.execute('SELECT * FROM proxy_config')
cols = [d[0] for d in cur.description]
for r in cur.fetchall():
    print(dict(zip(cols, r)))

# 查看当前选中的 provider
cur.execute(\"SELECT value FROM settings WHERE key='current_provider_codex'\")
print(f'Current provider ID: {cur.fetchone()}')
conn.close()
"
```

关键 DB 表：
- `providers` — 所有供应商配置，`meta` 字段含 JSON 格式的 provider 细节
- `proxy_config` — 本地代理设置，`listen_port` 确认端口号，`proxy_enabled` 确认开关状态
- `settings` — 全局设置，含 `current_provider_codex` 指向当前选中的 provider UUID

## 7. 跨环境对比诊断（WSL vs Windows）

当用户有 WSL 环境时，WSL 和 Windows 的网络行为差异是关键诊断信号：

```bash
# 从 WSL 测试（WSL 有独立的网络栈）
curl -sI --connect-timeout 5 https://api.deepseek.com/  # 测试目标 API
curl -sI --connect-timeout 5 https://github.com/         # 测试通用连通性
```

| WSL 结果 | Windows 应用结果 | 推断 |
|----------|-----------------|------|
| ✅ 正常 | ✅ 正常 | 网络没问题 |
| ✅ 正常 | ❌ 连接失败 | Windows 防火墙/Defender 拦截了代理进程 |
| ✅ 正常 | ❌ 超时 | 系统代理配置错误，代理走了死掉的中间代理 |
| ❌ 失败 | ❌ 失败 | 网络/运营商问题 |

## 典型故障\n\n| 症状 | 原因 | 措施 |\n|------|------|------|\n| 502 Bad Gateway | 代理活着，上游不通 | 检查网络/上游 API 状态/API key |\n| Connection Refused | 代理进程已死 | 重启代理进程 |\n| PROXY_MANAGED key 无效 | 代理不工作了但 codex 还在尝试 | 重启代理或切回直连 |\n| 更新 Codex 后失效 | Codex 升级改了 config 格式 | 检查 config.toml 中 provider 字段 |\n| **所有上游都连不上（单一供应商或全部），但 WSL 正常** | Windows Defender 静默拦截代理进程出站 HTTPS | 关实时防护测试 → 加排除项 |\n| **CC Switch 日志出现 `FWD-003` 且 GitHub 更新检查也失败** | 系统级出站封锁（非单一供应商问题） | 查 Defender → 查 CC Switch 内部代理设置 → 查系统代理 |\n| **`FWD-003` 只出现在一个供应商，其他供应商正常** | 该供应商 API key/endpoint 问题 | 检查该供应商的具体配置 |\n| **所有上游均失败，但 WSL 正常，且 Windows 防火墙也正常** | CC Switch 内部代理设置指向了已停用的本地代理（如 `http://127.0.0.1:7890` 或 `socks5://127.0.0.1:1080`） | **打开 CC Switch GUI → 设置 → 清空「代理」字段**，或启动原有的代理工具（如 Clash） |\n\n### ⚠️ 注意区分三层代理设置\n\nCC Switch 的网络路径涉及三个独立层面，不要混淆：\n\n| 层面 | 位置 | 典型值 | 作用 |\n|------|------|--------|------|\n| **Windows 系统代理** | 设置 → 网络 → 代理, 或注册表 `HKCU\\...\\Internet Settings` | `127.0.0.1:7897` | 所有 Windows 应用的系统级别代理（`ProxyEnable=0` 时关闭） |\n| **CC Switch 内部代理** | CC Switch GUI → 设置 → 代理 | `http://127.0.0.1:7890`, `socks5://127.0.0.1:1080` | **CC Switch 自身的出站代理** — 勾选「代理所有请求」后，API 请求和 Skills 下载都走此代理 |\n| **CC Switch 本地转发代理** | DB `proxy_config` 表, `listen_port` 列 | `15721` | CC Switch 为 Codex 提供的本地 API 端点，Codex 的 `base_url` 指向此端口 |\n\n**排查流程：**\n1. 从 WSL 测试上游 API 是否可达 → 确认不是网络问题\n2. 检查 CC Switch GUI → 设置 → 代理 → 如果有值且对应的代理工具不在运行 → **清空代理字段或启动代理工具**\n3. 如果代理字段为空 → 检查 Windows Defender/防火墙\n4. 如果仍然失败 → 检查 Windows 系统代理是否异常\n\n**典型场景：** 用户以前用 Clash（监听 7890）配合 CC Switch，后来退出了 Clash 但 CC Switch 的代理设置没清空 → 所有请求都尝试走不存在的 7890 → 全部失败。

## Pitfalls

- **不要只用"Connection Refused"就下结论说代理不在** — 先检查是代理不在还是端口换了（更新后 base_url 可能变）
- **Codex 的 custom provider 升级后可能新增/修改字段** — `wire_api` 字段是 Codex 特有的，标准 OpenAI 代理可能不认识
- **"PROXY_MANAGED" 不是标准 OpenAI key** — 只在自定义 provider 下有效，切回官方 OpenAI API 时需要换成真实 key
- **CC Switch 有自动恢复机制，可能掩盖崩溃事实** — 如果 CC Switch 异常退出后再重启，它的日志会显示从备份恢复"Live 配置"，看起来像一切正常。实际排查时需要关注是否有 `[WARN] 检测到上次异常退出` 这条日志。这表明上次会话是被动崩溃而非主动关闭
- **不要混淆代理端口和 Clash 端口** — Clash 的 HTTP 端口通常是 7890-7897，自定义 AI 代理用 15721 等其他端口
- **代理进程可能没有日志** — 很多自定义转发脚本没有写日志，挂了之后无从查原因
- **`tauri_plugin_updater::updater` 报错是一个隐蔽的系统级信号** — CC Switch（Tauri 打包）同时连不上 GitHub 更新服务器和 DeepSeek API，说明问题不在具体供应商，而在 Windows 系统网络层面（防火墙/Defender/DNS）
- **Windows 系统代理即使 `ProxyEnable=0` 也可能留下踪迹** — `ProxyServer` 字段仍会保留旧的代理地址（如 `127.0.0.1:7897`），某些 Rust/Tauri 应用可能只读 `ProxyServer` 而忽略 `ProxyEnable` 标志，导致它尝试走一个已经不存在的代理
- **WSL2 有自己的网络命名空间** — `127.0.0.1` 在 WSL2 中指向 WSL 自身，不是 Windows。需要从 WSL 测试 Windows 服务时，用 `localhost`（新版 WSL2 自动转发）或 Windows 主机的 IP
