---
order: 99
id: remove-a-member
title: Remove a member
difficulty: easy
extension: sorted-sets
estimate: 15
concepts:
  - ZREM
test: test_99_remove_a_member.py
hints:
  - Delete key if `not zmap` after removing members.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_99_remove_a_member.py`
    and re-run `python tester.py --only 99 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Implement `ZREM <key> <member> [...]` removing listed members and returning the count actually removed.

## What you need to know

Delete the sorted set key if removing its last member leaves it empty.

## Wire format example

```text
ZREM z b missing -> :1\r\n
```

## Step by step

1. Parse the command and arguments for **Remove a member** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 99`.
4. Confirm your implementation covers these test cases: `zrem`.
5. Run `python tester.py 99` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 99
```

## Common mistakes

- Returning the number of arguments instead of the number of removed members.
