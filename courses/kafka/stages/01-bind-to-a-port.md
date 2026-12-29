---
order: 1
id: bind-to-a-port
title: Bind to a port
difficulty: easy
extension: base
estimate: 15
concepts:
- TCP
- sockets
- ports
- Kafka broker
test: test_01_bind_to_a_port.py
hints:
- '`socket.create_server(("127.0.0.1", 9092))` creates, binds, and listens on port 9092 in one call.'
- Call `server.accept()` so your program blocks waiting for a client instead of exiting immediately.
- '```python

  import socket


  server = socket.create_server(("127.0.0.1", 9092))

  conn, addr = server.accept()

  ```'
ref_files:
- app/main.py
check:
  question: What comes first in every Kafka wire request and response frame?
  options:
  - A JSON length header
  - A 4-byte big-endian signed int32 `message_size`
  - A 2-byte magic string
  answer: 1
  explanation: Kafka frames every TCP message with a 4-byte big-endian `message_size` counting the bytes
    that follow it.
---

Every Apache Kafka client — producer, consumer, or admin CLI — communicates with a broker over
a **TCP connection**. By convention, Kafka brokers listen on port **9092**.

## Your task

Make `python -m app.main` start a TCP server listening on `127.0.0.1:9092` and accept an
incoming connection.

The tester starts your broker and attempts to connect to `127.0.0.1:9092`. If the TCP
handshake succeeds, you pass.

## What you need to know

A TCP server goes through four steps:

1. **Create** a socket (`AF_INET`, `SOCK_STREAM`).
2. **Bind** it to `("127.0.0.1", 9092)`.
3. **Listen** so the OS accepts incoming SYNs into a backlog queue.
4. **Accept** a client connection (this call blocks until someone connects).

Python's `socket.create_server()` performs steps 1–3 and sets `SO_REUSEADDR` on POSIX so you
can restart your broker immediately between test runs without hitting `Address already in use`.

## Step by step

1. Open `app/main.py`.
2. Import `socket`.
3. Call `socket.create_server(("127.0.0.1", 9092))`.
4. Call `server.accept()` to wait for a client connection.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Binding to the wrong port** — Kafka uses `9092`, not `4221` or `8080`.
- **Exiting immediately** — creating a server socket alone doesn't wait; call `accept()`.
- **Old process still bound** — stop any leftover broker with `Ctrl+C`.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 1
python tester.py 1
```
