---
order: 54
id: blocking-reads-using
title: Blocking reads using $
difficulty: easy
extension: streams
estimate: 20
concepts:
  - XREAD BLOCK $
  - snapshot ID
test: test_54_blocking_reads_using.py
hints:
  - Resolve `$` to `entry.value[-1][0]` if non-empty, else `(0, 0)` before waiting.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_54_blocking_reads_using.py` and re-run `python tester.py --only 54 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Resolve `$` to each stream's current top ID at command arrival time.

## What you need to know

Consumers use `$` to mean "only give me new entries added *after* I started waiting". Snapshot the stream's top ID once when entering `xread()`, NOT on every wakeup!

## Wire format example

```text
XREAD BLOCK 1000 STREAMS s $
```

## Step by step

1. Parse the command and arguments for **Blocking reads using $** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 54`.
4. Confirm your implementation covers these test cases: `xread blocking dollar`.
5. Run `python tester.py 54` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 54
```

## Common mistakes

- Re-evaluating `$` after waking up hides the very entry that woke you up!
