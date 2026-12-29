---
order: 27
id: initial-replication-id-and-offset
title: Initial replication ID and offset
difficulty: easy
extension: replication
estimate: 15
concepts:
  - master_replid
  - master_repl_offset
test: test_27_initial_replication_id_and_offset.py
hints:
  - Use `secrets.token_hex(20)` for a 40-character hex replication ID.
  - Initialize `master_repl_offset = 0`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Include a 40-character `master_replid` and initial `master_repl_offset:0` in `INFO replication`.

## What you need to know

Masters generate a pseudo-random 40-character hex/alphanumeric replication ID (`secrets.token_hex(20)`) and start with byte offset `0`.

## Wire format example

```text
master_replid:<40 chars>\r\nmaster_repl_offset:0
```

## Step by step

1. Parse the command and arguments for **Initial replication ID and offset** in `app/resp.py` and dispatch it to `app/replication.py` from `app/main.py`.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 27`.
4. Confirm your implementation covers these test cases: `initial replid and offset`.
5. Run `python tester.py 27` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 27
```

## Common mistakes

- Generating a replication ID shorter or longer than 40 characters.
