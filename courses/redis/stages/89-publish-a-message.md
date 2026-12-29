---
order: 89
id: publish-a-message
title: Publish a message
difficulty: easy
extension: pub-sub
estimate: 20
concepts:
  - PUBLISH
  - subscriber count
test: test_89_publish_a_message.py
hints:
  - Snapshot subscribers under `store.lock` before sending to avoid deadlocks.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_89_publish_a_message.py`
    and re-run `python tester.py --only 89 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `pub-sub` — builds on the base server.

Implement `PUBLISH <channel> <message>` returning the integer count of clients subscribed to `<channel>`.

## What you need to know

Return `:0\r\n` if no client is currently subscribed to that channel.

## Wire format example

```text
PUBLISH room hi -> :2\r\n
```

## Step by step

1. Parse the command and arguments for **Publish a message** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 89`.
4. Confirm your implementation covers these test cases: `publish count`.
5. Run `python tester.py 89` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 89
```

## Common mistakes

- Holding `store.lock` while performing socket `sendall()` to slow subscribers.
