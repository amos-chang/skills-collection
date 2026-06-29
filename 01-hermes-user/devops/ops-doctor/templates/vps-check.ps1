# Usage:
#   .\vps-check.ps1
# Or if execution policy blocks:
#   powershell.exe -ExecutionPolicy Bypass -File .\vps-check.ps1
#
# Edit $ip below to target a different VPS/server.

$ip="192.227.219.253"

Write-Host ""
Write-Host ("=" * 44)
Write-Host "          VPS 连通性检测报告"
Write-Host ("=" * 44)
Write-Host ("检测目标: " + $ip)
Write-Host ("检测时间: " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss"))
Write-Host ("=" * 44)
Write-Host ""

Write-Host "===== 1. TCP/22 端口测试 ====="
$tcpResult = Test-NetConnection $ip -Port 22 -WarningAction SilentlyContinue
Write-Host ("TCP 22 连通: " + $tcpResult.TcpTestSucceeded)
if ($tcpResult.TcpTestSucceeded) {
    Write-Host ("远程地址: " + $tcpResult.RemoteAddress.IPAddressToString)
}
Write-Host ""

Write-Host "===== 2. Ping 测试 (4次) ====="
ping $ip -n 4
Write-Host ""

Write-Host "===== 3. 路由追踪 ====="
tracert $ip
Write-Host ""

Write-Host "===== 4. DNS 反向解析 ====="
try {
    $hostEntry = [System.Net.Dns]::GetHostEntry($ip)
    Write-Host ("反向解析: " + $hostEntry.HostName)
} catch {
    Write-Host "反向解析: 无记录"
}
Write-Host ""

Write-Host ("=" * 44)
Write-Host "              检测完毕"
Write-Host ("=" * 44)
