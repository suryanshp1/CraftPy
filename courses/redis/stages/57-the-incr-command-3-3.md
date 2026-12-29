---
order: 57
id: the-incr-command-3-3
title: The INCR command (3/3)
difficulty: easy
extension: transactions
estimate: 15
concepts:
  - INCR
  - error handling
test: test_57_the_incr_command_3_3.py
hints:
  - Return `RespError("ERR value is not an integer or out of range")`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_57_the_incr_command_3_3.py` and re-run `python tester.py --only 57 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `transactions` — builds on the base server.

Return a RESP2 error when `INCR` is called on a non-integer string value.

## What you need to know

Catch `ValueError` and `UnicodeDecodeError` when parsing `int(...)`, leaving the stored value unchanged.

## Wire format example

```text
SET name alice -> OK
INCR name -> -ERR value is not an integer or out of range
```

## Step by step

1. Parse the command and arguments for **The INCR command (3/3)** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 57`.
4. Confirm your implementation covers these test cases: `incr non integer`.
5. Run `python tester.py 57` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 57
```

## Common mistakes

- Crashing the client handler thread with an unhandled `ValueError`.
