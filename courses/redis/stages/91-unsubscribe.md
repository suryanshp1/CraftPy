---
order: 91
id: unsubscribe
title: Unsubscribe
difficulty: medium
extension: pub-sub
estimate: 20
concepts:
  - UNSUBSCRIBE
  - mode exit
test: test_91_unsubscribe.py
hints:
  - Remove from both `client.subscriptions` and `store.channels`.
  - Call unsubscribe cleanup in the connection handler's `finally:` block.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `pub-sub` — builds on the base server.

Implement `UNSUBSCRIBE [channel ...]` removing channels, decrementing counts, and restoring normal mode at count `0`.

## What you need to know

When no channels are specified, unsubscribe from every channel the client is currently subscribed to. Also clean up all subscriptions when a client disconnects!

## Wire format example

```text
UNSUBSCRIBE c1 -> ["unsubscribe", "c1", 1]
UNSUBSCRIBE c2 -> ["unsubscribe", "c2", 0]
```

## Step by step

1. Parse the command and arguments for **Unsubscribe** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 91`.
4. Confirm your implementation covers these test cases: `unsubscribe`.
5. Run `python tester.py 91` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 91
```

## Common mistakes

- Leaking dead subscriber sockets causes errors on later `PUBLISH` calls.
