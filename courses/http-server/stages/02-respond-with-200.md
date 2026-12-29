---
order: 2
id: respond-with-200
title: Respond with 200
difficulty: very_easy
extension: base
estimate: 20
concepts:
- HTTP response
- status line
- CRLF
- bytes
test: test_02_respond_200.py
hints:
- '`accept()` returns a tuple `(connection, address)`. You send data on `connection`, not on the server
  socket.'
- Sockets send **bytes**, not strings. Use `b"..."` literals or `.encode()`.
- The status line and the empty header section are each terminated by `\r\n`, so the full response is
  `b"HTTP/1.1 200 OK\r\n\r\n"`.
- '```python

  connection, address = server_socket.accept()

  connection.sendall(b"HTTP/1.1 200 OK\r\n\r\n")

  connection.close()

  ```'
ref_files:
- app/main.py
check:
  question: What terminates the status line and every header line in HTTP/1.1?
  options:
  - A single newline (\n)
  - CRLF (\r\n), with an extra blank CRLF line separating headers from body
  - A null byte (\x00)
  answer: 1
  explanation: RFC 9112 mandates CRLF (\r\n) line endings and an empty line (\r\n\r\n) before the optional
    message body.
---

Your server accepts connections but stays silent. Time to answer like a real web server.

## Your task

When a client connects, send back this exact response and close the connection:

```
HTTP/1.1 200 OK\r\n\r\n
```

The tester sends a `GET /` request and checks that the status line is `HTTP/1.1 200 OK`.

## Anatomy of an HTTP response

An HTTP/1.1 response has three parts:

```
HTTP/1.1 200 OK\r\n                 ← status line
Content-Type: text/plain\r\n        ← headers (zero or more), each ending in \r\n
Content-Length: 3\r\n
\r\n                                ← an empty line ends the headers
abc                                 ← optional body
```

- The **status line** is `<version> <status code> <reason phrase>`.
- `\r\n` (carriage return + line feed, called **CRLF**) ends every line. Plain `\n` is not
  valid HTTP.
- The empty line (`\r\n` on its own) is how the client knows the headers are over.

For this stage you have no headers and no body, so the response is the status line followed by
the empty line: `HTTP/1.1 200 OK\r\n\r\n`.

## Step by step

1. Keep the `connection` object that `accept()` returns.
2. Send the response bytes with `connection.sendall(...)`. Prefer `sendall` over `send`:
   `send` may write only part of the data.
3. Close the connection.

## Try it yourself

```bash
python -m app.main        # terminal 1
curl -v http://localhost:4221   # terminal 2
```

You should see `< HTTP/1.1 200 OK` in curl's output.

## Run the tests

```bash
python tester.py
```

The tester re-runs stage 1 first, then this stage. Earlier stages must keep passing as you
change your code — that is called a **regression test**.

## Common mistakes

- Writing `"\n"` instead of `"\r\n"`.
- Forgetting the second `\r\n`; the client keeps waiting for more headers.
- Sending a `str`: `TypeError: a bytes-like object is required`.

### Wire layout — HTTP/1.1 response message

```text
+-----------------------------------+
| HTTP/1.1 200 OK\r\n              |  status line
| Content-Length: 5\r\n            |  headers (optional)
| \r\n                              |  blank line (header/body boundary)
| hello                             |  body bytes
+-----------------------------------+
```
