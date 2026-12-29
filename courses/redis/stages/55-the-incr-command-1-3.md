---
order: 55
id: the-incr-command-1-3
title: The INCR command (1/3)
difficulty: easy
extension: transactions
estimate: 15
concepts:
  - INCR
  - integer replies
test: test_55_the_incr_command_1_3.py
hints:
  - Hold the store lock across read + add + write so concurrent `INCR` calls never lose updates.
  - Return an integer (`:6\r\n`), not a bulk string (`$1\r\n6\r\n`).
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `transactions` — builds on the base server.

Implement `INCR <key>` to increment an existing integer value and return a RESP2 integer reply.

## What you need to know

Store integers as ASCII decimal strings in the string key space so `GET` and `INCR` interoperate seamlessly. Reply with `:<new_val>\r\n`.

## Wire format example

```text
SET foo 5 -> OK
INCR foo -> :6\r\n
```

## Step by step

1. Parse the command and arguments for **The INCR command (1/3)** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 55`.
4. Confirm your implementation covers these test cases: `incr existing key`.
5. Run `python tester.py 55` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 55
```

## Common mistakes

- Non-atomic read/modify/write races under concurrent clients.
