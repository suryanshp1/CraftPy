---
order: 65
id: multiple-transactions
title: Multiple transactions
difficulty: medium
extension: transactions
estimate: 20
concepts:
  - isolation
  - multi-client tx
test: test_65_multiple_transactions.py
hints:
  - Reset `client.tx_queue.clear()` on both `EXEC` and `DISCARD`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_65_multiple_transactions.py` and re-run `python tester.py --only 65 -v` to inspect
    any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

Verify sequential transactions on one connection and overlapping transactions on separate connections stay fully isolated.

## What you need to know

Because `in_multi` and `tx_queue` live per connection and `EXEC` holds `store.lock`, concurrent queues never bleed into each other.

## Wire format example

```text
Client 1 & Client 2 run concurrent MULTI/EXEC transactions cleanly
```

## Step by step

1. Parse the command and arguments for **Multiple transactions** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 65`.
4. Confirm your implementation covers these test cases: `multiple transactions`.
5. Run `python tester.py 65` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 65
```

## Common mistakes

- Sharing a mutable list reference between connections.
