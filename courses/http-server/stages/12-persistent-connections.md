---
order: 12
id: persistent-connections
title: Persistent connections
difficulty: medium
extension: http-persistent-connections
estimate: 40
concepts:
- keep-alive
- request framing
- buffering
test: test_12_persistent.py
hints:
- 'Wrap the body of `handle_client` in a `while True:` loop: read a request, send a response, repeat.'
- When `recv` returns `b""` the client has closed the connection — return from the handler.
- If one `recv` returns the end of one request *and* the start of the next, keep the extra bytes in a
  buffer and use them when you parse the next request.
- "```python\ndef handle_client(connection):\n    buffer = b\"\"\n    with connection:\n        while\
  \ True:\n            request = read_request(connection, buffer)  # returns leftover bytes too\n    \
  \        if request is None:\n                return\n            method, path, headers, body, buffer\
  \ = request\n            connection.sendall(route(method, path, headers, body))\n```"
ref_files:
- app/main.py
---

Opening a TCP connection takes a network round trip (plus more for TLS). HTTP/1.1 therefore
keeps connections open by default, so a browser can load a page, its CSS and its images over
the same connection.

## Your task

Keep the connection open after sending a response and handle the next request on it. The
tester sends three requests, one after another, on a single connection.

## Persistent connections in HTTP/1.1

In HTTP/1.0, the server closed the connection after every response. HTTP/1.1 made
**persistent connections** the default: the connection stays open until one side decides to
close it.

This only works if each message has a clear end. That's why you've been sending
`Content-Length` — the client reads exactly that many bytes and knows the next byte belongs to
the next response.

Your server needs the same discipline when reading. If the client sends two requests quickly,
a single `recv` can contain the end of the first request and the start of the second. Bytes
after the first request's body must be kept for the next round.

## Step by step

1. Turn `handle_client` into a loop that serves requests until the client disconnects.
2. Make `read_request` accept the leftover buffer and return the new leftover.
3. Return when `recv` gives you `b""` (the client closed the connection).

## Try it yourself

curl reuses one connection when you give it several URLs:

```bash
curl -v http://localhost:4221/echo/one http://localhost:4221/echo/two
```

Look for `Re-using existing connection` in the output.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- Closing the connection at the end of the handler, as you did in earlier stages.
- Forgetting `Content-Length` on some responses (for example a 404). The client then has no
  way to know where that response ends. An empty body with no `Content-Length` is OK here,
  because the tester assumes 0.
