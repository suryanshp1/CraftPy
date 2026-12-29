---
order: 67
id: watch-inside-transaction
title: WATCH inside transaction
difficulty: easy
extension: optimistic-locking
estimate: 15
concepts:
  - WATCH
  - MULTI error
test: test_67_watch_inside_transaction.py
hints:
  - Handle `WATCH` before the `if client.in_multi:` queueing branch.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_67_watch_inside_transaction.py` and re-run `python tester.py --only 67 -v` to
    inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Reject `WATCH` when called inside an active `MULTI` block without queueing it.

## What you need to know

Check `if client.in_multi:` before queueing normal commands and return `-ERR WATCH inside MULTI is not allowed`.

## Wire format example

```text
MULTI -> +OK
WATCH k -> -ERR WATCH inside MULTI is not allowed
```

## Step by step

1. Parse the command and arguments for **WATCH inside transaction** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 67`.
4. Confirm your implementation covers these test cases: `watch inside multi`.
5. Run `python tester.py 67` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 67
```

## Common mistakes

- Queueing `WATCH` and returning `+QUEUED` instead of an error.
