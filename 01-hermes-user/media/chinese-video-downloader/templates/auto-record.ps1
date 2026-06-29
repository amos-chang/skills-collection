param([string]$Channel = "")

$SCRCPY = "D:\scrcpy\scrcpy-win64-v3.2\scrcpy.exe"
$OUT_DIR = "D:\videos"

if ($Channel -eq "") {
    Write-Host "Usage: .\auto-record.ps1 ChannelName" -ForegroundColor Cyan
    exit
}

$durations = @(187, 176, 150, 194, 135, 125, 83, 87, 161, 93, 291, 127)
$totalSec = ($durations | Measure-Object -Sum).Sum
$bufferPerVid = 8
$estTotal = $totalSec + $durations.Count * $bufferPerVid
$totalMinutes = [math]::Round($estTotal / 60)

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$raw = "$OUT_DIR\raw_${ts}_$Channel.mp4"
$null = New-Item -ItemType Directory $OUT_DIR -Force

$endTime = (Get-Date).AddSeconds($estTotal)

Write-Host "================================" -ForegroundColor Cyan
Write-Host " $Channel" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host " Video time: $([math]::Floor($totalSec/60))m $($totalSec%60)s"
Write-Host " Auto-stop after: ~${totalMinutes} min"
Write-Host " Output: $raw"
Write-Host ""
Write-Host "Phone ready? Press ENTER to start..."
$null = Read-Host

$proc = Start-Process -FilePath $SCRCPY -ArgumentList @(
    "--record", $raw,
    "--capture-orientation=0",
    "--max-size=720",
    "--video-bit-rate=1.5M",
    "--no-audio",
    "--no-window"
) -PassThru -NoNewWindow

$startTime = Get-Date
$endTime = $startTime.AddSeconds($estTotal)
Write-Host ""
Write-Host "Recording... auto-stop at $($endTime.ToString('HH:mm:ss'))" -ForegroundColor Green

$remaining = $estTotal
while ($remaining -gt 0) {
    $elapsed = [math]::Round(((Get-Date) - $startTime).TotalSeconds)
    $remaining = $estTotal - $elapsed
    if ($remaining -le 0) { break }
    $sleep = [math]::Min(30, $remaining)
    Start-Sleep $sleep
}

Write-Host ""
Write-Host "Stopping..." -ForegroundColor Yellow
$proc.CloseMainWindow()
Start-Sleep 3
if (-not $proc.HasExited) { $proc.Kill() }

$actualMin = [math]::Round(((Get-Date) - $startTime).TotalMinutes)
Write-Host ""
Write-Host "Done! $actualMin min recorded" -ForegroundColor Green
Write-Host "File: $raw"
