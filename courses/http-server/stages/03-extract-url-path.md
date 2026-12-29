---
order: 3
id: extract-url-path
title: Extract URL path
difficulty: easy
extension: base
estimate: 30
concepts:
  - request line
  - parsing
  - accept loop
  - 404
test: test_03_extract_path.py
hints:
  - Call `connection.recv(4096)` to read the request. Decode it with `.decode()` and split on
    `"\r\n"` — the first line is the request line.
  - '`method, path, version = request_line.split(" ")` gives you the path.'
  - The tester makes two separate connections. Put `accept()` and the handling code inside a `while
    True:` loop so your server can serve more than one client.
  - |-
    ```python
    while True:
        connection, _ = server_socket.accept()
        data = connection.recv(4096).decode()
        request_line = data.split("\r\n")[0]
        _method, path, _version = request_line.split(" ")
        if path == "/":
            connection.sendall(b"HTTP/1.1 200 OK\r\n\r\n")
        else:
            connection.sendall(b"HTTP/1.1 404 Not Found\r\n\r\n")
        connection.close()
    ```
ref_files:
  - app/main.py
check:
  question: In `GET /index.html HTTP/1.1\r\n`, which token is the request target (URL path)?
  options:
    - GET
    - /index.html
    - HTTP/1.1
  answer: 1
  explanation: "An HTTP request line has three space-separated parts: `<method> <request-target>
    <http-version>`."
---

So far you answer `200 OK` to everything. A real server looks at **what** the client asked for.

## Your task

Read the request and look at its path:

- `GET /` → respond `HTTP/1.1 200 OK\r\n\r\n`
- any other path → respond `HTTP/1.1 404 Not Found\r\n\r\n`

The tester sends two requests on two separate connections — one to `/` and one to a random
path such as `/xkqpzmwa`.

## Anatomy of an HTTP request

When you run `curl http://localhost:4221/index.html`, curl sends something like:

```
GET /index.html HTTP/1.1\r\n       ← request line
Host: localhost:4221\r\n           ← headers
User-Agent: curl/8.4.0\r\n
Accept: */*\r\n
\r\n                               ← empty line: end of headers
```

The **request line** has three parts separated by single spaces:

| Part | Example | Meaning |
|---|---|---|
| method | `GET` | what the client wants to do |
| target (path) | `/index.html` | which resource |
| version | `HTTP/1.1` | protocol version |

## Step by step

1. After `accept()`, read the bytes the client sent with `connection.recv(4096)`.
2. Decode to a string and take the first line (split on `\r\n`).
3. Split the request line on spaces to get the path.
4. Choose the response based on the path.
5. Wrap everything from `accept()` onwards in a `while True:` loop. Without the loop your
   server exits after the first client.

## Try it yourself

```bash
curl -i http://localhost:4221/
curl -i http://localhost:4221/banana
```

`-i` prints the status line and headers.

## Run the tests

```bash
python tester.py
```

## Mentor notes

`recv(4096)` returns *up to* 4096 bytes. Small requests usually arrive in one piece, so this is
fine for now. In stage 8 you will read request bodies and learn to keep reading until you have
everything.

## Common mistakes

- **Matching with `startswith("/")`** — every path starts with `/`, so check exact equality `path == "/"` before returning `200 OK`.
- **Keeping query strings or forgetting to strip `\r`** — split the request line strictly on spaces and isolate `path` cleanly.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `request line, parsing, accept loop`.
