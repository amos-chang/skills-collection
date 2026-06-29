#!/usr/bin/env python3
"""
Bilibili batch downloader — anti-ban strategy for large playlists.
Usage: python bilibili-batch-download.py

Edit the CONFIG section below before running.
Run from terminal (background=true) — NOT execute_code sandbox.
"""

import subprocess
import time
import random
import os
import sys

# ============================================================
# CONFIG — edit these
# ============================================================

PLAYLIST_URL = "https://space.bilibili.com/40443579/lists/5603209?type=season"
OUTPUT_DIR = r"C:\Users\Amos\Videos\bilibili"
COOKIES_FILE = r"C:\Users\Amos\bili_cookies.txt"
ARCHIVE_FILE = os.path.join(OUTPUT_DIR, "download_archive.txt")
YTDLP_PYTHON = r"C:\Users\Amos\AppData\Local\hermes\hermes-agent\.venv\Scripts\python.exe"

BATCH_SIZE = 12          # Videos per batch
SLEEP_BETWEEN_VIDEOS = 45  # Seconds between individual videos
SLEEP_BETWEEN_BATCHES = 300  # Seconds (5 min) between batches
RATE_LIMIT = "2M"        # Max download speed

# Playlist range: set START=1, END=0 for all
PLAYLIST_START = 1
PLAYLIST_END = 0         # 0 = download all

# ============================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_playlist_ids():
    """Fetch all video IDs from playlist (flat, no cookies needed)."""
    cmd = [
        YTDLP_PYTHON, "-m", "yt_dlp",
        "--flat-playlist",
        "--print", "%(id)s",
    ]
    if PLAYLIST_END and PLAYLIST_END > 0:
        cmd += ["--playlist-end", str(PLAYLIST_END)]
    cmd.append(PLAYLIST_URL)

    env = os.environ.copy()
    env["HTTP_PROXY"] = ""
    env["HTTPS_PROXY"] = ""

    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
    ids = [l.strip() for l in r.stdout.strip().split("\n") if l.strip()]
    return ids[PLAYLIST_START-1:]  # 0-index from playlist_start

def load_archive():
    """Load already-downloaded video IDs from archive file."""
    if not os.path.exists(ARCHIVE_FILE):
        return set()
    with open(ARCHIVE_FILE, "r") as f:
        return set(line.strip().split(" ")[1] for line in f if line.strip())

def download_batch(video_ids, archive):
    """Download a batch of videos. Returns set of newly downloaded IDs."""
    ids_to_dl = [vid for vid in video_ids if vid not in archive]
    if not ids_to_dl:
        print(f"  All {len(video_ids)} videos already downloaded, skipping.")
        return set()

    urls = [f"https://www.bilibili.com/video/{vid}" for vid in ids_to_dl]

    cmd = [
        YTDLP_PYTHON, "-m", "yt_dlp",
        "--cookies", COOKIES_FILE,
        "--download-archive", ARCHIVE_FILE,
        "--limit-rate", RATE_LIMIT,
        "-o", os.path.join(OUTPUT_DIR, "%(playlist_index)03d-%(title)s.%(ext)s"),
        "--sleep-interval", str(SLEEP_BETWEEN_VIDEOS),
        "--max-sleep-interval", str(SLEEP_BETWEEN_VIDEOS + 15),
        "--no-overwrites",
    ] + urls

    env = os.environ.copy()
    env["HTTP_PROXY"] = ""
    env["HTTPS_PROXY"] = ""

    print(f"  Downloading {len(ids_to_dl)} videos...")
    print(f"  Command: {' '.join(cmd[:8])} ... ({len(urls)} URLs)")
    sys.stdout.flush()

    start = time.time()
    r = subprocess.run(cmd, env=env, timeout=BATCH_SIZE * 300 + SLEEP_BETWEEN_VIDEOS * len(ids_to_dl) + 60)
    elapsed = time.time() - start

    if r.returncode == 0:
        print(f"  ✓ Batch done in {elapsed:.0f}s")
        # Re-read archive to get newly saved IDs
        new_archive = load_archive()
        return new_archive - archive
    else:
        print(f"  ✗ Batch failed (exit={r.returncode})")
        return set()

def main():
    print(f"=== Bilibili Batch Downloader ===")
    print(f"Playlist: {PLAYLIST_URL}")
    print(f"Output: {OUTPUT_DIR}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Sleep between videos: {SLEEP_BETWEEN_VIDEOS}s")
    print(f"Sleep between batches: {SLEEP_BETWEEN_BATCHES}s ({SLEEP_BETWEEN_BATCHES/60:.0f} min)")
    print(f"Rate limit: {RATE_LIMIT}")
    print()

    # Check prerequisites
    if not os.path.exists(COOKIES_FILE):
        print(f"ERROR: Cookies file not found: {COOKIES_FILE}")
        print("Export cookies from browser (get cookies.txt extension) and save as bili_cookies.txt")
        return 1

    # Get playlist
    print("Fetching playlist...")
    all_ids = get_playlist_ids()
    total = len(all_ids)
    print(f"Total videos to download: {total}")
    if total == 0:
        print("ERROR: No videos found in playlist.")
        return 1

    # Load archive (skip already downloaded)
    archive = load_archive()
    remaining = [vid for vid in all_ids if vid not in archive]
    print(f"Already downloaded: {len(all_ids) - len(remaining)}")
    print(f"Remaining: {len(remaining)}")
    print()

    if not remaining:
        print("All videos already downloaded!")
        return 0

    # Batch loop
    batches = [remaining[i:i+BATCH_SIZE] for i in range(0, len(remaining), BATCH_SIZE)]
    total_batches = len(batches)

    for batch_num, batch in enumerate(batches, 1):
        print(f"[Batch {batch_num}/{total_batches}] {len(batch)} videos, {len(remaining) - (batch_num * BATCH_SIZE)} remaining")
        sys.stdout.flush()

        downloaded = download_batch(batch, archive)
        archive |= downloaded

        if batch_num < total_batches:
            sleep_time = SLEEP_BETWEEN_BATCHES + random.randint(-30, 30)
            print(f"  Sleeping {sleep_time}s before next batch...\n")
            time.sleep(sleep_time)

    # Final summary
    final_archive = load_archive()
    print(f"\n=== COMPLETE ===")
    print(f"Total downloaded: {len(final_archive)}")
    print(f"Not downloaded: {total - len(final_archive)}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
