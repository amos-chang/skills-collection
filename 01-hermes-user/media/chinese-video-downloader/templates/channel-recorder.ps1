<#
.SYNOPSIS
    Scrcpy 频道录制自动化脚本
.DESCRIPTION
    通过 scrcpy 投屏 + ADB 自动点击，录制手机微信视频号主页的视频。
    
    读取 JSON 配置 → 启动 scrcpy 录屏 → 遍历坐标点点击 → 
    等待视频播放 → 返回键（两次，以应对自动推荐）→ 录制完成后 ffmpeg 分割成独立文件
    
    注意：
    - 返回键按两次：微信视频号播完后会推荐相关视频，一次 back 不够
    - scrcpy 关闭用 CloseMainWindow() 而非 Kill()：否则 mp4 文件 moov atom 写不全
.PARAMETER Channel
    频道配置名（对应 configs\{Channel}.json）
.EXAMPLE
    .\channel-recorder.ps1 卢哥学调试
#>

param([string]$Channel = "")

$SCRCPY = "D:\scrcpy\scrcpy-win64-v3.2\scrcpy.exe"
$ADB = "D:\scrcpy\scrcpy-win64-v3.2\adb.exe"
$FFMPEG = "ffmpeg"
$CFG_DIR = "D:\scrcpy\scrcpy-win64-v3.2\configs"
$OUT_DIR = "D:\videos"

# 清理残留 scrcpy 进程
Get-Process "scrcpy*" -ErrorAction SilentlyContinue | Stop-Process -Force

# 用法提示
if ($Channel -eq "") {
    Clear-Host
    Write-Host "Usage: .\channel-recorder.ps1 ChannelName`n" -ForegroundColor Cyan
    Get-ChildItem "$CFG_DIR\*.json" -ErrorAction SilentlyContinue | % { Write-Host "  $($_.BaseName)" }
    exit
}

# 加载配置
$p = "$CFG_DIR\$Channel.json"
if (-not (Test-Path $p)) { Write-Host "Config not found: $p" -ForegroundColor Red; exit }
$cfg = Get-Content $p -Raw -Encoding UTF8 | ConvertFrom-Json
if ($cfg.PSObject.Properties.Name -notcontains "durations") { Write-Host "No durations in config" -ForegroundColor Red; exit }

$durs = [int[]]$cfg.durations
$cols = [int[]]$cfg.columns
$rows = [int[]]$cfg.rows
$vps = $cols.Count * $rows.Count  # 每屏视频数

$totalSec = ($durs | Measure-Object -Sum).Sum
$bufferPerVid = 5  # 3s 播放缓冲 + 2s 返回
$totalWait = $totalSec + $durs.Count * $bufferPerVid

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$raw = "$OUT_DIR\raw_${ts}_$Channel.mp4"
$null = New-Item -ItemType Directory $OUT_DIR -Force

Write-Host "================================" -ForegroundColor Cyan
Write-Host " $Channel - $($durs.Count) videos"
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Grid: $($cols.Count) cols x $($rows.Count) rows = $vps per screen"
Write-Host "~$( [math]::Round($totalWait/60) ) min`n"
Write-Host "Navigate to channel! Starting in 8s..." -ForegroundColor Yellow
Start-Sleep 8

# 启动 scrcpy 录屏
$proc = Start-Process -FilePath $SCRCPY -ArgumentList @(
    "--record", $raw,
    "--capture-orientation=0",
    "--max-size=720",
    "--video-bit-rate=1M",
    "--no-audio"
) -PassThru
Start-Sleep 3

try {
    for ($i=0; $i -lt $durs.Count; $i++) {
        $pos = $i % $vps
        $colIdx = $pos % $cols.Count
        $rowIdx = [math]::Floor($pos / $cols.Count)
        $x = $cols[$colIdx]; $y = $rows[$rowIdx]
        $dur = $durs[$i]; $wait = $dur + 3

        # 滚动（翻页）
        if ($pos -eq 0 -and $i -gt 0) {
            Write-Host "  --- Scroll ---" -ForegroundColor Yellow
            & $ADB shell input swipe 540 2000 540 500 400
            Start-Sleep 3
        }

        Write-Host "[$($i+1)/$($durs.Count)] Tap ($x,$y) ${dur}s" -ForegroundColor Green
        & $ADB shell input tap $x $y
        Start-Sleep 2
        
        # 进度显示
        $elapsed = 0
        while ($elapsed -lt $wait) {
            $rem = $wait - $elapsed
            $pct = [math]::Round($elapsed/$wait*100)
            $sleep = [math]::Min(15, $rem)
            Write-Host "  ${pct}% - ${rem}s left"
            Start-Sleep $sleep
            $elapsed += $sleep
        }

        # 返回键 × 2：微信视频号播完后会自动推荐，一次 back 不够
        Write-Host "  <- Back x2 (stop auto-play)" -NoNewline
        & $ADB shell input keyevent 4
        Start-Sleep 1
        & $ADB shell input keyevent 4
        Start-Sleep 2
        Write-Host ""
    }
    Write-Host "Recording done" -ForegroundColor Green
} finally {
    # 优雅关闭 scrcpy：先 CloseMainWindow() 让 scrcpy 写完 moov atom
    # 直接用 Kill() 会导致 mp4 文件烂尾（moov atom not found）
    if ($proc -and -not $proc.HasExited) {
        $proc.CloseMainWindow()
        Start-Sleep 2
        if (-not $proc.HasExited) { $proc.Kill() }
    }; Start-Sleep 2
}

# 分割原始录像
Write-Host "`nSplitting..." -ForegroundColor Yellow
$d = "$OUT_DIR\$Channel"; $null = New-Item -ItemType Directory $d -Force
$cum = 0.0
for ($i=0; $i -lt $durs.Count; $i++) {
    $dur = $durs[$i]
    $len = if ($i -eq $durs.Count-1) { $dur + 1 } else { $dur + 3 }
    $vidLen = $dur + 5  # dur + 3s 缓冲 + 2s 返回
    $num = "{0:D2}" -f ($i+1)
    $out = "$d\${Channel}_${num}.mp4"
    & $FFMPEG -y -ss $cum -i "`"$raw`"" -t $len -c copy "`"$out`"" 2>$null
    Write-Host "  [$num] -> $(Split-Path $out -Leaf)" -ForegroundColor Green
    $cum += $vidLen
    if (($i+1) % $vps -eq 0 -and ($i+1) -lt $durs.Count) { $cum += 3 }
}
Write-Host "Done! $OUT_DIR\$Channel" -ForegroundColor Green
