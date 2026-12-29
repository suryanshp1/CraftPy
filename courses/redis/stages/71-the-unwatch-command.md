---
order: 71
id: the-unwatch-command
title: The UNWATCH command
difficulty: easy
extension: optimistic-locking
estimate: 15
concepts:
  - UNWATCH
test: test_71_the_unwatch_command.py
hints:
  - Call `client.watched.clear()` and return `SimpleString("OK")`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_71_the_unwatch_command.py` and re-run `python tester.py --only 71 -v` to inspect any
    mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Implement `UNWATCH` to clear all watched keys for the current connection.

## What you need to know

After `UNWATCH`, subsequent `EXEC` calls proceed regardless of earlier modifications to those keys.

## Wire format example

```text
UNWATCH -> +OK\r\n
```

## Step by step

1. Parse the command and arguments for **The UNWATCH command** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 71`.
4. Confirm your implementation covers these test cases: `unwatch command`.
5. Run `python tester.py 71` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 71
```

## Common mistakes

- Forgetting to return `+OK\r\n`.
