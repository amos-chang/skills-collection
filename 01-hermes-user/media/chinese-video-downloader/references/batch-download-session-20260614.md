# Batch Download Session — 2026-06-14

## Channel
- **UID**: 3706952041368548
- **Videos**: 32 (confirmed via `--flat-playlist --print %(playlist_index)s`)
- **URL**: `https://space.bilibili.com/3706952041368548/video`

## Script
Written to `C:\Users\Amos\Videos\bilibili\3706952041368548\download_32.py`

Approach: `--playlist-start N --playlist-end M` with batch size 10.

Key parameters:
- `--limit-rate 2M`
- `--sleep-requests 3 --sleep-interval 5 --max-sleep-interval 15`
- `--download-archive archive.txt`
- `--output "%(playlist_index)02d-%(title)s.%(ext)s"`
- `--write-info-json`

## Batch 1 Result (videos 1-10)
- **Status**: ✅ Completed
- **Output**: ~80MB total, files named `01-...mp4` through `10-...mp4`
- **Notes**: Merging and cleanup worked correctly (yt-dlp merged .f30280 + .f30077 into single mp4)
- **Archive**: archive.txt recorded all 10

## Batch 2 Failure (videos 11-20)
- **Status**: ❌ Timeout (exit 124, subprocess.TimeoutExpired)
- **Cause**: 600s per-batch timeout not enough for 10 large videos
- **Mitigation**: archive.txt preserves batch 1 progress; cron at 2am will resume from video 11

## Cron Job
- **Name**: bilibili-batch-download
- **Schedule**: `0 2 * * *` (daily 2am)
- **Repeat**: 30 times
- **Action**: Check archive count, if < 32 run script in background via `cmd.exe /c "C:\Users\Amos\...\python.exe C:\Users\Amos\...\download_32.py"`

## File Writing Quirk
Scripts written by `execute_code` sandbox or `write_file` tool do NOT persist to the Windows filesystem (sandbox isolation). Workaround: write via terminal to WSL2 path (`/mnt/c/Users/...`) using `python3 -c` inline script, then `cp` to target.

## Key Lessons
1. 600s per-batch timeout is too tight for 10 videos — use 900s or remove timeout
2. `--download-archive` + daily cron is a reliable continuation pattern
3. `cmd.exe /c` wrapper is required when running Windows Python from WSL2 bash (MSYS path mangling)
