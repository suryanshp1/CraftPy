---
order: 84
id: blocking-retrieval-with-timeout
title: Blocking retrieval with timeout
difficulty: medium
extension: lists
estimate: 20
concepts:
  - BLPOP
  - timeout
test: test_84_blocking_retrieval_with_timeout.py
hints:
  - Return `NULL_ARRAY` (`*-1\r\n`) when `deadline - time.monotonic() <= 0`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_84_blocking_retrieval_with_timeout.py` and re-run `python tester.py --only 84 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Support floating-point timeout seconds in `BLPOP`, returning `*-1\r\n` on expiry.

## What you need to know

Use `time.monotonic()` so system clock jumps never shorten or lengthen waits.

## Wire format example

```text
BLPOP empty_q 0.15 -> *-1\r\n
```

## Step by step

1. Parse the command and arguments for **Blocking retrieval with timeout** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 84`.
4. Confirm your implementation covers these test cases: `blpop timeout`.
5. Run `python tester.py 84` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 84
```

## Common mistakes

- Parsing timeout with `int()` instead of `float()` breaks fractional seconds like `0.15`.
