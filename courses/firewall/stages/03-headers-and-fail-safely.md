---
order: 3
id: headers-and-fail-safely
title: Clean up headers and fail safely
difficulty: medium
extension: base
estimate: 30
concepts:
  - hop-by-hop headers
  - X-Forwarded-For
  - 502 Bad Gateway
test: test_03_headers_and_fail_safely.py
hints:
  - "RFC 9110 defines hop-by-hop headers: `connection`, `keep-alive`, `proxy-authenticate`,
    `proxy-authorization`, `te`, `trailers`, `transfer-encoding`, `upgrade` — plus any header name
    listed inside the `Connection` header value itself."
  - "Strip hop-by-hop headers in **both** directions: before forwarding to upstream AND before
    returning the response to the client."
  - 'Catch `(OSError, http.client.HTTPException, TimeoutError)` around the upstream call and respond
    with `502 Bad Gateway` and a safe JSON body like `{"error": "bad_gateway"}`.'
ref_files:
  - app/main.py
check:
  question: Why must a proxy strip hop-by-hop headers like `Connection` and `Transfer-Encoding` when
    forwarding?
  options:
    - They apply only to one TCP hop between two neighbors, not end-to-end across a proxy
    - They are forbidden by HTTP/1.1 on localhost
    - They always contain user passwords
  answer: 0
  explanation: Forwarding stale hop-by-hop headers breaks framing between the proxy and upstream and
    enables request smuggling bugs.
---

A naive proxy leaks transport-level headers across network boundaries and crashes with ugly
tracebacks when the backend restarts. In this stage you harden the proxy layer itself.

## Your task

1. **Strip hop-by-hop headers** on both requests (to upstream) and responses (to client):
   - Standard list: `Connection`, `Keep-Alive`, `Proxy-Authenticate`, `Proxy-Authorization`,
     `TE`, `Trailers`, `Transfer-Encoding`, `Upgrade`.
   - Dynamic list: any comma-separated header names listed inside the `Connection` header
     (for example, `Connection: X-Custom-Hop` means `X-Custom-Hop` must also be stripped).
2. **Set `X-Forwarded-For`** on requests sent to upstream:
   - Append the client IP (`self.client_address[0]`).
   - If the client already sent `X-Forwarded-For: 203.0.113.9`, preserve it and append yours:
     `X-Forwarded-For: 203.0.113.9, 127.0.0.1`.
3. **Fail safely with `502 Bad Gateway`** if the upstream is down, refuses the connection, or
   times out. Return a valid JSON body such as `{"error": "bad_gateway"}`.

## Why stripping `Connection`-listed headers matters

Attackers can abuse a technique called **hop-by-hop header smuggling**: they send
`Connection: X-User-Role` to trick a careless proxy into stripping an internal auth header
before the request reaches the backend — or passing a proxy-only credential like
`Proxy-Authorization` straight to the app.

Always inspect `Connection` and remove every header it names in lowercase.

## Step by step

1. Write a `strip_hop_by_hop(headers)` helper that collects dynamic header names from
   `Connection` and filters out `HOP_BY_HOP_HEADERS | dynamic_hop`.
2. Call it on incoming request headers, then set `Host` to upstream `netloc` and update
   `X-Forwarded-For`.
3. Wrap the upstream connection in `try / except (OSError, http.client.HTTPException, TimeoutError)`
   and return `502 Bad Gateway`.
4. Call `strip_hop_by_hop` on the upstream response headers before sending them back.

## Try it yourself

Point `--upstream` at a port where nothing is listening:

```bash
python -m app.main --listen 8080 --upstream http://127.0.0.1:9999
curl -i http://127.0.0.1:8080/api/hello
```

You should get `HTTP/1.1 502 Bad Gateway` immediately instead of a hang or crash.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forwarding hop-by-hop headers** — strip `connection`, `keep-alive`, `proxy-authenticate`, `proxy-authorization`, `te`, `trailers`, `transfer-encoding`, `upgrade`, and any header named inside the `Connection` header in both directions.
- **Overwriting `X-Forwarded-For` instead of appending** — preserve any existing client chain and append the immediate peer IP rather than discarding prior proxies.
- **Leaking tracebacks on upstream failure** — catch connection/timeout errors and return a clean `502 Bad Gateway` JSON body instead of dropping the socket or exposing internals.
