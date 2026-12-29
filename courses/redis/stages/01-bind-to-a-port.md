---
order: 1
id: bind-to-a-port
title: Bind to a port
difficulty: very_easy
extension: base
estimate: 15
concepts:
  - TCP
  - sockets
  - ports
test: test_01_bind_to_a_port.py
hints:
  - Use `socket.create_server(("127.0.0.1", 6379), reuse_port=False)` to create, bind, and listen in
    one call.
  - Call `server_socket.accept()` so `main()` waits for a client instead of exiting immediately.
  - Wrap the accept loop in `while True:` later when you handle multiple clients.
ref_files:
  - app/main.py
  - app/resp.py
check:
  question: Which default TCP port does Redis listen on?
  options:
    - "5432"
    - "6379"
    - "9092"
  answer: 1
  explanation: Redis defaults to TCP port 6379 (PostgreSQL uses 5432 and Kafka uses 9092).
---

Make `python -m app.main` bind a TCP socket on `127.0.0.1:6379` and accept incoming connections.

## What you need to know

Every Redis command arrives over a persistent TCP byte stream. Redis listens on port **6379** by default. Set `SO_REUSEADDR` (Python's `socket.create_server` enables it on POSIX) so restarting the server does not hit `Address already in use`.

## Wire format example

```text
TCP connect -> 127.0.0.1:6379
```

## Step by step

1. Implement **Bind to a port** in `app/main.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 1`.
4. Confirm your implementation covers these test cases: `accepts tcp connection`.
5. Run `python tester.py 1` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 1
```

## Common mistakes

- **Address already in use** — stop any old server process or enable `SO_REUSEADDR`.
- **Program exits immediately** — you bound the socket but never called `accept()`.
