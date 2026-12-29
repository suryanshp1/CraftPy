---
order: 3
id: respond-to-multiple-pings
title: Respond to multiple PINGs
difficulty: easy
extension: base
estimate: 20
concepts:
  - persistent connections
  - read loops
test: test_03_respond_to_multiple_pings.py
hints:
  - Wrap `recv()` and `sendall()` inside a `while True:` loop.
  - Break out of the loop when `recv()` returns `b""`.
  - Build a buffered `RespReader` so pipelined commands split across reads are parsed cleanly.
ref_files:
  - app/resp.py
  - app/main.py
check:
  question: Why do clients send multiple commands over one persistent TCP connection instead of
    reconnecting per command?
  options:
    - Each TCP handshake adds round-trip latency and port churn, which dominates sub-millisecond
      in-memory commands
    - RESP2 forbids closing sockets
    - Redis only accepts 1 connection total
  answer: 0
  explanation: Persistent connections keep the command loop hot at microseconds per command instead of
    paying TCP setup each time.
---

Handle multiple `PING` commands sequentially over the same TCP connection.

## What you need to know

Redis clients keep connections open across thousands of commands. Loop reading frames until `recv()` returns empty bytes `b""` (clean client EOF), then close the connection.

## Wire format example

```text
Client: PING -> +PONG\r\n
Client: PING -> +PONG\r\n
```

## Step by step

1. Parse the command and arguments for **Respond to multiple PINGs** in `app/resp.py` and dispatch it to `app/resp.py` from `app/main.py`.
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/resp.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 3`.
4. Confirm your implementation covers these test cases: `multiple pings same connection`.
5. Run `python tester.py 3` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 3
```

## Common mistakes

- Returning after the first `sendall()` closes the connection after one `PING`.
- Forgetting to check for empty `b""` causes an infinite busy loop after client disconnect.
