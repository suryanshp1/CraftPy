---
order: 90
id: deliver-messages
title: Deliver messages
difficulty: hard
extension: pub-sub
estimate: 25
concepts:
  - message delivery
  - send_lock
test: test_90_deliver_messages.py
hints:
  - Encode `encode([b"message", channel.encode(), msg])` once and broadcast to all subscribers.
  - Use `client.send_lock` to prevent interleaved bytes.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `pub-sub` — builds on the base server.

Push published messages as `["message", channel, payload]` arrays to every subscribed client socket.

## What you need to know

Because both the subscriber's command thread and any publisher thread may write to the subscriber's TCP socket, wrap every `sock.sendall()` in a per-client `send_lock`!

## Wire format example

```text
Subscriber receives: ["message", "alerts", "boom"]
```

## Step by step

1. Implement **Deliver messages** in `app/main.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 90`.
4. Confirm your implementation covers these test cases: `deliver messages`.
5. Run `python tester.py 90` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 90
```

## Common mistakes

- Writing to another client's socket without a lock corrupts RESP2 framing.
