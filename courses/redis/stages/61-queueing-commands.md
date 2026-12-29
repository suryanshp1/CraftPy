---
order: 61
id: queueing-commands
title: Queueing commands
difficulty: medium
extension: transactions
estimate: 20
concepts:
  - command queueing
  - +QUEUED
test: test_61_queueing_commands.py
hints:
  - Append `args` to `client.tx_queue` and reply `SimpleString("QUEUED")`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_61_queueing_commands.py`
    and re-run `python tester.py --only 61 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `transactions` — builds on the base server.

While in `MULTI`, append commands to the client's queue and reply `+QUEUED\r\n` without executing them.

## What you need to know

Other clients must not see uncommitted writes until `EXEC` runs.

## Wire format example

```text
MULTI -> +OK
SET foo 41 -> +QUEUED
INCR foo -> +QUEUED
```

## Step by step

1. Parse the command and arguments for **Queueing commands** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Isolate per-connection transaction state (`MULTI`/`QUEUED`): buffer commands per socket without mutating global store state until `EXEC` runs atomically.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 61`.
4. Confirm your implementation covers these test cases: `queueing commands`.
5. Run `python tester.py 61` to confirm every earlier base and `transactions` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 61
```

## Common mistakes

- Executing commands immediately while inside `MULTI`.
