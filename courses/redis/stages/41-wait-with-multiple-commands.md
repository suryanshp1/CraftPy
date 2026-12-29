---
order: 41
id: wait-with-multiple-commands
title: WAIT with multiple commands
difficulty: hard
extension: replication
estimate: 35
concepts:
  - WAIT
  - Condition
  - ACK tracking
test: test_41_wait_with_multiple_commands.py
hints:
  - Promote the master's `PSYNC` handler thread into the replica ACK reader loop.
  - Compare `r.ack_offset >= target_offset` — use `>=` not `==`!
  - Always check timeout with `time.monotonic()`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Coordinate `WAIT` with `REPLCONF GETACK *` and a `threading.Condition` updated by replica ACK reader threads.

## What you need to know

Snapshot `target_offset = master_repl_offset`, send `REPLCONF GETACK *` to all active replicas, advance `master_repl_offset += len(getack_cmd)` to stay byte-synced, then wait on `ack_cond` until `count >= num_replicas` or timeout expires.

## Wire format example

```text
Master sends GETACK * -> replicas reply ACK <offset> -> WAIT returns count
```

## Step by step

1. Parse the command and arguments for **WAIT with multiple commands** in `app/resp.py` and dispatch it to `app/replication.py` from `app/main.py`.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 41`.
4. Confirm your implementation covers these test cases: `wait multiple commands`.
5. Run `python tester.py 41` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 41
```

## Common mistakes

- Advancing `master_repl_offset` for `GETACK` *before* snapshotting `target_offset`.
- Using `==` instead of `>=` when comparing offsets.
