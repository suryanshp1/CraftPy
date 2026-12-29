---
order: 39
id: wait-with-no-replicas
title: WAIT with no replicas
difficulty: medium
extension: replication
estimate: 15
concepts:
  - WAIT
  - quorum
test: test_39_wait_with_no_replicas.py
hints:
  - Return `0` immediately when `len(active_replicas) == 0`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_39_wait_with_no_replicas.py` and re-run `python tester.py --only 39 -v` to inspect
    any mismatch.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Implement `WAIT <numreplicas> <timeout_ms>` returning `:0\r\n` when no replicas are connected.

## What you need to know

`WAIT` blocks until `numreplicas` replicas have acknowledged all writes up to the current `master_repl_offset`, or until `timeout_ms` elapses.

## Wire format example

```text
WAIT 0 500 -> :0\r\n
WAIT 2 150 (no replicas) -> :0\r\n
```

## Step by step

1. Parse the command and arguments for **WAIT with no replicas** in `app/resp.py` and dispatch it to `app/replication.py` from `app/main.py`.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 39`.
4. Confirm your implementation covers these test cases: `wait no replicas`.
5. Run `python tester.py 39` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 39
```

## Common mistakes

- Sleeping for the full timeout when zero replicas are connected.
