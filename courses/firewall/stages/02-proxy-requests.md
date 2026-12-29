---
order: 2
id: proxy-requests
title: Proxy web requests
difficulty: easy
extension: base
estimate: 25
concepts:
  - reverse proxy
  - http.client
  - redirects
test: test_02_proxy_requests.py
hints:
  - Use `urllib.parse.urlparse(upstream_url)` to split scheme, hostname, and port.
  - Prefer `http.client.HTTPConnection` over `urllib.request` because `http.client` does **not**
    follow `301`/`302` redirects automatically.
  - Remember to forward `self.path` (which includes the query string), request headers, and the
    request body read from `Content-Length`.
ref_files:
  - app/main.py
check:
  question: Why does a reverse proxy typically avoid letting `urllib.request` automatically follow
    upstream `302` redirects?
  options:
    - HTTP redirects are always malicious
    - The client browser needs to see the redirect itself (and avoid exposing internal upstream URLs
      or SSRF loops)
    - "`urllib` does not support GET requests"
  answer: 1
  explanation: Forwarding raw 3xx status and headers preserves client URL semantics and avoids
    accidentally requesting internal redirect targets.
---

A firewall only protects traffic that flows through it. Before adding any security rules,
build a faithful **HTTP reverse proxy** that forwards requests to `--upstream` and relays the
upstream's response back to the client.

## Your task

For every path other than `/__health`:

- Forward the HTTP method (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS`),
  path **with query string**, headers, and body to `--upstream`.
- Return the upstream's **exact** status code (including `201`, `302`, `404`, `500`), headers,
  and response body bytes.
- Do **not** follow redirects inside the proxy — pass `301`/`302` and `Location` straight back
  to the caller.

## Why `http.client` beats `urllib.request` here

High-level HTTP clients try to be "helpful": they follow redirects, decompress gzip bodies,
rewrite status codes, or raise exceptions on `4xx`/`5xx`. A reverse proxy wants none of that.
`http.client.HTTPConnection` gives you the exact status, headers, and raw bytes returned by
the origin.

## Step by step

1. Parse `--upstream` with `urllib.parse.urlparse`.
2. Read the incoming body using `int(self.headers.get("Content-Length", "0"))`.
3. Open `http.client.HTTPConnection(host, port, timeout=5.0)` and call
   `conn.request(self.command, self.path, body=body or None, headers=fwd_headers)`.
4. Write the response status, headers, updated `Content-Length`, and body back to `self.wfile`.
5. Keep `GET /__health` handled locally so it never reaches upstream.

## Try it yourself

Start Python's built-in file server as a quick upstream in one terminal:

```bash
python3 -m http.server 9000
```

Then run your firewall and request through it:

```bash
python -m app.main --listen 8080 --upstream http://127.0.0.1:9000
curl -i http://127.0.0.1:8080/
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Dropping the query string** — forwarding `urlsplit(self.path).path` instead of `self.path` strips `?page=2&sort=name`.
- **Rewriting `Host` incorrectly** — set `Host` to the upstream's `netloc` (e.g. `127.0.0.1:9000`).
- **Forgetting to close `conn`** — always close the upstream connection in a `finally` block.
