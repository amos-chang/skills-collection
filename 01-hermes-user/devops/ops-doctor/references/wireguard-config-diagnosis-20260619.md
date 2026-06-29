# WireGuard 配置诊断记录

**日期：** 2026-06-19
**VPS：** 192.227.219.253（ColoCrossing 美西）
**环境：** Windows + WSL2 + Hermes Agent（deepseek-v4-flash）

## 现场发现

### 配置文件状态

用户 `C:\Users\Amos\Documents\` 下有两个 WG 配置文件：

| 文件 | DNS | IPv6 | AllowedIPs | Keepalive | 状态 |
|------|-----|------|------------|-----------|------|
| wg0.conf | ✅ 1.1.1.1,1.0.0.1 | ✅ fd42:42:42::2/128 | 0.0.0.0/0 | ❌ 无 | 功能完整但缺保活 |
| wg1.conf | ❌ 缺 | ❌ | 0.0.0.0/1,128.0.0.0/1 | ✅ 25 | 有保活但缺 DNS → 连上会断网 |

用户贴的配置 = wg1.conf 的变体（缺 DNS + 无 IPv6）。用户可能不知道有 wg0.conf 这个更好的版本。

### 修复方案

用 wg0.conf（已有 DNS）+ 加上 `PersistentKeepalive = 25` 即可。

### WG 服务状态

- WireGuardManager 服务：✅ Running（后台托盘程序）
- 激活的隧道：❌ 无（未安装 tunnel service）
- wg0.conf / wg1.conf：均未注册为 tunnel service

## 测试限制

### 子 Agent VPN 测试

尝试用 delegate_task 隔离测试 WireGuard 连接：
- 子 agent 启动后因 VPN 连接导致 API 调用超时（600s timeout）
- 超时本身就是诊断证据——说明隧道成功连接但全路由导致断网
- 不能确定连接成功与否（无法区分"连接成功但断网"和"连接失败"）

### 写文件持久性问题

本次 session 中多次尝试写 .ps1 测试脚本均失败：
- `write_file`（MCP filesystem）：报告写入成功但文件实际不存在
- `execute_code` Python：沙箱隔离环境，不持久到真实文件系统
- `terminal()` Python heredoc：含 `&` 字符被 bash 检测为后台操作

## 结论

WireGuard 配置本身正确（wg0.conf），只是缺 `PersistentKeepalive`。未做实际连接测试——需要用户手动测试或从非受影响网络远程执行。
