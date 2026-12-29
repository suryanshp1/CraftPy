---
order: 33
id: empty-rdb-transfer
title: Empty RDB transfer
difficulty: easy
extension: replication
estimate: 25
concepts:
  - RDB transfer
  - wire framing
test: test_33_empty_rdb_transfer.py
hints:
  - Send `f"${len(rdb)}\r\n".encode() + rdb` with no trailing CRLF.
  - Register the connection in your master's replica list right after sending the RDB.
ref_files:
  - app/replication.py
  - app/rdb.py
---

> **Extension:** `replication` — builds on the base server.

Immediately after `+FULLRESYNC`, send an empty RDB file as `$<len>\r\n<bytes>`.

## What you need to know

Critical Redis quirk: unlike standard bulk strings, the RDB transfer payload has **NO trailing `\r\n`** after the raw bytes! The very next byte after the RDB file is the `*` of the first propagated command.

## Wire format example

```text
$<len>\r\n<raw RDB bytes> (NO trailing \r\n!)
```

## Step by step

1. Implement **Empty RDB transfer** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 33`.
4. Confirm your implementation covers these test cases: `master sends empty rdb`.
5. Run `python tester.py 33` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 33
```

## Common mistakes

- Appending `\r\n` after the RDB bytes shifts the replica's parser off by 2 bytes!
