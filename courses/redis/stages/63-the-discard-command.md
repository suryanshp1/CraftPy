---
order: 63
id: the-discard-command
title: The DISCARD command
difficulty: easy
extension: transactions
estimate: 15
concepts:
  - DISCARD
  - abort
test: test_63_the_discard_command.py
hints:
  - Ensure `DISCARD` also clears `client.watched` (used in optimistic locking).
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_63_the_discard_command.py` and re-run `python tester.py --only 63 -v` to inspect any
    mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

Implement `DISCARD` to drop all queued commands and exit transaction mode.

## What you need to know

Return `-ERR DISCARD without MULTI` when called outside `MULTI`. Otherwise clear the queue, set `in_multi = False`, clear watched keys, and return `+OK\r\n`.

## Wire format example

```text
MULTI -> +OK
SET nope 1 -> +QUEUED
DISCARD -> +OK
```

## Step by step

1. Parse the command and arguments for **The DISCARD command** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 63`.
4. Confirm your implementation covers these test cases: `discard transaction`.
5. Run `python tester.py 63` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 63
```

## Common mistakes

- Leaving old queued commands behind for the next transaction.
