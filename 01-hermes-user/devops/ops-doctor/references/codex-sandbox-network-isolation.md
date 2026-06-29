# Codex Sandbox 网络隔离

## 现象

Codex CLI 沙箱内的命令无法建立出站 TCP 连接（HTTP/HTTPS/SSH 全失败），但 ICMP (ping) 正常。本机网络正常，WireGuard 正常。

## 根因：三层隔离

### 1. 隔离用户
Codex 沙箱命令运行在 `CodexSandboxOffline` Windows 本地用户下，非用户正常账户。

### 2. 防火墙规则
Windows 防火墙对 `CodexSandboxOffline` 用户生效：

| 规则名 | 作用 |
|--------|------|
| `codex_sandbox_offline_block_outbound` | 阻止所有非回环出站 TCP |
| `codex_sandbox_offline_block_loopback_tcp` | 阻止回环 TCP（代理例外） |
| `codex_sandbox_offline_block_loopback_udp` | 阻止回环 UDP |

### 3. 代理缺失
- 沙箱防火墙允许 127.0.0.1 本地代理
- 但本地代理（如 wx-dl 2023 端口）可能未运行

## 验证方法

```powershell
# 查配置
Get-Content "$env:USERPROFILE\.codex\config.toml" | Select-String "sandbox"

# 查隔离用户
Get-LocalUser | Where-Object { $_.Name -like "*codex*" }

# 查防火墙规则
netsh advfirewall firewall show rule name=all | findstr "codex"
```

## 相关文件

- 配置：`~/.codex/config.toml`（`sandbox = "elevated"`）
- 日志：`~/.codex\.sandbox\sandbox.YYYY-MM-DD.log`
- 沙箱二进制：`codex-command-runner-*.exe`

## 解决方法（实测有效）

1. 将 `sandbox = "elevated"` 改为 `sandbox = "none"`（关闭沙箱，风险较高）
2. 使用 Hermes CLI 替代 Codex CLI 做网络相关操作（Hermes 无沙箱限制）
3. 在 WSL2 中执行需要网络的命令（WSL2 不在 Codex 沙箱内）
