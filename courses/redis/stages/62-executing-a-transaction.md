---
order: 62
id: executing-a-transaction
title: Executing a transaction
difficulty: hard
extension: transactions
estimate: 25
concepts:
  - atomic EXEC
  - lock scope
test: test_62_executing_a_transaction.py
hints:
  - Snapshot `queued = list(client.tx_queue)`, clear state, then execute under `with
    self.store.lock:`.
  - Encode the list of replies as a single RESP2 array.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

Execute all queued commands atomically under `store.lock` and return an array of their replies.

## What you need to know

Holding the store `RLock` across the entire loop ensures no other client interleaves reads or writes between commands in the transaction.

## Wire format example

```text
EXEC -> ["OK", 42, "42"]
```

## Step by step

1. Parse the command and arguments for **Executing a transaction** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 62`.
4. Confirm your implementation covers these test cases: `execute transaction`.
5. Run `python tester.py 62` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 62
```

## Common mistakes

- Releasing and re-acquiring the lock between queued commands breaks atomicity.
