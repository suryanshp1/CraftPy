---
order: 86
id: subscribe-to-multiple-channels
title: Subscribe to multiple channels
difficulty: easy
extension: pub-sub
estimate: 15
concepts:
  - SUBSCRIBE
  - multiple channels
test: test_86_subscribe_to_multiple_channels.py
hints:
  - For each channel in `args[1:]`, add to `client.subscriptions` and send its reply.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_86_subscribe_to_multiple_channels.py` and re-run `python tester.py --only 86 -v` to
    inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `pub-sub` — builds on the base server.

Track total unique channels subscribed by each client across one or more `SUBSCRIBE` calls.

## What you need to know

Using a `set` ensures subscribing twice to the same channel doesn't inflate the count.

## Wire format example

```text
SUBSCRIBE c1 -> ["subscribe", "c1", 1]
SUBSCRIBE c2 -> ["subscribe", "c2", 2]
```

## Step by step

1. Parse the command and arguments for **Subscribe to multiple channels** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 86`.
4. Confirm your implementation covers these test cases: `subscribe multiple`.
5. Run `python tester.py 86` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 86
```

## Common mistakes

- Using a list instead of a set double-counts duplicate subscriptions.
