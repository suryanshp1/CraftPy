---
order: 28
id: send-handshake-1-3
title: Send handshake (1/3)
difficulty: easy
extension: replication
estimate: 20
concepts:
  - replica handshake
  - outbound TCP
test: test_28_send_handshake_1_3.py
hints:
  - Start the handshake thread inside `serve_forever()` right after binding your own socket.
  - Send `encode_command("PING")` and wait for `+PONG\r\n`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Connect to the master on startup in a background thread and send `PING`.

## What you need to know

The replica must still listen on its own `--port` for client commands even while connecting to the master, so run the handshake loop in a daemon thread.

## Wire format example

```text
Replica -> Master: *1\r\n$4\r\nPING\r\n
```

## Step by step

1. Implement **Send handshake (1/3)** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 28`.
4. Confirm your implementation covers these test cases: `replica sends ping`.
5. Run `python tester.py 28` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 28
```

## Common mistakes

- Blocking the main thread during the handshake prevents clients from connecting to the replica.
