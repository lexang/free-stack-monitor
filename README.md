# $0 Website Monitor — deploy package (Free Stack Tested ep.02)

Zero-dependency Python web service. Monitors https://aigongjuping.wuqiongyun.top/
every 5 minutes (2 consecutive failures = DOWN alert, logged + shown on status page).

## Endpoints
- `GET /` — status page: target, UP/DOWN, last HTTP code + latency, check count, alerts
- `GET /health` — `ok` (Railway healthcheck)

## Deploy on Railway
1. New Project → Deploy from GitHub repo (or `railway up` from this folder).
2. No build settings needed: `railway.json` sets start command + healthcheck.
   `Procfile` is included as fallback. `requirements.txt` is intentionally empty.
3. Settings → Networking → Generate Domain to get a public URL.
4. Optional env vars: `TARGET_URL` (default https://aigongjuping.wuqiongyun.top/),
   `CHECK_INTERVAL` seconds (default 300). `PORT` is provided by Railway.

## Run locally
```bash
PORT=8080 python3 app.py
curl localhost:8080/health   # ok
curl localhost:8080/         # status page
```

## Honest limits (as stated in the video)
- State is in-memory: restarts reset counters/history (design used Upstash/Aiven for persistence).
- Alerts are logged/shown, no webhook/email wired yet.
- Railway $5 trial runs 30 days; after that the restricted free tier applies.
