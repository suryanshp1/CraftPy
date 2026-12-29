---
order: 30
id: send-handshake-3-3
title: Send handshake (3/3)
difficulty: medium
extension: replication
estimate: 20
concepts:
  - PSYNC
  - FULLRESYNC
test: test_30_send_handshake_3_3.py
hints:
  - Send `encode_command("PSYNC", "?", "-1")`.
  - Read the `+FULLRESYNC <replid> <offset>\r\n` reply line.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Send `PSYNC ? -1` after the `REPLCONF` replies to request an initial full resynchronization.

## What you need to know

`?` means the replica has no master replication ID yet, and `-1` means it has no prior offset — triggering a full snapshot transfer.

## Wire format example

```text
Replica -> Master: PSYNC ? -1
```

## Step by step

1. Implement **Send handshake (3/3)** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 30`.
4. Confirm your implementation covers these test cases: `replica sends psync`.
5. Run `python tester.py 30` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 30
```

## Common mistakes

- Sending `PSYNC` before waiting for `+OK` to the `REPLCONF` commands.
