# SSH "Connection timed out during banner exchange" — ISP DPI Shaping

## 发生时间
2026-06-19 18:00-19:00

## 环境
- **VPS**: 192.227.219.253（ColoCrossing 美西）, TCP/22
- **本地**: 宽带（公网IP 223.73.225.66）
- **凭据**: Root 密码可用，SSH 公钥已上传

## 症状

```
# nc 测试：TCP 连接正常
$ nc -zv -w 5 192.227.219.253 22
Connection to 192.227.219.253 22 port [tcp/ssh] succeeded!

# SSH 实际连接：banner exchange timeout
$ ssh -v root@192.227.219.253
...
debug1: Connecting to 192.227.219.253 [192.227.219.253] port 22.
debug1: connect to address 192.227.219.253 port 22: Connection timed out
ssh: connect to host 192.227.219.253 port 22: Connection timed out

# 偶尔不带 -v 会报不同信息
Connection timed out during banner exchange
Connection to 192.227.219.253 port 22 timed out
```

## 诊断逻辑

当同时满足以下条件时，**非** VPS 或凭据问题，而是 ISP 在 SSH 协议层面做深层包检测（DPI）+ 限速/丢包：

| 条件 | 结果 |
|------|------|
| Ping | ✅ 正常（200-300ms, 0%丢包） |
| nc TCP/22 | ✅ succeeded |
| SSH 完整握手 | ❌ timeout（50%-80% 概率） |
| 偶尔成功 | ✅ 可能（20-50% 概率，需20-60秒） |
| 切换到热点 | ✅ 秒通 |

## 与普通端口封锁的区别

| 特征 | 简单端口封锁 | DPI 协议层干扰 |
|------|-------------|---------------|
| nc TCP/22 | ❌ 不通 | ✅ 通 |
| Ping | ❌ 超时 / ✅ | ✅ 正常 |
| SSH banner exchange | N/A（TCP不通） | ❌ timeout |
| 偶尔成功 | ❌ 从不 | ✅ 有时能连（慢） |
| 切换热点 | ✅ 全通 | ✅ 全通 |

## 验证方法

对比宽带 vs 热点的 SSH 成功率：

```bash
# 宽带环境
for i in 1 2 3; do
  (timeout 30 ssh -o ConnectTimeout=10 root@HOST 'echo OK' 2>&1) &
done
wait

# 切到热点后再跑同样的命令
```

如果宽带 3 次中 1-2 次失败，热点 3 次全通 → **DPD 确认：DPI shaping**

## 处理方法

1. 这不是密码/密钥问题——凭据正确，只是连不上
2. 要么换热点连接
3. 要么改 SSH 端口为 443（WebSocket 伪装流量，绕 DPI）
4. 要么用 WireGuard 隧道（UDP 可能被不同策略处理）
5. 宽带时段性变化：晚间成功率高于凌晨
