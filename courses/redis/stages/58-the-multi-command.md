---
order: 58
id: the-multi-command
title: The MULTI command
difficulty: easy
extension: transactions
estimate: 15
concepts:
  - MULTI
  - transaction state
test: test_58_the_multi_command.py
hints:
  - Store `in_multi` and `tx_queue` on your `ClientState` object, never globally.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_58_the_multi_command.py`
    and re-run `python tester.py --only 58 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

Add per-connection transaction state and implement `MULTI` returning `+OK\r\n`.

## What you need to know

Each connection independently tracks `in_multi: bool` and `tx_queue: list`. Reject nested `MULTI` calls with an error.

## Wire format example

```text
MULTI -> +OK\r\n
```

## Step by step

1. Parse the command and arguments for **The MULTI command** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 58`.
4. Confirm your implementation covers these test cases: `multi command`.
5. Run `python tester.py 58` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 58
```

## Common mistakes

- Storing transaction state globally mixes up commands across concurrent clients.
