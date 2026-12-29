---
order: 31
id: receive-handshake-1-2
title: Receive handshake (1/2)
difficulty: easy
extension: replication
estimate: 15
concepts:
  - master handshake
  - REPLCONF
test: test_31_receive_handshake_1_2.py
hints:
  - Return `SimpleString("OK")` for `REPLCONF` during the handshake.
  - Keep ACK handling (`REPLCONF ACK <offset>`) separate once a connection is promoted to a replica.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

On the master, respond `+OK\r\n` to incoming `REPLCONF` commands.

## What you need to know

Handle both `REPLCONF listening-port <port>` and `REPLCONF capa psync2` cleanly.

## Wire format example

```text
REPLCONF listening-port 6380 -> +OK\r\n
```

## Step by step

1. Implement **Receive handshake (1/2)** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 31`.
4. Confirm your implementation covers these test cases: `master receive replconf`.
5. Run `python tester.py 31` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 31
```

## Common mistakes

- Returning an unknown-command error for `REPLCONF`.
