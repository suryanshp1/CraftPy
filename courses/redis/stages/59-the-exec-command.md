---
order: 59
id: the-exec-command
title: The EXEC command
difficulty: easy
extension: transactions
estimate: 15
concepts:
  - EXEC
  - error handling
test: test_59_the_exec_command.py
hints:
  - Return `RespError("ERR EXEC without MULTI")` if `not client.in_multi`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_59_the_exec_command.py`
    and re-run `python tester.py --only 59 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

Reject `EXEC` with `-ERR EXEC without MULTI` when no transaction is active.

## What you need to know

Always check `client.in_multi` before attempting execution.

## Wire format example

```text
EXEC (outside MULTI) -> -ERR EXEC without MULTI
```

## Step by step

1. Parse the command and arguments for **The EXEC command** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 59`.
4. Confirm your implementation covers these test cases: `exec without multi`.
5. Run `python tester.py 59` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 59
```

## Common mistakes

- Returning `*0\r\n` instead of an error when `MULTI` wasn't called.
