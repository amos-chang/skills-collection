# Terminal Corruption from `find` on WSL `/mnt/c/`

> Date: 2026-06-26
> Symptom: After running `find /mnt/c/Users/Amos ...` with broad matches, terminal output became garbled binary text and all subsequent commands failed.

## How It Happened

I was looking for Hermes config files on the user's Windows machine from within WSL:

```bash
find /mnt/c/Users/Amos -maxdepth 4 -iname "*rule*" -o -iname "*guard*" 2>/dev/null
```

While the find command technically completed (exit code 0), the output contained binary control characters interleaved with the expected text. Every subsequent terminal command also showed these artifacts. The terminal session was permanently corrupted.

## The Output Pattern

The garbled text looked like:
```
w\u0000s\u0000l\u0000:\u0000 \u0000�hKm0R \u0000l\u0000o\u0000c\u0000a\u0000l\u0000h\u0000o\u0000s\u0000t\u0000
```

This is null-byte-interleaved UTF-16 text from Windows system files being read as binary by find.

## Root Cause

WSL2 mounts Windows drives under `/mnt/c/` using DrvFs (a FUSE-based filesystem). When `find` traverses certain Windows system directories, it encounters:
- Named pipes and device files
- Reparse points and symbolic links
- NTFS junction points pointing back to the Windows system

These files, when read by `find` and printed to stdout, inject control characters into the terminal that corrupt the shell session state.

## Cascade Effects

The corrupted terminal then caused:
1. All subsequent `terminal()` commands to produce garbled output or time out
2. The `write_file` tool to fail (it shells out to bash internally)
3. Even simple commands like `ls` or `echo` to produce garbled output
4. This persisted across multiple terminal() calls — the session state was permanently damaged

## The Fix

There is no recovery within the same terminal session. The session state is permanently corrupted and must be discarded. Future terminal() calls will create new sessions automatically when the backend detects a corrupted state, but in this case the corruption persisted because the shell init scripts were re-sourcing into the same corrupted buffer.

**Workaround during a session:**
- Use `execute_code` (Python) instead of `terminal()` for file operations
- Python's `os.walk()` and `glob()` don't go through bash and aren't affected
- The Hermes `search_files` tool uses ripgrep, not find — it's safe

## Prevention

1. **Never** use `find` with broad patterns on `/mnt/c/` from WSL
2. Use `execute_code` with `os.walk()` or `glob()` for file discovery on Windows paths
3. Use the `search_files` tool (ripgrep-backed) — it doesn't go through bash
4. If you must use `find`, restrict depth (`-maxdepth 2`) and specific directories
5. The `write_file` tool also shells out through bash — for files with special characters, use Python's `open()` from `execute_code` instead
