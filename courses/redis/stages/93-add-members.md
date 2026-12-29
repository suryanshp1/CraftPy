---
order: 93
id: add-members
title: Add members
difficulty: medium
extension: sorted-sets
estimate: 15
concepts:
  - ZADD
  - update score
test: test_93_add_members.py
hints:
  - Increment `added` only `if member not in zmap:`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_93_add_members.py` and
    re-run `python tester.py --only 93 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Update existing members' scores in place and return only the count of **newly added** members.

## What you need to know

Also support multiple `score member` pairs in one `ZADD` call.

## Wire format example

```text
ZADD z 5 a (already exists) -> :0\r\n
```

## Step by step

1. Parse the command and arguments for **Add members** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 93`.
4. Confirm your implementation covers these test cases: `zadd update members`.
5. Run `python tester.py 93` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 93
```

## Common mistakes

- Counting score updates in the returned integer.
