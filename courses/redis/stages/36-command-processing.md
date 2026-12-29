---
order: 36
id: command-processing
title: Command processing
difficulty: hard
extension: replication
estimate: 30
concepts:
  - replica stream loop
  - silent apply
test: test_36_command_processing.py
hints:
  - Use `read_rdb_bulk()` with no trailing CRLF.
  - Call `apply_cmd(args)` with `from_master=True` without writing any reply to the master socket.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

On the replica, swallow the RDB payload and silently apply incoming propagated commands.

## What you need to know

Do NOT send `+OK` replies back to the master for propagated `SET`/`DEL`/etc. — the master's replica reader expects only `REPLCONF ACK` messages!

## Wire format example

```text
Master SET hello world -> Replica GET hello == "world"
```

## Step by step

1. Implement **Command processing** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 36`.
4. Confirm your implementation covers these test cases: `replica command processing`.
5. Run `python tester.py 36` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 36
```

## Common mistakes

- Sending `+OK` back to the master breaks the ACK parser.
- Using normal bulk-string reading (consuming 2 extra bytes) eats the `*3` prefix of the first command!
