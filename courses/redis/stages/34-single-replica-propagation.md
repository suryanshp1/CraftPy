---
order: 34
id: single-replica-propagation
title: Single-replica propagation
difficulty: medium
extension: replication
estimate: 25
concepts:
  - command propagation
  - write forwarding
test: test_34_single_replica_propagation.py
hints:
  - Track connected replicas as `ReplicaConn` objects with a `send_lock`.
  - Increment `master_repl_offset += len(payload)` on every propagated command.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Propagate write commands received by the master to its connected replica.

## What you need to know

After a replica finishes `PSYNC`, keep its socket open and send every mutating command encoded as a RESP2 array. Guard socket writes with a per-replica lock.

## Wire format example

```text
Client -> Master: SET foo 1
Master -> Replica: *3\r\n$3\r\nSET\r\n$3\r\nfoo\r\n$1\r\n1\r\n
```

## Step by step

1. Implement **Single-replica propagation** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 34`.
4. Confirm your implementation covers these test cases: `single replica propagation`.
5. Run `python tester.py 34` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 34
```

## Common mistakes

- Propagating read commands like `GET` or `PING`.
- Closing the replica socket right after `PSYNC`.
