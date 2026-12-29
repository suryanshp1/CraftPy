---
order: 1
id: health-checks
title: Respond to health checks
difficulty: very_easy
extension: base
estimate: 15
concepts:
- HTTP server
- health checks
- CLI flags
test: test_01_health_checks.py
hints:
- Use Python's built-in `http.server.ThreadingHTTPServer` and `BaseHTTPRequestHandler` so you can focus
  on firewall logic instead of low-level socket framing.
- 'In `do_GET`, check `urllib.parse.urlsplit(self.path).path == ''/__health''` and send `200`, `Content-Type:
  application/json`, and `Content-Length`.'
- '```python

  body = json.dumps({"status": "ok"}).encode("utf-8")

  self.send_response(200)

  self.send_header("Content-Type", "application/json")

  self.send_header("Content-Length", str(len(body)))

  self.end_headers()

  self.wfile.write(body)

  ```'
ref_files:
- app/main.py
check:
  question: What happens when a firewall rule order puts a broad ALLOW rule before a specific DENY rule?
  options:
  - Both rules average out
  - First-match evaluation allows traffic immediately, shadowing the DENY rule
  - The DENY rule always wins regardless of order
  answer: 1
  explanation: Firewall chains evaluate top-to-bottom on first match, so specific deny rules must precede
    broader allow rules.
---

Every reverse proxy and web application firewall (WAF) sits in front of real traffic, so load
balancers and orchestrators need a way to ask: *"are you alive and ready?"* without hitting the
application behind you.

In this course we stand on Python's standard library (`http.server` and `http.client`) with zero
external dependencies so we can focus on security architecture rather than parsing raw HTTP
bytes.

## Your task

Start an HTTP server bound to `127.0.0.1` on the port passed via `--listen`:

```bash
python -m app.main --listen 8080 --upstream http://127.0.0.1:9000
```

When a client sends `GET /__health`:

- Respond with status `200 OK`.
- Set `Content-Type: application/json` and an accurate `Content-Length`.
- Return JSON body `{"status": "ok"}`.
- Do **not** forward `/__health` to `--upstream`.

## Why local health checks matter

If `/__health` were forwarded to the backend app, a slow or crashed upstream would make the
load balancer kill the firewall itself — even when the firewall is healthy and able to serve
safe `502 Bad Gateway` errors or cached blocks. Keeping `/__health` local decouples proxy
liveness from upstream health.

## Step by step

1. Parse `--listen` and `--upstream` (already scaffolded in `app/main.py`).
2. Create a `BaseHTTPRequestHandler` subclass with a `do_GET` method.
3. Match `urlsplit(self.path).path == "/__health"` and reply `200` with `{"status": "ok"}`.
4. Start a `ThreadingHTTPServer(("127.0.0.1", args.listen), Handler)` and call `serve_forever()`.

## Try it yourself

```bash
python -m app.main --listen 8080 --upstream http://127.0.0.1:9000
curl -i http://127.0.0.1:8080/__health
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting `Content-Length`** — HTTP/1.1 clients wait for the body length or socket close.
- **Using `HTTPServer` instead of `ThreadingHTTPServer`** — single-threaded servers block when one client lingers.
- **Returning `text/plain`** — set `Content-Type: application/json` explicitly.

### WAF reverse-proxy pipeline

```text
HTTP request ─► /__health? ─► 200 {"status": "ok"} (local)
                     │
                     no ─► normalize & inspect ─► allow ─► forward to upstream
                                    │
                                  block ─► 403 + JSONL audit log
```
