---
order: 2
id: respond-to-ping
title: Respond to PING
difficulty: easy
extension: base
estimate: 20
concepts:
  - RESP2
  - simple strings
  - CRLF
test: test_02_respond_to_ping.py
hints:
  - Read bytes from the accepted connection with `conn.recv(4096)`.
  - Send back `b"+PONG\r\n"` using `conn.sendall(...)`.
  - Always end RESP lines with `\r\n`.
ref_files:
  - app/resp.py
  - app/main.py
check:
  question: How is the RESP simple string 'PONG' encoded on the wire?
  options:
    - $4\r\nPONG\r\n
    - +PONG\r\n
    - :PONG\r\n
  answer: 1
  explanation: Simple strings start with `+` and end with `\r\n` (`+PONG\r\n`). Bulk strings use
    `$<len>\r\n<data>\r\n`.
---

Respond to a client's `PING` command with the RESP2 simple string `+PONG\r\n`.

## What you need to know

RESP2 prefixes every value with a type byte: `+` simple string, `-` error, `:` integer, `$` bulk string, and `*` array. Every line terminates with `\r\n` (CRLF), never bare `\n`.

## Wire format example

```text
Client: *1\r\n$4\r\nPING\r\n
Server: +PONG\r\n
```

## Step by step

1. Parse the command and arguments for **Respond to PING** in `app/resp.py` and dispatch it to `app/resp.py` from `app/main.py`.
.).
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/resp.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 2`.
4. Confirm your implementation covers these test cases: `respond to ping`.
5. Run `python tester.py 2` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 2
```

## Common mistakes

- Sending `+PONG\n` without `\r` breaks RESP2 framing.
- Closing the socket before flushing the response causes EOF errors.
