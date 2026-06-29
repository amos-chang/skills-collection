# Windows Cronjob SSH Diagnostic Fallback Toolkit

## 场景

在 Windows cronjob 或沙箱环境中执行 SSH 连通性检查时，常见障碍：

1. **`sshpass` 未安装** — 无法通过 `-p` 传密码
2. **Terminal 工具输出乱码** — WSL/bash 输出 UTF-16LE 编码，夹杂 `\u0000` 空字节和 `Bash/Service/E_UNEXPECTED` 错误
3. **pip install 超时** — 无法动态安装 paramiko 等库

## 渐进式诊断武器库（按可靠性排序）

### Tier 1: 原始 TCP Socket（5 秒内，零依赖）

```python
import socket, time
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
try:
    s.connect(("192.227.219.253", 22))
    # 尝试读 SSH banner（2秒超时）
    s.settimeout(3)
    banner = s.recv(1024)
    if banner:
        print(f"SSH banner: {banner.decode()[:80]}")
    else:
        print("TCP connected but no SSH banner — daemon hung")
except socket.timeout:
    print("TCP connect TIMEOUT — port closed or firewalled")
except Exception as e:
    print(f"Error: {e}")
finally:
    s.close()
```

**信号解读：**
| TCP connect | Banner | 结论 |
|-------------|--------|------|
| ✅ 成功 | ✅ `SSH-2.0-...` | SSH 服务正常 |
| ✅ 成功 | ❌ 无/超时 | SSH 服务异常（进程挂死/未启动） |
| ❌ 超时 | N/A | 端口不通或 ISP 封锁 |

### Tier 2: Windows Native OpenSSH（15 秒）

当 WSL/bash SSH 不可用时，使用 Windows 原生 OpenSSH：

```python
import subprocess
ssh = r"C:\Windows\System32\OpenSSH\ssh.exe"
cmd = [
    ssh,
    "-o", "StrictHostKeyChecking=no",
    "-o", "ConnectTimeout=10",
    "-o", "BatchMode=yes",  # 不尝试交互式密码
    "root@192.227.219.253",
    "echo SSH_OK"
]
result = subprocess.run(cmd, capture_output=True, timeout=15)
# Banner exchange timeout → TCP 通但 SSH 不响应
# Permission denied → TCP + SSH 都通，只是缺密钥
# SSH_OK → 完全同通
```

### Tier 3: 密码认证（如需验证凭据）

用 SSH_ASKPASS + Popen 传密码（需要可用 `ssh` 二进制 + 可写临时文件）：

```python
# 1. 写入密码脚本
askpass = os.path.join(os.path.expanduser("~"), "ssh_askpass.sh")
with open(askpass, "w") as f:
    f.write("#!/bin/bash\necho 'PASSWORD'\n")
os.chmod(askpass, 0o755)

# 2. 通过环境变量注入
cmd = [
    "ssh", "-o", "StrictHostKeyChecking=no",
    "-o", "ConnectTimeout=10",
    "-o", "PreferredAuthentications=password",
    "root@IP", "echo SSH_OK"
]
result = subprocess.run(cmd, env={
    **os.environ,
    "SSH_ASKPASS": askpass,
    "DISPLAY": "dummy:0",
    "SSH_ASKPASS_REQUIRE": "force"
}, ...)
```

⚠️ 此方法在某些 Windows/MSYS2 环境中可能超时 — SSH_ASKPASS 协议依赖 DISPLAY/X11 变量，在纯控制台环境不可靠。

## 诊断决策树

```
需要检测 SSH 22 端口？
  │
  ├─ sshpass 可用？
  │   └─ YES → sshpass -p 'PW' ssh ...（最快路径）
  │
  └─ sshpass 不可用 →
      │
      ├─ Terminal 工具正常？
      │   └─ YES → 直接用 ssh（如果有密钥）或 fallback
      │
      └─ Terminal 工具乱码（UTF-16LE + Bash/Service/E_UNEXPECTED）→
          │
          ├─ 1. 原始 socket 测试（5s，判断端口通断 + SSH banner）
          │   └─ 不通 → 报"端口不通"
          │   └─ 通但无banner → 继续 Tier 2
          │
          └─ 2. Windows Native ssh.exe via execute_code（15s）
              └─ banner exchange timeout → ✅ 确诊：TCP通但SSH不响应
              └─ SSH_OK → ✅ SSH完全通，可执行后续操作
```

## 快速检测单行脚本

```python
# 一键输出：端口状态 + SSH 握手结果
import socket, subprocess
IP = "192.227.219.253"
# Step 1: TCP socket
s = socket.socket(); s.settimeout(8)
tcp = "TCP_OK" if s.connect_ex((IP, 22)) == 0 else "TCP_DOWN"
s.close()
# Step 2: Windows SSH
r = subprocess.run([r"C:\Windows\System32\OpenSSH\ssh.exe",
    "-o","StrictHostKeyChecking=no","-o","ConnectTimeout=8","-o","BatchMode=yes",
    f"root@{IP}","echo SSH_OK"], capture_output=True, timeout=12)
ssh = "SSH_OK" if b"SSH_OK" in r.stdout else ("AUTH_FAIL" if b"Permission denied" in r.stderr else "SSH_NO_RESPONSE")
print(f"{IP}:22 | TCP={tcp} | SSH={ssh}")
```
