# scribe-transcribe API Reference

Discovered during session 2026-06-22. All endpoints served by wx-dl.exe on port 2022.

## Base URL

```
http://127.0.0.1:2022
```

## Endpoints

### GET /api/status

Check service health. Returns version info and channel availability.

```python
import requests
r = requests.get("http://127.0.0.1:2022/api/status", timeout=5)
print(r.json())
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "channels": { "available": false },
    "version": "260507"
  },
  "msg": "ok"
}
```

`channels.available: false` is the normal idle state — it flips to `true` when a proxy client connects through port 2023.

### GET /api/task/list

List completed downloads. Accepts query params: `status`, `page`, `pageSize`.

```python
import requests
r = requests.get("http://127.0.0.1:2022/api/task/list?status=done&page=1&pageSize=20", timeout=5)
data = r.json()
print(f"Total: {data['data']['total']}")
for task in data['data']['list']:
    print(f"  [{task['id']}] {task['name']} ({task['progress']['downloaded']/1024/1024:.1f}MB)")
```

**Response shape:**
```json
{
  "code": 0,
  "msg": "成功",
  "data": {
    "list": [
      {
        "id": "string",
        "protocol": "http",
        "meta": {
          "req": { "url": "string", "labels": {"title": "string", "suffix": ".mp4/.mp3"} },
          "res": { "size": 13118149 },
          "opts": { "name": "filename", "path": "C:\\downloads" }
        },
        "status": "done",
        "progress": {
          "used": 4268135200,
          "speed": 3279537,
          "downloaded": 13118149
        },
        "createdAt": "2026-06-12T23:03:57.8072473+08:00",
        "updatedAt": "2026-06-12T23:04:02.1668909+08:00",
        "name": "视频标题.mp4"
      }
    ],
    "page": 1,
    "page_size": 20,
    "total": 16
  }
}
```

## Diagnostic Commands

### Check if service is running (Windows)
```powershell
netstat -ano | findstr 2022
```
Look for `LISTENING` on `127.0.0.1:2022`.

### Kill orphaned wx-dl.exe
Find PID from netstat output, then:
```powershell
taskkill /PID <PID> /F
```

## Known Behavior

- **No output in Hermes background process logs** — the Python wrapper's threaded stdout reader doesn't flush to Hermes process log. Always verify via API.
- **wx-dl.exe may persist after Python wrapper exits** — it's a separate Go process that can outlive its parent. Check via netstat.
- **Port 2022 can conflict** if `python main.py serve` is launched while wx-dl.exe is already running. Always check before starting.
