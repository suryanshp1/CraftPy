---
order: 9
id: compression-headers
title: Compression headers
difficulty: easy
extension: http-compression
estimate: 25
concepts:
  - content negotiation
  - Accept-Encoding
  - Content-Encoding
test: test_09_compression_headers.py
hints:
  - 'Read `headers.get("accept-encoding", "")`. If it equals `gzip`, add `Content-Encoding: gzip` to
    the response headers.'
  - For any other value, leave `Content-Encoding` out completely — don't send an empty header.
ref_files:
  - app/main.py
---

Bandwidth costs money and time. Clients can tell servers which compression formats they
understand, and the server picks one. This is called **content negotiation**.

## Your task

When a request includes `Accept-Encoding: gzip`, add `Content-Encoding: gzip` to your
response. If the client lists an encoding you don't support (for example `invalid-encoding`),
send no `Content-Encoding` header at all.

You don't compress anything yet — that's stage 11. For now, only the headers matter.

```
GET /echo/abc HTTP/1.1
Accept-Encoding: gzip
```

```
HTTP/1.1 200 OK
Content-Type: text/plain
Content-Encoding: gzip
...
```

## The two headers

- `Accept-Encoding` (request): "I can decode these formats."
- `Content-Encoding` (response): "I encoded the body with this format."

A server must never use an encoding the client didn't ask for, because the client wouldn't be
able to read the body.

## Step by step

1. Look up `accept-encoding` in your parsed headers.
2. If it is `gzip`, add the response header.
3. Keep your existing routes working unchanged.

## Try it yourself

```bash
curl -i -H "Accept-Encoding: gzip" http://localhost:4221/echo/abc
curl -i -H "Accept-Encoding: invalid-encoding" http://localhost:4221/echo/abc
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Adding `Content-Encoding: gzip` for unsupported schemes** — omit the header completely unless `Accept-Encoding` explicitly requests `gzip`.
- **Forgetting whitespace/case normalization** — compare stripped, lowercased tokens from the `Accept-Encoding` header.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `content negotiation, Accept-Encoding, Content-Encoding`.
