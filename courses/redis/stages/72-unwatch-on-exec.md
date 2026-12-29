---
order: 72
id: unwatch-on-exec
title: Unwatch on EXEC
difficulty: easy
extension: optimistic-locking
estimate: 15
concepts:
  - EXEC
  - cleanup
test: test_72_unwatch_on_exec.py
hints:
  - Call `client.watched.clear()` inside `EXEC` before sending the reply.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_72_unwatch_on_exec.py`
    and re-run `python tester.py --only 72 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Ensure `EXEC` (whether it succeeds or aborts) clears all watched keys for the connection.

## What you need to know

Otherwise a future unrelated transaction would unexpectedly abort on stale watches.

## Wire format example

```text
EXEC automatically clears client.watched
```

## Step by step

1. Parse the command and arguments for **Unwatch on EXEC** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 72`.
4. Confirm your implementation covers these test cases: `unwatch on exec`.
5. Run `python tester.py 72` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 72
```

## Common mistakes

- Only clearing `watched` on success and forgetting aborted `EXEC`.
