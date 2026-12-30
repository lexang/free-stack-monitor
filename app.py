#!/usr/bin/env python3
"""Free Stack Tested ep.02 — $0 website monitor, deployable edition.
Zero dependencies. Listens on $PORT (Railway sets it).
GET /       -> status page (last check results)
GET /health -> "ok"
Background thread checks TARGET_URL every CHECK_INTERVAL seconds (default 300).
"""
import os, time, threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone

TARGET = os.environ.get("TARGET_URL", "https://aigongjuping.wuqiongyun.top/")
INTERVAL = int(os.environ.get("CHECK_INTERVAL", "300"))
PORT = int(os.environ.get("PORT", "8080"))

state = {"target": TARGET, "status": "UNKNOWN", "last_ms": None,
         "last_code": None, "last_check": None, "checks": 0, "fails": 0,
         "consec_fails": 0, "alerts": [], "started": datetime.now(timezone.utc).isoformat()}
lock = threading.Lock()

def check_once():
    t0 = time.time()
    try:
        req = urllib.request.Request(TARGET, headers={"User-Agent": "FreeStackTested-Monitor/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            code = r.status
        ms = round((time.time() - t0) * 1000)
        ok = 200 <= code < 400
        err = None
    except Exception as e:
        code, ms, ok, err = None, round((time.time() - t0) * 1000), False, str(e)
    now = datetime.now(timezone.utc).isoformat()
    with lock:
        prev = state["status"]
        state.update(last_ms=ms, last_code=code, last_check=now)
        state["checks"] += 1
        if ok:
            if prev == "DOWN":
                state["alerts"].append(f"{now} ALERT RECOVERED {TARGET} HTTP {code} {ms} ms")
                print(state["alerts"][-1], flush=True)
            state["status"] = "UP"; state["consec_fails"] = 0
        else:
            state["fails"] += 1; state["consec_fails"] += 1
            if state["consec_fails"] >= 2 and prev != "DOWN":
                state["status"] = "DOWN"
                state["alerts"].append(f"{now} ALERT DOWN {TARGET} {err} after {ms} ms, 2 consecutive failures")
                print(state["alerts"][-1], flush=True)
        print(f"[{now}] {'UP' if ok else 'FAIL'} {TARGET} HTTP {code} {ms} ms", flush=True)
    return ok

def loop():
    while True:
        check_once()
        time.sleep(INTERVAL)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            body, ctype = b"ok", "text/plain"
        elif self.path == "/":
            with lock:
                s = dict(state)
            alerts = "<br>".join(s["alerts"][-10:]) or "none yet"
            html = f"""<!doctype html><title>Free Stack Tested — $0 Monitor</title>
<body style="font-family:monospace;background:#0b1220;color:#e6edf3;padding:2rem">
<h1>$0 Website Monitor</h1>
<p>Target: {s['target']}</p>
<p>Status: <b>{s['status']}</b> · last HTTP {s['last_code']} · {s['last_ms']} ms</p>
<p>Last check: {s['last_check']} · checks: {s['checks']} · fails: {s['fails']}</p>
<p>Interval: {INTERVAL}s · running since: {s['started']}</p>
<p>Alerts:<br>{alerts}</p>
<p>Built for Free Stack Tested ep.02. Zero dependencies, one Python file.</p></body>"""
            body, ctype = html.encode(), "text/html; charset=utf-8"
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    threading.Thread(target=loop, daemon=True).start()
    print(f"monitor listening on :{PORT}, target={TARGET}, interval={INTERVAL}s", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
