# Windows 网络诊断（git-bash / MSYS 环境）

从 Hermes 的 git-bash 终端诊断 Windows 网络连通性和代理状态。

## 基础连通性检测

```bash
# 国内
curl -s -o /dev/null -w "baidu.com: %{http_code} (%{time_total}s)\n" --connect-timeout 5 http://baidu.com

# 海外
curl -s -o /dev/null -w "google.com: %{http_code} (%{time_total}s)\n" --connect-timeout 5 https://www.google.com

# 特定 API
curl -s -o /dev/null -w "api.deepseek.com: %{http_code} (%{time_total}s)\n" --connect-timeout 5 https://api.deepseek.com
```

| 结果码 | 含义 |
|--------|------|
| 200/301 | 正常连通 |
| 401 | TCP 通但未授权（对于 API 端点属于预期行为） |
| 000 | 未响应（DNS 失败或超时） |
| instant 000 (~0.0001s) | Connection Refused（端口没人监听） |

## 检查代理环境变量

```bash
echo "http_proxy=$http_proxy"
echo "https_proxy=$https_proxy"
echo "HTTP_PROXY=$HTTP_PROXY"
echo "HTTPS_PROXY=$HTTPS_PROXY"
```

## 查找代理进程（Windows 特有）

从 git-bash 中，使用 `powershell.exe` 执行 Windows 命令：

```bash
# 查所有监听端口
powershell.exe -Command "netstat -ano | findstr LISTENING"

# 查 Clash 相关进程
powershell.exe -Command "Get-Process | Where-Object { $_.ProcessName -match 'clash|mihomo|verge' } | Select ProcessName,Id"

# 查特定进程的监听端口
powershell.exe -Command "netstat -ano | findstr <PID>"

# 查特定端口的占用进程
powershell.exe -Command "netstat -ano | findstr :<port>"
```

## Clash 代理端口探测

Clash Verge 架构：GUI（clash-verge.exe）管理核心（verge-mihomo.exe）。

```bash
# 扫常见端口（curl 方式，不涉及 /dev/tcp）
for port in 7890 7891 7897 7898 1080 1088; do
  curl -s -o /dev/null -w "$port: %{http_code} (%{time_total}s)\n" \
    --connect-timeout 2 --proxy http://127.0.0.1:$port \
    https://www.google.com 2>&1
done
```

### 常见 Clash 端口约定
- **7890** — HTTP 代理（旧版默认）
- **7891** — SOCKS5 代理
- **7897** — Mixed Port（新版 Clash Verge / Mihomo 默认）
- **33331** — Clash Verge GUI 管理 API（不用于代理）
- **9090** — Clash API / 面板

### ⚠️ WSL2 特殊问题
在 WSL2 中，`127.0.0.1` 指向 WSL 自身而非 Windows 宿主机。需要：
- 使用 `localhost`（新版 WSL2 自动转发）
- 或使用 Windows 宿主机 IP（可从 `/etc/resolv.conf` 读取 nameserver）

但在 **git-bash (MSYS)** 环境中，`127.0.0.1` 直接指 Windows 本机，没有这个问题。

## 代理不工作时的常见原因

即使 `verge-mihomo.exe` 进程存在且 `netstat` 显示端口 LISTENING，代理仍可能不响应：

1. **Clash Verge 里代理开关没打开** — GUI 中「系统代理」未启用，或核心核心未启动（红色状态）
2. **订阅配置未加载/已过期** — 节点配置无效导致核心无法正常工作
3. **TUN 模式而非 HTTP 模式** — 只开了 TUN 虚拟网卡，没开 HTTP/SOCKS 端口
4. **防火墙拦截** — Defender/Firewall 阻止了来自 git-bash 的本地回环连接（少见）
5. **GUI 跑了但核心实际已停** — verge-mihomo 进程驻留但内部状态异常

**用户需要操作**：打开 Clash Verge 窗口检查 → 确认核心状态绿色 → 确认系统代理已开启 → 确认 HTTP 混合端口已启用。

## 主动行为准则

当用户要求"检查网络"时，发现代理不通：
1. ✅ 不要只报告"代理不通没开"
2. ✅ 主动去找代理进程、端口、配置
3. ✅ 如果能启动代理服务就启动
4. ✅ 给出清晰的操作指令让用户去 GUI 里点开
5. ✅ 用户确认代理开了之后，测试并通过 `export http_proxy=...` 设置环境变量
