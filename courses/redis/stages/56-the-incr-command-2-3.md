---
order: 56
id: the-incr-command-2-3
title: The INCR command (2/3)
difficulty: easy
extension: transactions
estimate: 15
concepts:
  - INCR
  - missing key
test: test_56_the_incr_command_2_3.py
hints:
  - Check `entry is None` after purging expired keys, then store `b"1"` and return `1`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_56_the_incr_command_2_3.py` and re-run `python tester.py --only 56 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `transactions` — builds on the base server.

When `INCR` targets a missing (or expired) key, initialize it to `"1"` and return `:1\r\n`.

## What you need to know

Redis treats a missing numeric key as `0`, so the first `INCR` sets it to `"1"`.

## Wire format example

```text
INCR newcounter -> :1\r\n
```

## Step by step

1. Parse the command and arguments for **The INCR command (2/3)** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 56`.
4. Confirm your implementation covers these test cases: `incr missing key`.
5. Run `python tester.py 56` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 56
```

## Common mistakes

- Returning `0` or an error on missing keys.
