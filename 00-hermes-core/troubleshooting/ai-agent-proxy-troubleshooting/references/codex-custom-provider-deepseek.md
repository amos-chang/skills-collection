# Codex CLI + DeepSeek via CC Switch Proxy (15721)

> 发现自 2026-06-25 诊断会话。Codex CLI 报错 `502 Bad Gateway: Unknown error, url: http://127.0.0.1:15721/v1/responses`

## 环境

- **代理软件**：**CC Switch** v3.16.3 — 专用 AI API 代理/模型切换工具
- **代理端口**：15721（CC Switch 启动的本地代理服务器）
- **上游模型**：`deepseek-v4-flash`
- **Agent**: Codex CLI (OpenAI), 版本 26.616.81150
- **Agent**: Codex CLI (OpenAI), 版本 26.616.81150

## 完整 Codex 配置

文件位置：`C:\Users\Amos\.codex\config.toml`

```toml
model_provider = "custom"
model = "deepseek-v4-flash"
disable_response_storage = true
model_reasoning_effort = "medium"
model_catalog_json = "cc-switch-model-catalog.json"

[model_providers.custom]
name = "deepseek"
base_url = "http://127.0.0.1:15721/v1"
wire_api = "responses"
requires_openai_auth = true
```

## 故障复现

1. 运行 Codex CLI → Codex 发 POST 到 `http://127.0.0.1:15721/v1/responses`
2. 代理活着 → 转发请求到 DeepSeek API
3. DeepSeek API 不可达 → 代理无法获得到上游响应 → 返回 502
4. 代理进程可能随后崩溃 → 端口不再监听（下次尝试得到 Connection Refused）

## 排查记录

- 当时端口 7897 和 10086 在监听（Clash 代理 + 面板），但 15721 不在监听列表（代理已经崩溃）
- 全盘搜索 `15721`，仅在 Codex config.toml 中找到该端口引用
- 无 env 变量（`HTTP_PROXY` / `HTTPS_PROXY` / `OPENAI_BASE_URL` 均未设置）
- API key 为 `"PROXY_MANAGED"` — CC Switch 负责注入

## CC Switch 诊断细节

### 程序位置

- **主程序**：`C:\Users\Amos\AppData\Local\Programs\CC Switch\cc-switch.exe` (34MB)
- **启动快捷方式**：`C:\Users\Amos\Desktop\CC Switch.lnk` 或 开始菜单 → CC Switch
- **版本**：v3.16.3
- **安装位置**（注册表）：`C:\Users\Amos\AppData\Local\Programs\CC Switch\`

### 配置文件

| 文件 | 位置 | 内容 |
|------|------|------|
| 设置 | `~/.cc-switch/settings.json` | 代理开关、语言、当前 provider UUID、启动项等 |
| 日志 | `~/.cc-switch/logs/cc-switch.log` | 每次启动的详细日志 |
| 数据库 | `~/.cc-switch/cc-switch.db` | SQLite，含 provider、proxy config、模型定价等 |
| 备份 | `~/.cc-switch/backups/db_backup_*.db` | 每日自动备份 |

### 关键 settings.json 字段

```json
{
  "enableLocalProxy": true,          // 本地代理开关
  "enableFailoverToggle": false,     // 故障转移（未启用）
  "preserveCodexOfficialAuthOnSwitch": false,
  "language": "zh",
  "currentProviderCodex": "c26198a0-e4ed-46bb-9e02-d0e4a5740421",  // 当前选中的 provider UUID
  "launchOnStartup": false,
  "silentStartup": false
}
```

### 日志关键信号

| 日志模式 | 含义 |
|---------|------|
| `[SRV-001] 代理服务器启动于 127.0.0.1:15721` | 代理正常启动 |
| `检测到上次异常退出（存在接管残留），正在恢复 Live 配置` | 上次 CC Switch 非正常关闭，重启后自动恢复 |
| `codex Live 配置已接管，代理地址: http://127.0.0.1:15721/v1` | CC Switch 已修改 Codex 配置指向代理 |
| `热切换 codex 的目标供应商为 <UUID>` | 用户在 UI 中切换了模型供应商 |
| `已同步 Codex Token 到数据库 (provider: <UUID>)` | 用户登录/更新了 API 密钥 |

### 异常退出恢复流程

CC Switch 有自动恢复机制：
1. 启动时检测到上次异常退出 → 日志 `[WARN] 检测到上次异常退出`
2. 从备份恢复 Codex 的 Live 配置 → `codex Live 配置已从备份恢复`
3. 删除旧的 Live 配置备份 → `已删除所有 Live 配置备份`
4. 重新启动代理服务器 → `代理服务器启动于 127.0.0.1:15721`
5. 重新接管 Codex 配置 → `Codex Live 配置已接管`

### 故障判断速查

| 症状 | 原因 | 动作 |
|------|------|------|
| 502 Bad Gateway (代理活着) | CC Switch 在运行但上游 DeepSeek 不可达 | 检查 CC Switch UI 中的 API key/余额，或检查网络 |
| Connection Refused (端口不通) | CC Switch 已关闭 | 重新打开 CC Switch 桌面快捷方式 |
| PROXY_MANAGED 无效 | CC Switch 未接管或配置未同步 | 在 CC Switch 中重新选择供应商 |
| 热切换后仍 502 | 新供应商的 key 无效或端点不对 | 检查 CC Switch 中该 provider 的配置 |

## 修复方向（未执行）

要恢复 Codex + DeepSeek 的工作，有以下路线：

### 路线 A：重启代理
- 找到之前用来启动 15721 代理的命令/脚本
- 确认上游 DeepSeek 端点和 API key 配置
- 重新启动代理进程

### 路线 B：替换为 litellm
```bash
# 安装
pip install litellm

# 启动代理（翻译 OpenAI 格式 → DeepSeek）
litellm --model deepseek/deepseek-v4-flash --port 15721 --api_key <your-deepseek-key>
```
然后保持 Codex config 不变。

### 路线 C：直连 DeepSeek
调整 config.toml 为直接调用 DeepSeek API（如果 DeepSeek 兼容 OpenAI responses API 格式）。
但 `wire_api = "responses"` 是 Codex 专用格式，标准 DeepSeek API 可能不支持，需要改为 `chat_completions` 并用相应的转发代理。
