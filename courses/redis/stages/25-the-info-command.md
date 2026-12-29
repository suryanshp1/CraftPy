---
order: 25
id: the-info-command
title: The INFO command
difficulty: easy
extension: replication
estimate: 15
concepts:
  - INFO replication
  - bulk strings
test: test_25_the_info_command.py
hints:
  - Default `role` to `"master"` when `--replicaof` is omitted.
  - Return `f"role:{self.role}\r\n..."` as a bulk string.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Implement `INFO` (and `INFO replication`) returning a bulk string containing `role:master`.

## What you need to know

Redis returns `INFO` sections as CRLF-delimited `key:value` lines inside a single RESP2 bulk string.

## Wire format example

```text
INFO replication -> role:master\r\n...
```

## Step by step

1. Parse the command and arguments for **The INFO command** in `app/resp.py` and dispatch it to `app/replication.py` from `app/main.py`.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 25`.
4. Confirm your implementation covers these test cases: `info master role`.
5. Run `python tester.py 25` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 25
```

## Common mistakes

- Returning a simple string (`+role:master`) instead of a bulk string (`$<len>\r\n...`).
