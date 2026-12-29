---
order: 92
id: create-a-sorted-set
title: Create a sorted set
difficulty: easy
extension: sorted-sets
estimate: 15
concepts:
  - ZADD
  - zset
test: test_92_create_a_sorted_set.py
hints:
  - Store as `Entry("zset", dict[str, float])`.
  - Report `"zset"` from `TYPE <key>`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Implement `ZADD <key> <score> <member>` creating a sorted set and returning `:1\r\n`.

## What you need to know

Sorted sets map unique string members to floating-point scores and order them by `(score, member)` ascending.

## Wire format example

```text
ZADD scores 1.5 alice -> :1\r\n
```

## Step by step

1. Parse the command and arguments for **Create a sorted set** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 92`.
4. Confirm your implementation covers these test cases: `create sorted set`.
5. Run `python tester.py 92` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 92
```

## Common mistakes

- Storing scores as integers instead of `float` breaks fractional scores like `1.5`.
