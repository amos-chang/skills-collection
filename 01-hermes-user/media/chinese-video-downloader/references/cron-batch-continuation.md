# Cron-Based Batch Continuation Pattern for Bilibili Downloads

## Verified Working Flow (2026-06-14)

### Problem
Batch downloads of 30+ Bilibili videos in a single subprocess.run() call time out (yt-dlp with `--sleep-interval 5` takes >600s for 10 videos due to inter-video delays).

### Pattern
Split into daily cron-driven batches using `--download-archive`:

```
Day 1: Batch 1 (videos 1-10) → archive.txt marks 10 done
Day 2: Cron runs → reads archive → Batch 2 (11-20)
Day 3: Cron runs → reads archive → Batch 3 (21-30)
...
```

### Cron Job Config
```yaml
# In Hermes config or via cronjob tool:
# Schedule: 0 2 * * * (daily 2am)
# Repeat: 30 times (or until archive.txt shows all done)
```

The cron job checks archive.txt count before running. If all 32 are done, it skips and reports.

### Usage Pattern (space.bilibili.com UID)

```python
# Instead of playlist/lists/{ID} URLs, use:
url = "https://space.bilibili.com/{UID}/video"

# With playlist-start/playlist-end for range control:
cmd = [
    venv_py, "-m", "yt_dlp",
    "--cookies", cookies_file,
    "--download-archive", archive_file,
    "--playlist-start", str(start),
    "--playlist-end", str(end),
    "--output", os.path.join(output_dir, "%(playlist_index)02d-%(title)s.%(ext)s"),
    "--limit-rate", "2M",
    "--sleep-requests", "3",
    "--sleep-interval", "5",
    "--max-sleep-interval", "15",
    "--no-mtime",
    "--write-info-json",
    url
]
```

### Key Parameters for Reliability

| Parameter | Value | Reason |
|-----------|-------|--------|
| Batch size | 10 | 10 videos × ~45s sleep + download time ≈ fits in 600s timeout |
| Per-video sleep | 5s base + random 3-15s | Avoid rate limiting |
| Rate limit | 2M | Don't hammer Bilibili servers |
| Download archive | archive.txt | Resume-safe, works across cron runs |
| Playlist start/end | 1-indexed, sequential | Each cron run picks up where last left off |

### Script Writing Pitfall (Critical)

**Do NOT use execute_code's write_file to create the download script on Windows.** The sandbox filesystem does NOT persist to the actual Windows filesystem — the file will appear created (output says "bytes_written: X") but won't exist on disk.

**Correct approach:** Write the script via terminal by running Python inline:

```bash
# From WSL2 terminal, write to /mnt/c/Users/Amos/...:
python3 -c "
script = '''[python script content here]'''
with open('/mnt/c/Users/Amos/.../download_script.py', 'w') as f:
    f.write(script)
"
```

Then run via:
```bash
cmd.exe /c "C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe C:\Users\Amos\...\download_script.py"
```

### Timeout Handling

The first batch (videos 1-10) usually succeeds within 600s. The per-batch timeout must account for:
- Download time per video (~30-60s each for short clips)
- Sleep intervals between videos (5-15s each)
- Merge time at end (ffmpeg reformat)

For 10 videos: 600s timeout is marginal but usually works if individual videos are small.

### Archive Format

`archive.txt` uses yt-dlp's native format:
```
youtube [video_id] path/to/output.mp4
```

The cron continuation script reads archive.txt to count completed videos, then sets `--playlist-start` accordingly.
