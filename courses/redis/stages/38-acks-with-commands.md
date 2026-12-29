---
order: 38
id: acks-with-commands
title: ACKs with commands
difficulty: medium
extension: replication
estimate: 30
concepts:
  - byte offset
  - raw wire length
test: test_38_acks_with_commands.py
hints:
  - Implement `read_command_with_raw()` to return `(args, raw_bytes)`.
  - Answer `GETACK` with `offset`, then run `offset += len(raw)`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Imagine the network drops mid-stream after 1,420 bytes of `SET` commands. How does Redis resume with **partial resync** instead of re-sending a multi-gigabyte RDB snapshot? Both master and replica keep a **single shared byte odometer**. If the replica is off by even **1 byte**, resync fails.

Track the exact cumulative byte length of all commands received from the master.

## What you need to know

Count every command frame received from the master (including `PING`, `SET`, and `REPLCONF GETACK *` itself!), returning the offset **before** adding the current `GETACK` frame's length.

## Wire format example

```text
Master stream: [PING: 14B] -> [SET a 1: 31B] -> [GETACK *: 37B]
Replica state:  offset=14       offset=45         reply "45" -> offset=82
```

## Step by step

1. Implement **ACKs with commands** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 38`.
4. Confirm your implementation covers these test cases: `replica ack with commands`.
5. Run `python tester.py 38` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 38
```

## Common mistakes

- Counting `len(reencoded_args)` with different casing/lengths instead of exact wire bytes.
- Including the current `GETACK` bytes in its own reply.
