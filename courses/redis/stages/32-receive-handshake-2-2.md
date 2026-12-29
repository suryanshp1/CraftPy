---
order: 32
id: receive-handshake-2-2
title: Receive handshake (2/2)
difficulty: easy
extension: replication
estimate: 20
concepts:
  - PSYNC
  - FULLRESYNC
test: test_32_receive_handshake_2_2.py
hints:
  - Format `f"+FULLRESYNC {replid} {offset}\r\n"` as a simple string.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_32_receive_handshake_2_2.py` and re-run `python tester.py --only 32 -v` to inspect
    any mismatch.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

On the master, respond to `PSYNC ? -1` with `+FULLRESYNC <replid> 0\r\n`.

## What you need to know

Include the server's exact 40-character `master_replid` and current `master_repl_offset`.

## Wire format example

```text
Master -> Replica: +FULLRESYNC <40-char-replid> 0\r\n
```

## Step by step

1. Implement **Receive handshake (2/2)** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 32`.
4. Confirm your implementation covers these test cases: `master receive psync`.
5. Run `python tester.py 32` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 32
```

## Common mistakes

- Hardcoding a static offset or mismatched replication ID.
