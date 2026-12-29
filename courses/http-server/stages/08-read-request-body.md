---
order: 8
id: read-request-body
title: Read request body
difficulty: medium
extension: base
estimate: 45
concepts:
  - request body
  - POST
  - 201 Created
  - reading until complete
test: test_08_request_body.py
hints:
  - 'The body starts right after the first `\r\n\r\n`. Work with **bytes** here: `head, body =
    data.split(b"\r\n\r\n", 1)`.'
  - Read `Content-Length` from the headers. If you have fewer body bytes than that, keep calling
    `recv` until you have them all.
  - |-
    ```python
    def read_request(connection):
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = connection.recv(4096)
            if not chunk:
                return None
            data += chunk
        head, body = data.split(b"\r\n\r\n", 1)
        method, path, headers = parse_head(head.decode())
        length = int(headers.get("content-length", 0))
        while len(body) < length:
            body += connection.recv(4096)
        return method, path, headers, body
    ```
ref_files:
  - app/main.py
check:
  question: What happens if you split a binary `POST` body using UTF-8 `str` length for `Content-Length`?
  options:
    - Multi-byte UTF-8 characters make `len(str)` smaller than actual wire bytes, truncating the
      upload
    - HTTP automatically switches to UDP
    - Nothing — all bytes are 1-to-1 with Python characters
  answer: 0
  explanation: HTTP `Content-Length` counts raw octets (`bytes`), never decoded Unicode code points.
---

Until now clients only *asked* for things. With `POST`, a client *sends* data to your server.

## Your task

Add `POST /files/{filename}`. Write the request body to `{filename}` inside the `--directory`
folder, then respond:

```
HTTP/1.1 201 Created\r\n\r\n
```

Example:

```bash
curl -i --data "12345" -H "Content-Type: application/octet-stream" \
  http://localhost:4221/files/number
```

After this, the file `/tmp/number` (if you started with `--directory /tmp/`) contains `12345`.

## How a request body arrives

```
POST /files/number HTTP/1.1\r\n
Host: localhost:4221\r\n
Content-Type: application/octet-stream\r\n
Content-Length: 5\r\n
\r\n
12345
```

The body follows the empty line, and `Content-Length` says how many bytes it has. Remember:
TCP is a stream. A large body may arrive across several `recv` calls, so read until you have
`Content-Length` bytes.

`201 Created` is the standard status for "I made a new resource".

## Step by step

1. Replace your one-shot `recv(4096)` with a `read_request(connection)` function that keeps
   reading until it has the headers *and* the full body.
2. Keep the body as bytes — files can be binary.
3. In your router, check the **method** as well as the path: `GET /files/x` reads,
   `POST /files/x` writes.
4. Open the file with `"wb"` and write the body.

## Run the tests

```bash
python tester.py
```

## Mentor notes

Your `read_request` function is the most important piece of code in this project. The
persistent-connection extension reuses it with one change: bytes that arrive *after* the body
belong to the next request, so you'll return those too.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `4221`):

```bash
python tester.py --only 8
python tester.py 8
```

## Common mistakes

- **Assuming one `recv()` returns the whole body** — loop until `len(body) >= content_length` when clients split headers and payload across packets.
- **Ignoring `Content-Length` when extra bytes arrive** — slice strictly to `body[:content_length]` so trailing pipelined bytes stay intact.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `request body, POST, 201 Created`.
