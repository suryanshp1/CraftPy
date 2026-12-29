---
order: 7
id: http-429-server
title: HTTP 429 middleware server
difficulty: hard
extension: base
estimate: 35
concepts:
- ThreadingHTTPServer
- threading.Lock
- HTTP 429 Too Many Requests
- Retry-After & X-RateLimit headers
test: test_07_http_429_server.py
hints:
- Subclass `http.server.ThreadingHTTPServer` with `allow_reuse_address = True` and `daemon_threads = True`, attaching your shared `limiter` instance to the server object.
- Always read the wall-independent clock with `time.monotonic()` inside the request handler, and guard `limiter.check(...)` with `threading.Lock()` so concurrent requests cannot race past the limit.
- "Set `Retry-After` on 429 responses as an integer number of seconds with a minimum of `1`: `max(1, math.ceil(retry_after - 1e-9))`."
ref_files:
- app/main.py
check:
  question: Why must the HTTP server use `time.monotonic()` instead of `time.time()`?
  options:
  - "`time.monotonic()` runs 100x faster on Linux"
  - "`time.monotonic()` never jumps backwards during NTP clock adjustments"
  - "`time.time()` only returns integer seconds"
  answer: 1
  explanation: Wall-clock adjustments from NTP or DST can move `time.time()` backwards, stalling refills or breaking window deltas; `time.monotonic()` strictly advances.
---

Simulators verify math; real servers face concurrent clients arriving over TCP at the exact
same microsecond. In this stage you wrap your limiter algorithms in a thread-safe HTTP/1.1
server built with Python's standard library `http.server`, returning RFC 6585 **`429 Too Many
Requests`** responses with standard rate-limit headers.

## Your task

Implement the `serve` subcommand:

```bash
python -m app.main serve --port <P> --algo <algo> [--capacity C] [--refill R] [--limit N] [--window W] [--rate R] [--ttl T]
```

Bind to `127.0.0.1:<P>` using `ThreadingHTTPServer`. For every HTTP request (`GET`, `POST`,
`PUT`, `DELETE`):

1. **Client key**: use the stripped `X-API-Key` header if non-empty, otherwise fall back to
   `self.client_address[0]` (the client IP address).
2. **Normalized path**: strip any query string using `urllib.parse.urlsplit(self.path).path`.
3. **Allowed (`200 OK`)**:
   - Headers: `Content-Type: application/json`, `X-RateLimit-Limit: <int>`, `X-RateLimit-Remaining: <int>`
   - Body: `{"ok": true, "path": "<path>", "key": "<key>", "cost": 1}`
4. **Denied (`429 Too Many Requests`)**:
   - Headers: `Content-Type: application/json`, `X-RateLimit-Limit: <int>`, `X-RateLimit-Remaining: 0`, `Retry-After: <int >= 1>`
   - Body: `{"error": "rate_limited", "retry_after": <float>}`

With `--limit 5` and 20 simultaneous requests sharing one `X-API-Key`, **exactly 5** must
return `200` and **exactly 15** must return `429`.

## What you need to know

`ThreadingHTTPServer` spawns a thread per incoming connection. Without a `threading.Lock`
around the read-modify-write inside `limiter.check()`, two threads can both read `count = 4`,
both think they fit under `limit = 5`, and both succeed — leaking past your quota under
burst load.

HTTP `Retry-After` (RFC 9110 / RFC 6585) expects delay-seconds as a non-negative integer.
Rounding fractional delays up with `max(1, math.ceil(retry_after - EPS))` guarantees clients
never retry too early (nor spin on `Retry-After: 0`).

## Step by step

1. Add a `serve` subparser with `--port`, `--algo`, and the algorithm flags.
2. Subclass `ThreadingHTTPServer` to hold `limiter` (and `rules` for Stage 8), setting `allow_reuse_address = True` and `daemon_threads = True`.
3. Implement `BaseHTTPRequestHandler` routing `do_GET`, `do_POST`, `do_PUT`, and `do_DELETE` to `_handle()`.
4. Extract `key`, `path`, and `now = time.monotonic()`, then call `server.limiter.check(key, now, cost=1.0)`.
5. Serialize JSON cleanly with an explicit `Content-Length` header and `Connection: close`.
6. Silence noisy per-request logs in `log_message()` and install `SIGTERM`/`SIGINT` handlers for clean shutdown.

## Try it yourself

```bash
python -m app.main serve --port 8080 --algo token-bucket --capacity 2 --refill 0.5 &
curl -i -H "X-API-Key: demo" http://127.0.0.1:8080/items
curl -i -H "X-API-Key: demo" http://127.0.0.1:8080/items
curl -i -H "X-API-Key: demo" http://127.0.0.1:8080/items
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using single-threaded `HTTPServer` or forgetting `threading.Lock`** — a single-threaded server stalls under slow clients, and an unlocked `ThreadingHTTPServer` fails the concurrency test.
- **Omitting `Content-Length` with `HTTP/1.1`** — keep-alive clients will hang waiting to know where the JSON response ends.
- **Sending `Retry-After: 0.42` or `0`** — the header must be an integer `>= 1`. Put the precise float inside the JSON body (`"retry_after"`).
