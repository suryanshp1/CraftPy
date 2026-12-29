---
order: 88
id: ping-in-subscribed-mode
title: PING in subscribed mode
difficulty: easy
extension: pub-sub
estimate: 15
concepts:
  - PING
  - subscribed mode
test: test_88_ping_in_subscribed_mode.py
hints:
  - Return `[b"pong", args[1] if len(args) >= 2 else b""]` when `client.subscriptions` is non-empty.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_88_ping_in_subscribed_mode.py` and re-run `python tester.py --only 88 -v` to inspect
    any mismatch.
ref_files:
  - app/resp.py
  - app/main.py
---

> **Extension:** `pub-sub` — builds on the base server.

In subscribed mode, answer `PING [msg]` with a 2-element array `["pong", msg_or_empty]`.

## What you need to know

Unlike normal mode (`+PONG\r\n`), RESP2 Pub/Sub multiplexes replies as arrays so clients can distinguish pings from messages.

## Wire format example

```text
PING -> ["pong", ""]
```

## Step by step

1. Parse the command and arguments for **PING in subscribed mode** in `app/resp.py` and dispatch it to `app/resp.py` from `app/main.py`.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/resp.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 88`.
4. Confirm your implementation covers these test cases: `ping in subscribed mode`.
5. Run `python tester.py 88` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 88
```

## Common mistakes

- Returning `+PONG\r\n` while subscribed.
