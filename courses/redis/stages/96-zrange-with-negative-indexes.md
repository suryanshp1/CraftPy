---
order: 96
id: zrange-with-negative-indexes
title: ZRANGE with negative indexes
difficulty: easy
extension: sorted-sets
estimate: 15
concepts:
  - ZRANGE
  - negative indices
test: test_96_zrange_with_negative_indexes.py
hints:
  - Map `s = n + start if start < 0 else start` and clamp `s = max(0, s)`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_96_zrange_with_negative_indexes.py` and re-run `python tester.py --only 96 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Support negative indexes in `ZRANGE` (`-1` = highest-ranked member).

## What you need to know

Translate negative indices against the sorted set length before clamping.

## Wire format example

```text
ZRANGE z -2 -1 -> ["c", "d"]
```

## Step by step

1. Parse the command and arguments for **ZRANGE with negative indexes** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 96`.
4. Confirm your implementation covers these test cases: `zrange negative`.
5. Run `python tester.py 96` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 96
```

## Common mistakes

- Skipping negative index handling on `start` or `stop`.
