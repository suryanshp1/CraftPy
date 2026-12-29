---
order: 40
id: wait-with-no-commands
title: WAIT with no commands
difficulty: medium
extension: replication
estimate: 20
concepts:
  - WAIT
  - idle replicas
test: test_40_wait_with_no_commands.py
hints:
  - "Check `if target_offset == 0: return len(active)` before sending `GETACK`."
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_40_wait_with_no_commands.py` and re-run `python tester.py --only 40 -v` to inspect
    any mismatch.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Return the number of connected replicas immediately when no write commands have been propagated.

## What you need to know

When `target_offset == 0`, every connected replica is already caught up — no need to send `GETACK` or wait.

## Wire format example

```text
2 replicas connected, offset == 0 -> WAIT 2 300 -> :2\r\n
```

## Step by step

1. Parse the command and arguments for **WAIT with no commands** in `app/resp.py` and dispatch it to `app/replication.py` from `app/main.py`.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 40`.
4. Confirm your implementation covers these test cases: `wait no commands`.
5. Run `python tester.py 40` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 40
```

## Common mistakes

- Waiting for ACKs when offset is still 0.
