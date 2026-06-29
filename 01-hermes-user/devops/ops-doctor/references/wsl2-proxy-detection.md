# WSL2 环境下的 Clash Verge 代理检测

> 2026-06-27 创建。来源：用户要求检查网络，发现终端环境为 WSL2，Clash Verge 运行在 Windows 宿主机上。

## 环境确认

```bash
uname -a
# Linux LAPTOP-* 6.6.114.1-microsoft-standard-WSL2 #1 SMP ... x86_64 GNU/Linux
echo $HOME
# /home/amos  — 这是 WSL2 内部路径，不是 Windows 路径
```

## 端口发现过程

1. 先用 `curl --proxy http://127.0.0.1:7890` 测已知端口 → 全不通
2. 查 Windows 进程：`tasklist.exe | grep -i clash` → 发现 clash-verge.exe 和 verge-mihomo.exe
3. 用 PowerShell 查监听端口：`powershell.exe -Command "netstat -ano | findstr LISTENING"` → 发现 7897（mihomo）和 33331（Clash Verge API）
4. 用 `--proxy http://127.0.0.1:7897` 测试代理 → 端口 LISTENING 但连接被拒绝

## 关键发现

即使 netstat 显示端口 LISTENING，实际 TCP 连接可能仍被拒绝。说明：
- 进程在跑（PID 可见）
- 端口已绑定（netstat 显示 LISTENING）
- 但代理服务未就绪（TcpClient 连接被拒）

可能原因：mihomo 核心启动但代理模式未启用（系统代理开关关闭）、或防火墙拦截了 WSL2→Windows 的 localhost 连接。

## 从 WSL2 查询 Windows 进程和端口

```bash
# 查进程
tasklist.exe 2>/dev/null | grep -i clash

# 查端口
powershell.exe -Command "netstat -ano | findstr LISTENING"

# 关联 PID 和进程名
powershell.exe -Command "Get-Process -Id <PID> | Select ProcessName,Id"

# 测试端口连通性（PowerShell 方式）
powershell.exe -Command "try { $wc = New-Object System.Net.WebClient; $wc.Proxy = New-Object System.Net.WebProxy('http://127.0.0.1:7897'); $r = $wc.DownloadString('http://httpbin.org/ip'); Write-Output $r } catch { Write-Output $_.Exception.Message }"
```

## 陷阱

- WSL2 的 `127.0.0.1` 指向 WSL2 虚拟机内部，不是 Windows 宿主机。从 WSL2 访问 Windows 服务需要用 `localhost` 或 `127.0.0.1`（WSL2 自动映射 localhost 到 Windows），但某些配置下可能因 Windows 防火墙导致不通
- 从 WSL2 执行 `powershell.exe` 时，PowerShell 的 `$` 符号需要用 `\$` 转义（被 bash 解释）
