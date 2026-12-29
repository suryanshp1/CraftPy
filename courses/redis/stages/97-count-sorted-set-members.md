---
order: 97
id: count-sorted-set-members
title: Count sorted set members
difficulty: easy
extension: sorted-sets
estimate: 10
concepts:
  - ZCARD
test: test_97_count_sorted_set_members.py
hints:
  - Return `0` if the key doesn't exist.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_97_count_sorted_set_members.py` and re-run `python tester.py --only 97 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Implement `ZCARD <key>` returning the number of members (`0` if missing).

## What you need to know

Simple O(1) dictionary length check under the lock.

## Wire format example

```text
ZCARD z -> :3\r\n
ZCARD missing -> :0\r\n
```

## Step by step

1. Parse the command and arguments for **Count sorted set members** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 97`.
4. Confirm your implementation covers these test cases: `zcard`.
5. Run `python tester.py 97` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 97
```

## Common mistakes

- Returning `$-1\r\n` instead of `:0\r\n`.
