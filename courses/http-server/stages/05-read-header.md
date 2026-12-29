---
order: 5
id: read-header
title: Read header
difficulty: easy
extension: base
estimate: 30
concepts:
  - header parsing
  - dictionaries
  - case-insensitivity
test: test_05_user_agent.py
hints:
  - Header lines live between the request line and the first empty line. Split each one on the
    **first** `:` only — values can contain colons too.
  - "Header names are case-insensitive: `User-Agent`, `user-agent` and `USER-AGENT` are the same
    header. Store names in lower case."
  - |-
    ```python
    lines = data.split("\r\n")
    headers = {}
    for line in lines[1:]:
        if line == "":
            break
        name, value = line.split(":", 1)
        headers[name.strip().lower()] = value.strip()
    ```
ref_files:
  - app/main.py
check:
  question: According to HTTP semantics, how should header names like `User-Agent` vs `user-agent` be
    compared?
  options:
    - Case-sensitively
    - Case-insensitively (normalize to lowercase when storing)
    - Stripping vowels first
  answer: 1
  explanation: RFC 9110 specifies header field names are case-insensitive; lowercasing keys avoids
    bugs with proxies and clients.
---

Clients describe themselves and their request in **headers**. In this stage you parse them.

## Your task

Add a `/user-agent` endpoint that responds with the value of the request's `User-Agent`
header.

```
GET /user-agent HTTP/1.1\r\n
Host: localhost:4221\r\n
User-Agent: foobar/1.2.3\r\n
Accept: */*\r\n
\r\n
```

Expected response:

```
HTTP/1.1 200 OK\r\n
Content-Type: text/plain\r\n
Content-Length: 12\r\n
\r\n
foobar/1.2.3
```

The tester also sends the header in lower case (`user-agent: ...`) to check that your lookup is
case-insensitive.

## How headers work

Each header is one line: `Name: value`. A few rules from the HTTP spec (RFC 9112):

- Names are case-insensitive.
- Whitespace around the value is ignored.
- The value may contain colons (`Host: localhost:4221`), so split on the first colon only.

A dictionary with lower-case keys is the simplest way to store them.

## Step by step

1. Turn your request parsing into a function, for example
   `parse_request(data) -> (method, path, headers)`.
2. Loop over the lines after the request line until you reach the empty line.
3. Return `headers.get("user-agent", "")` as the body for `/user-agent`.

## Try it yourself

```bash
curl -i http://localhost:4221/user-agent
curl -i -H "User-Agent: my-browser/0.1" http://localhost:4221/user-agent
```

## Run the tests

```bash
python tester.py
```

## Mentor notes

Splitting parsing into its own function pays off now. You can test it in a Python REPL
without starting a server:

```python
>>> from app.main import parse_request
>>> parse_request("GET / HTTP/1.1\r\nHost: x\r\n\r\n")
```

## Common mistakes

- **Case-sensitive header lookups** — `User-Agent`, `user-agent`, and `USER-AGENT` are identical in HTTP/1.1; normalize keys to lowercase.
- **Splitting header lines with `.split(":")` instead of `.split(":", 1)`** — header values often contain colons (e.g., `Host: localhost:4221`).
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `header parsing, dictionaries, case-insensitivity`.
