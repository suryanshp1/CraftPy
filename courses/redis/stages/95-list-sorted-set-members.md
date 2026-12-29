---
order: 95
id: list-sorted-set-members
title: List sorted set members
difficulty: easy
extension: sorted-sets
estimate: 20
concepts:
  - ZRANGE
  - ascending order
test: test_95_list_sorted_set_members.py
hints:
  - Reuse the same inclusive clamp logic as `LRANGE`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_95_list_sorted_set_members.py` and re-run `python tester.py --only 95 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Implement `ZRANGE <key> <start> <stop>` returning member names inclusively in ascending `(score, member)` order.

## What you need to know

Return `*0\r\n` if the key is missing or the range is empty.

## Wire format example

```text
ZRANGE z 0 2 -> ["a", "aa", "b"]
```

## Step by step

1. Parse the command and arguments for **List sorted set members** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 95`.
4. Confirm your implementation covers these test cases: `zrange positive`.
5. Run `python tester.py 95` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 95
```

## Common mistakes

- Forgetting `+ 1` on the stop index.
