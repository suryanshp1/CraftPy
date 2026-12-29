---
order: 64
id: failures-within-transactions
title: Failures within transactions
difficulty: medium
extension: transactions
estimate: 20
concepts:
  - partial failure
  - Redis semantics
test: test_64_failures_within_transactions.py
hints:
  - Return `RespError` objects as elements of the results list instead of raising exceptions.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_64_failures_within_transactions.py` and re-run `python tester.py --only 64 -v` to
    inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

When a queued command fails at runtime inside `EXEC`, record the error at its slot and keep running the rest.

## What you need to know

Redis transactions are atomic (no interleaving) and isolated, but do NOT roll back earlier or later commands on runtime errors like `INCR` on a string.

## Wire format example

```text
EXEC -> [RespError(...), "OK"]
```

## Step by step

1. Parse the command and arguments for **Failures within transactions** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 64`.
4. Confirm your implementation covers these test cases: `failures within transactions`.
5. Run `python tester.py 64` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 64
```

## Common mistakes

- Aborting the entire `EXEC` loop on the first command error.
