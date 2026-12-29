---
order: 4
id: respond-with-body
title: Respond with body
difficulty: easy
extension: base
estimate: 30
concepts:
- headers
- Content-Type
- Content-Length
- response body
test: test_04_echo.py
hints:
- '`path.startswith("/echo/")` tells you it''s an echo request. `path[len("/echo/"):]` is the text to
  send back.'
- Content-Length counts **bytes**, not characters. Encode the body first, then use `len(body_bytes)`.
- "A small helper keeps the rest of your code tidy:\n```python\ndef response(status: str, body: bytes\
  \ = b\"\", content_type: str | None = None) -> bytes:\n    head = f\"HTTP/1.1 {status}\\r\\n\"\n   \
  \ if content_type is not None:\n        head += f\"Content-Type: {content_type}\\r\\n\"\n        head\
  \ += f\"Content-Length: {len(body)}\\r\\n\"\n    return (head + \"\\r\\n\").encode() + body\n```"
ref_files:
- app/main.py
check:
  question: How should HTTP header names like 'User-Agent' be matched?
  options:
  - Case-sensitively in Title-Case
  - Case-insensitively (e.g. lowercasing names during parsing)
  - Always uppercase
  answer: 1
  explanation: HTTP header field names are case-insensitive per RFC 9110; clients may send 'user-agent',
    'User-Agent', or 'USER-AGENT'.
---

Status codes alone are not very useful. Now your server sends back real content.

## Your task

Add an `/echo/{str}` endpoint that returns `{str}` as the response body.

```bash
$ curl -i http://localhost:4221/echo/abc
HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 3

abc
```

The response must include:

- status line `HTTP/1.1 200 OK`
- header `Content-Type: text/plain`
- header `Content-Length` equal to the size of the body in bytes
- the body itself

`/` must still return 200 and unknown paths must still return 404.

## Why Content-Length matters

TCP is a stream — there are no message boundaries. When the client has read the headers, how
does it know where the body ends? Two common answers:

1. The server sends `Content-Length: N` and the client reads exactly `N` more bytes.
2. The server closes the connection when it's done (old-fashioned and wasteful).

You'll use option 1. It becomes essential in the persistent-connections extension, where
several responses share one connection.

`Content-Type` tells the client how to interpret the bytes: `text/plain`, `text/html`,
`application/json`, `image/png`, and so on. These names are called **MIME types**.

## Step by step

1. Write a helper that builds a response from a status, headers and a body. You'll use it in
   every stage from now on.
2. Detect paths starting with `/echo/` and slice off the prefix.
3. Encode the body to bytes, then set `Content-Length` to `len(body_bytes)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- Computing `Content-Length` from the `str` instead of the encoded bytes. They differ for
  non-ASCII text like `é`.
- Putting the body before the blank line.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `4221`):

```bash
python tester.py --only 4
python tester.py 4
```
