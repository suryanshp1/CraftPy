---
order: 37
id: acks-with-no-commands
title: ACKs with no commands
difficulty: easy
extension: replication
estimate: 25
concepts:
  - REPLCONF GETACK
  - REPLCONF ACK
test: test_37_acks_with_no_commands.py
hints:
  - Match `cmd == "REPLCONF"` and `args[1].upper() == b"GETACK"`.
  - Reply `encode_command("REPLCONF", "ACK", str(offset))`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Respond to `REPLCONF GETACK *` from the master with `REPLCONF ACK 0` when no commands preceded it.

## What you need to know

Even though replicas stay silent for normal propagated commands, `REPLCONF GETACK *` explicitly requires an array reply containing the byte offset processed **before** this `GETACK` command.

## Wire format example

```text
Master: REPLCONF GETACK *
Replica: REPLCONF ACK 0
```

## Step by step

1. Implement **ACKs with no commands** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 37`.
4. Confirm your implementation covers these test cases: `replica ack no commands`.
5. Run `python tester.py 37` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 37
```

## Common mistakes

- Using a simple string reply instead of a 3-element RESP2 array.
