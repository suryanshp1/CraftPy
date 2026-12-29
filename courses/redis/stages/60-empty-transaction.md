---
order: 60
id: empty-transaction
title: Empty transaction
difficulty: hard
extension: transactions
estimate: 15
concepts:
  - empty transaction
  - EXEC
test: test_60_empty_transaction.py
hints:
  - Reset `client.in_multi = False` before sending the reply.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_60_empty_transaction.py`
    and re-run `python tester.py --only 60 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

Return an empty RESP2 array `*0\r\n` when `EXEC` runs with zero queued commands, and exit transaction mode.

## What you need to know

Reset `client.in_multi = False` and clear `tx_queue` so a second `EXEC` fails with `-ERR EXEC without MULTI`.

## Wire format example

```text
MULTI -> +OK
EXEC -> *0\r\n
```

## Step by step

1. Parse the command and arguments for **Empty transaction** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
.).
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 60`.
4. Confirm your implementation covers these test cases: `empty transaction`.
5. Run `python tester.py 60` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 60
```

## Common mistakes

- Forgetting to exit `MULTI` mode after an empty `EXEC`.
