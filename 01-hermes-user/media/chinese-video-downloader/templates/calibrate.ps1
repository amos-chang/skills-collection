<#
.SYNOPSIS
    Scrcpy 坐标校准工具
.DESCRIPTION
    通过 ADB 点击指定坐标，帮助校准手机屏幕上的视频缩略图位置。
    常用于 scrcpy 录屏前确定视频号主页网格行列的准确坐标。
.PARAMETER x
    水平坐标（像素）
.PARAMETER y
    垂直坐标（像素）
.EXAMPLE
    .\calibrate.ps1 180 380
    .\calibrate.ps1 540 830
    .\calibrate.ps1 900 1280
#>

param(
    [int]$x = -1,
    [int]$y = -1
)

$ADB = "D:\scrcpy\scrcpy-win64-v3.2\adb.exe"

if ($x -eq -1 -or $y -eq -1) {
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host " Scrcpy Calibration Tool" -ForegroundColor Cyan
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage: .\calibrate.ps1 X Y"
    Write-Host "Example: .\calibrate.ps1 180 380"
    Write-Host ""
    Write-Host "Common grid (1080p phone):"
    Write-Host "  Col 1: X=180   Col 2: X=540   Col 3: X=900"
    Write-Host "  Row 1: Y=380   Row 2: Y=830"
    Write-Host "  Row 3: Y=1280  Row 4: Y=1730"
    Write-Host ""
    Write-Host "Quick tests:"
    Write-Host "  .\calibrate.ps1 180 380"
    Write-Host "  .\calibrate.ps1 540 380"
    Write-Host "  .\calibrate.ps1 900 380"
    exit
}

& $ADB shell input tap $x $y
Write-Host "Tapped ($x, $y) - Did the phone react?" -ForegroundColor Green
