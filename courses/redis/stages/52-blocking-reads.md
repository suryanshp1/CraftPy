---
order: 52
id: blocking-reads
title: Blocking reads
difficulty: hard
extension: streams
estimate: 30
concepts:
  - XREAD BLOCK
  - Condition
  - timeout
test: test_52_blocking_reads.py
hints:
  - Compute `deadline = time.monotonic() + block_ms / 1000.0`.
  - Return null array `*-1\r\n` when the deadline expires with no entries.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Implement `XREAD BLOCK <ms>` using a condition variable, returning `*-1\r\n` on timeout.

## What you need to know

Never busy-poll with `time.sleep()`. Wait on `stream_cond.wait(timeout=rem)` and wake immediately when `XADD` calls `stream_cond.notify_all()`.

## Wire format example

```text
XREAD BLOCK 150 STREAMS s 0-0 -> *-1\r\n (on timeout)
```

## Step by step

1. Parse the command and arguments for **Blocking reads** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 52`.
4. Confirm your implementation covers these test cases: `xread blocking with timeout`.
5. Run `python tester.py 52` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 52
```

## Common mistakes

- Busy-polling wastes CPU and adds latency.
- Returning `*0\r\n` instead of `*-1\r\n` on timeout.
