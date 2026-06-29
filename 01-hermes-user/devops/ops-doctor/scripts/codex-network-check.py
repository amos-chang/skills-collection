#!/usr/bin/env python3
"""
Codex 网络连通性检测脚本 — 被 ops-doctor cron 定时调用。

工作原理：
1. 向 Google 发一个 HEAD 请求（10秒超时）
2. 判断是否收到 200/301/302 响应
3. 输出 JSON 格式结果，同时写入日志

输出格式：
  {"skill": "codex_network_check", "status": "OK"|"FAIL", "timestamp": "...", "details": "..."}

依赖：Python3, curl（若 curl 不可用会走 urllib fallback）

注意：这个脚本跑在主机上（不在 Codex 沙箱内），测的是主机本身能否联网。
要测 Codex 沙箱内部网络，需在 CodexSandboxOffline 用户上下文中执行。
"""

import subprocess
import time
import json
import os
from pathlib import Path


def test_network():
    """返回 (ok: bool, detail: str)"""
    try:
        result = subprocess.run(
            ["curl", "-I", "https://google.com"],
            capture_output=True, text=True, timeout=10
        )
        output = result.stdout.lower()
        if "200" in output or "302" in output or "301" in output:
            return True, "reachable"
        else:
            return False, f"no valid http response: {output[:100]}"
    except FileNotFoundError:
        # curl not available, fallback to Python urllib
        try:
            import urllib.request
            r = urllib.request.urlopen("https://google.com", timeout=10)
            return r.status in (200, 301, 302), f"HTTP {r.status}"
        except Exception as e:
            return False, str(e)
    except Exception as e:
        return False, str(e)


def run():
    ok, detail = test_network()
    result = {
        "skill": "codex_network_check",
        "status": "OK" if ok else "FAIL",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "details": detail
    }
    # Append to log
    log = Path(__file__).parent / "codex_network.log"
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run()
