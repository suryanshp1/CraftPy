---
order: 73
id: unwatch-on-discard
title: Unwatch on DISCARD
difficulty: easy
extension: optimistic-locking
estimate: 15
concepts:
  - DISCARD
  - cleanup
test: test_73_unwatch_on_discard.py
hints:
  - Call `client.watched.clear()` inside `DISCARD`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_73_unwatch_on_discard.py` and re-run `python tester.py --only 73 -v` to inspect any
    mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Ensure `DISCARD` clears all watched keys alongside the transaction queue.

## What you need to know

Matches Redis semantics: abandoning a transaction releases all optimistic watch guards.

## Wire format example

```text
DISCARD automatically clears client.watched
```

## Step by step

1. Parse the command and arguments for **Unwatch on DISCARD** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 73`.
4. Confirm your implementation covers these test cases: `unwatch on discard`.
5. Run `python tester.py 73` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 73
```

## Common mistakes

- Clearing `tx_queue` but leaving `watched` populated.
