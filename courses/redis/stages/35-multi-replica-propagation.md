---
order: 35
id: multi-replica-propagation
title: Multi-replica propagation
difficulty: hard
extension: replication
estimate: 25
concepts:
  - fan-out
  - multi-replica
test: test_35_multi_replica_propagation.py
hints:
  - Store replicas in a list rather than a single `self.replica` attribute.
  - Remove disconnected replicas safely after failed sends.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Broadcast propagated commands to all connected replicas and prune dead sockets.

## What you need to know

Snapshot the replica list under the lock, send outside the lock so one slow replica never stalls others, and remove any replica whose `sendall()` raises `OSError`.

## Wire format example

```text
Master propagates SET k v to Replica 1 AND Replica 2
```

## Step by step

1. Implement **Multi-replica propagation** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 35`.
4. Confirm your implementation covers these test cases: `multi replica propagation`.
5. Run `python tester.py 35` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 35
```

## Common mistakes

- Overwriting the first replica when a second replica connects.
