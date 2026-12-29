---
order: 26
id: the-info-command-on-a-replica
title: The INFO command on a replica
difficulty: medium
extension: replication
estimate: 20
concepts:
  - --replicaof
  - role:slave
test: test_26_the_info_command_on_a_replica.py
hints:
  - Store `master_host, master_port = parts[0], int(parts[1])`.
  - Switch `role` to `"slave"` (Redis keeps the historical name `slave` in `INFO`).
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Parse `--replicaof "<host> <port>"` and report `role:slave` in `INFO replication`.

## What you need to know

Note that `--replicaof` is passed as a single quoted string containing host and port separated by whitespace. Split it with `replicaof.strip().split()`.

## Wire format example

```text
python -m app.main --port 6380 --replicaof "127.0.0.1 6379"
```

## Step by step

1. Parse the command and arguments for **The INFO command on a replica** in `app/resp.py` and dispatch it to `app/replication.py` from `app/main.py`.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 26`.
4. Confirm your implementation covers these test cases: `info replica role`.
5. Run `python tester.py 26` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 26
```

## Common mistakes

- Expecting two separate CLI arguments instead of splitting the single string argument.
