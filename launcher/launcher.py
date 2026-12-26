#!/usr/bin/env python3
"""Native Messaging host that spawns Main.exe as the AI engine.

Browser extension connects via chrome.runtime.connectNative().
Message framing: 4-byte little-endian length + UTF-8 JSON.
"""
from __future__ import annotations
import json, struct, subprocess, sys, threading, queue
from pathlib import Path

HERE = Path(__file__).resolve()
MAIN_EXE = (HERE.parent.parent / "native" / "win-x64" / "Main.exe")

def read_msg():
    raw = sys.stdin.buffer.read(4)
    if len(raw) < 4:
        return None
    n = struct.unpack("=I", raw)[0]
    return json.loads(sys.stdin.buffer.read(n).decode("utf-8"))

def send_msg(obj):
    data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(struct.pack("=I", len(data)))
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()

def stream_proc(proc, req_id, q):
    try:
        for line in iter(proc.stdout.readline, b""):
            q.put({"id": req_id, "event": "token", "data": line.decode("utf-8", "ignore").rstrip("\n")})
    finally:
        q.put({"id": req_id, "event": "done"})

def main():
    if not MAIN_EXE.exists():
        send_msg({"event": "error", "code": "MAIN_EXE_NOT_FOUND", "message": str(MAIN_EXE)})
        return

    while True:
        msg = read_msg()
        if msg is None:
            break
        method = msg.get("method")
        rid = msg.get("id")

        if method == "hello":
            send_msg({"id": rid, "event": "hello", "capabilities": ["run", "stream"], "engine": "Main.exe", "path": str(MAIN_EXE)})
        elif method == "run":
            # one-shot: Main.exe <args...>, capture stdout
            args = msg.get("params", {}).get("args", [])
            try:
                r = subprocess.run([str(MAIN_EXE)] + list(args), capture_output=True, timeout=msg.get("params", {}).get("timeout", 120))
                send_msg({"id": rid, "event": "done", "stdout": r.stdout.decode("utf-8", "ignore"), "stderr": r.stderr.decode("utf-8", "ignore"), "exitCode": r.returncode})
            except subprocess.TimeoutExpired:
                send_msg({"id": rid, "event": "error", "code": "TIMEOUT"})
        elif method == "start":
            # long-running stream mode
            proc = subprocess.Popen([str(MAIN_EXE)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            q: queue.Queue = queue.Queue()
            threading.Thread(target=stream_proc, args=(proc, rid, q), daemon=True).start()
            while True:
                ev = q.get()
                send_msg(ev)
                if ev["event"] == "done":
                    break
        elif method == "shutdown":
            send_msg({"id": rid, "event": "bye"})
            break
        else:
            send_msg({"id": rid, "event": "error", "code": "UNKNOWN_METHOD", "message": str(method)})

if __name__ == "__main__":
    main()