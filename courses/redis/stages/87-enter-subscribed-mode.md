---
order: 87
id: enter-subscribed-mode
title: Enter subscribed mode
difficulty: medium
extension: pub-sub
estimate: 20
concepts:
  - subscribed mode
  - command restriction
test: test_87_enter_subscribed_mode.py
hints:
  - Check `if client.subscriptions:` before normal command dispatch.
  - "Return `-ERR Can't execute '<cmd>': only (P|S)SUBSCRIBE / (P|S)UNSUBSCRIBE / PING / QUIT /
    RESET are allowed in this context`."
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `pub-sub` — builds on the base server.

Enter subscribed mode when a client holds one or more subscriptions and reject disallowed commands.

## What you need to know

Only `(P|S)SUBSCRIBE`, `(P|S)UNSUBSCRIBE`, `PING`, `QUIT`, and `RESET` are allowed while subscribed.

## Wire format example

```text
SET a 1 (while subscribed) -> -ERR Can't execute 'set': only ...
```

## Step by step

1. Implement **Enter subscribed mode** in `app/main.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 87`.
4. Confirm your implementation covers these test cases: `subscribed mode restrictions`.
5. Run `python tester.py 87` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 87
```

## Common mistakes

- Still executing `GET`/`SET`/`ECHO` while in subscribed mode.
