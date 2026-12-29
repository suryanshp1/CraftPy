---
order: 14
id: connection-closure
title: Connection closure
difficulty: medium
extension: http-persistent-connections
estimate: 20
concepts:
  - Connection header
  - graceful close
test: test_14_connection_close.py
hints:
  - After parsing, check `headers.get("connection", "").lower() == "close"`.
  - "If the client asked to close, add `Connection: close` to the response, send it, then leave the
    loop so the `with connection:` block closes the socket."
ref_files:
  - app/main.py
---

Persistent connections need an exit. Either side can say "this is the last message" with the
`Connection: close` header.

## Your task

When a request contains `Connection: close`:

1. Respond normally, and include `Connection: close` in your response headers.
2. Close the TCP connection right after sending the response.

The tester sends one normal request, then a request with `Connection: close`, and checks that
your server closes the connection.

## How closing works

Closing a socket sends a **FIN** packet. The other side sees it as `recv()` returning `b""`.
This is the same signal your server already uses to notice that a client has left.

## Step by step

1. Check the request's `Connection` header.
2. Add `Connection: close` to the response when needed.
3. After `sendall`, break out of the request loop.

## Try it yourself

```bash
curl -v -H "Connection: close" http://localhost:4221/echo/bye
```

curl prints `Closing connection` at the end.

## Run the tests

```bash
python tester.py --all
```

## You built an HTTP server

Look at what your code does now: it parses requests, routes them, serves and stores files,
negotiates compression and manages connection lifetimes. That's the core of every web server.

Ideas for going further:

- Add `HEAD` requests and `405 Method Not Allowed`.
- Support `Transfer-Encoding: chunked` for bodies of unknown length.
- Rewrite the server with `asyncio` and compare throughput using a tool such as `oha` or `wrk`.
- Add an idle timeout so silent clients can't hold a thread forever.

## Common mistakes

- **Closing the socket without echoing `Connection: close`** — clients inspect the response header to know the connection won't be reused.
- **Returning before flushing/sending all response bytes** — use `conn.sendall(...)` before calling `conn.close()`.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `Connection header, graceful close`.
