---
order: 94
id: retrieve-member-rank
title: Retrieve member rank
difficulty: medium
extension: sorted-sets
estimate: 20
concepts:
  - ZRANK
  - tie-breaking
test: test_94_retrieve_member_rank.py
hints:
  - "Sort with `key=lambda p: (p[0], p[1])`."
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_94_retrieve_member_rank.py` and re-run `python tester.py --only 94 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Implement `ZRANK <key> <member>` returning the 0-based ascending rank (tie-breaking lexicographically).

## What you need to know

Sort entries by `(score, member)`. Return `$-1\r\n` if the key or member does not exist.

## Wire format example

```text
ZRANK z alice -> :0\r\n
```

## Step by step

1. Parse the command and arguments for **Retrieve member rank** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 94`.
4. Confirm your implementation covers these test cases: `zrank`.
5. Run `python tester.py 94` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 94
```

## Common mistakes

- Sorting by score only gives unstable ranks when two members share a score.
