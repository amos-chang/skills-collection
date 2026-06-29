# WSL2 网络诊断与代理接入

## 背景

该用户环境：WSL2（LAPTOP-*），代理（Clash Verge）跑在 Windows 宿主机上。

## WSL2 网络基础

- WSL2 有自己的虚拟网卡，`127.0.0.1` 指向 WSL2 自身，**不是** Windows 宿主机
- Windows 宿主机地址 = WSL2 默认网关 IP
  ```bash
  ip route show default
  # default via 172.27.224.1 dev eth0  ← 这个 IP 就是 Windows 宿主机
  ```
- 从 WSL2 访问 Windows 上的服务（代理、本地服务器），必须用网关 IP，不能用 `127.0.0.1`

## 代理接入

Clash Verge 核心进程（verge-mihomo）监听在 Windows 宿主机端口：

| 组件 | 端口 | 说明 |
|------|------|------|
| verge-mihomo | 7897 | Clash Verge 代理核心 HTTP 端口 |
| Clash 传统 | 7890 | 旧版 Clash 常用端口 |
| SOCKS | 1080 | 可选 |

**在 WSL2 中设置代理：**（替换 `<GATEWAY>` 为实际网关 IP）
```bash
export http_proxy=http://<GATEWAY>:7897
export https_proxy=http://<GATEWAY>:7897
export HTTP_PROXY=http://<GATEWAY>:7897
export HTTPS_PROXY=http://<GATEWAY>:7897
```

**验证代理连通性：**
```bash
# 快速测试代理是否有效
curl -s --connect-timeout 5 -x http://<GATEWAY>:7897 https://www.google.com -o /dev/null -w "%{http_code}"
# 返回 200 说明代理工作
```

**持久化到 WSL shell 配置：**
```bash
echo 'export http_proxy=http://172.27.224.1:7897' >> ~/.bashrc
echo 'export https_proxy=http://172.27.224.1:7897' >> ~/.bashrc
```
（注意：网关 IP 在 WSL 重启时可能变化，确认后再持久化）

## 从 WSL2 检查 Windows 宿主机上的代理状态

```bash
# 查 Clash 进程是否在 Windows 上运行
powershell.exe -Command "Get-Process | Where-Object { $_.ProcessName -match 'clash|verge|mihomo' } | Select-Object ProcessName, Id"

# 查端口监听
powershell.exe -Command "netstat -ano | findstr ':7897'"

# 查代理设置（系统级）
powershell.exe -Command "Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' | Select-Object ProxyEnable, ProxyServer"
```

## 网络不通时的诊断顺序

当 `curl https://www.baidu.com` 都超时时，说明 WSL2 网络整体有问题（不是代理问题）：

1. **先测直连：** `curl -s --connect-timeout 5 https://www.baidu.com -o /dev/null -w "%{http_code}"`
   - 超时 → WSL2 本身网络故障
   - 返回 200/301 → WSL2 网络正常，问题在海外访问

2. **确认代理环境变量：** `echo $http_proxy && echo $https_proxy`
   - 空 → 没设代理
   - 设了 `127.0.0.1` → 错误（应从 WSL2 用网关 IP）

3. **确认代理端口开放：** `timeout 3 bash -c 'echo "" > /dev/tcp/<GATEWAY>/7897' 2>&1`
   - 连不上 → Windows 上 Clash 没开或端口不同
   - 连上但 curl 超时 → 代理配置问题（模式不对、规则集问题）

4. **最终方案：** 让用户在 Windows 上检查 Clash Verge 是否运行、代理模式是否开启
