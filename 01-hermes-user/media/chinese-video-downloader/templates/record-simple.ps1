param([string]$Channel = "")

$SCRCPY = "D:\scrcpy\scrcpy-win64-v3.2\scrcpy.exe"
$OUT_DIR = "D:\videos"

if ($Channel -eq "") {
    Write-Host "Usage: .\record-simple.ps1 ChannelName" -ForegroundColor Cyan
    exit
}

$durations = @(187, 176, 150, 194, 135, 125, 83, 87, 161, 93, 291, 127)
$totalSec = ($durations | Measure-Object -Sum).Sum
$estTotal = $totalSec + 96

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$raw = "$OUT_DIR\raw_${ts}_$Channel.mp4"
$null = New-Item -ItemType Directory $OUT_DIR -Force

$endTime = (Get-Date).AddSeconds($estTotal)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  $Channel - Record Mode" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Total video time: $([math]::Floor($totalSec/60))m $($totalSec%60)s"
Write-Host "  Est real time: ~$([math]::Round($estTotal/60)) min"
Write-Host "  ETA if start now: $($endTime.ToString('HH:mm:ss'))"
Write-Host "  Output: $raw"
Write-Host ""
Write-Host "Phone ready? Press ENTER to start recording..." -ForegroundColor Yellow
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
$beeped = $false

Write-Host ""
Write-Host "Recording started! Tap videos one by one." -ForegroundColor Green
Write-Host "ETA: $($endTime.ToString('HH:mm:ss'))"

try {
    while ($true) {
        $elapsed = [math]::Round(((Get-Date) - $startTime).TotalSeconds)
        $remain = [math]::Max(0, $estTotal - $elapsed)
        $pct = [math]::Min(100, [math]::Round($elapsed / $estTotal * 100))
        $bar = "#" * [math]::Floor($pct / 5) + "-" * (20 - [math]::Floor($pct / 5))
        Write-Host "`r  [$bar] $pct%  ${elapsed}s / ${estTotal}s  left ${remain}s" -NoNewline

        if ($elapsed -ge $estTotal -and -not $beeped) {
            $beeped = $true
            Write-Host ""
            Write-Host ""
            Write-Host "Time up! All 12 videos should be done. Press Ctrl+C to stop." -ForegroundColor Magenta
            for ($i=0; $i -lt 3; $i++) {
                [Console]::Beep(800, 500)
                Start-Sleep 0.3
            }
        }
        Start-Sleep 5
    }
}
finally {
    Write-Host ""
    Write-Host "Stopping scrcpy..." -ForegroundColor Yellow
    $proc.CloseMainWindow()
    Start-Sleep 3
    if (-not $proc.HasExited) { $proc.Kill() }
    $actualMin = [math]::Round(((Get-Date) - $startTime).TotalMinutes)
    Write-Host ""
    Write-Host "Done! $actualMin min recorded" -ForegroundColor Green
    Write-Host "File: $raw"
    Write-Host "Send me the path and I will split it." -ForegroundColor Cyan
}
