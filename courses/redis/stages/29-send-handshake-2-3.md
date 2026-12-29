---
order: 29
id: send-handshake-2-3
title: Send handshake (2/3)
difficulty: easy
extension: replication
estimate: 20
concepts:
  - REPLCONF
  - listening-port
  - capa psync2
test: test_29_send_handshake_2_3.py
hints:
  - Send `["REPLCONF", "listening-port", str(self.port)]` and read `+OK`.
  - Send `["REPLCONF", "capa", "psync2"]` and read `+OK`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

After receiving `+PONG`, send both `REPLCONF` commands to the master.

## What you need to know

Step 2 of the handshake tells the master which port the replica listens on and advertises `psync2` capability support.

## Wire format example

```text
REPLCONF listening-port <port>
REPLCONF capa psync2
```

## Step by step

1. Implement **Send handshake (2/3)** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 29`.
4. Confirm your implementation covers these test cases: `replica sends replconf`.
5. Run `python tester.py 29` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 29
```

## Common mistakes

- Forgetting to send the replica's actual `--port` value.
