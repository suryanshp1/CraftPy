---
order: 83
id: blocking-retrieval
title: Blocking retrieval
difficulty: medium
extension: lists
estimate: 30
concepts:
  - BLPOP
  - FIFO waiters
  - Condition
test: test_83_blocking_retrieval.py
hints:
  - Use `threading.Condition(self.lock)` shared with `RPUSH`/`LPUSH`.
  - Return `[key.encode(), val]`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Implement blocking `BLPOP <key> [<key> ...] 0` waiting until an element is pushed.

## What you need to know

Track a FIFO wait queue per key so the longest-waiting client gets the next pushed element, and return `[key, value]` as a 2-element RESP2 array.

## Wire format example

```text
BLPOP q 0 -> ["q", "job1"]
```

## Step by step

1. Parse the command and arguments for **Blocking retrieval** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 83`.
4. Confirm your implementation covers these test cases: `blpop blocking`.
5. Run `python tester.py 83` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 83
```

## Common mistakes

- Busy-polling with `time.sleep()`.
- Forgetting to call `notify_all()` in `RPUSH`/`LPUSH`.
