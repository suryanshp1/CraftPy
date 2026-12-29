---
order: 98
id: retrieve-member-score
title: Retrieve member score
difficulty: medium
extension: sorted-sets
estimate: 15
concepts:
  - ZSCORE
  - float formatting
test: test_98_retrieve_member_score.py
hints:
  - Return `None` (`$-1\r\n`) when the key or member is absent.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_98_retrieve_member_score.py` and re-run `python tester.py --only 98 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `sorted-sets` — builds on the base server.

Implement `ZSCORE <key> <member>` returning the member's score as a bulk string (or `$-1\r\n`).

## What you need to know

Format floats cleanly with `format(score, ".17g")` so `1.0` renders as `"1"` and `3.5` renders as `"3.5"` — matching Redis.

## Wire format example

```text
ZSCORE z pi -> "3.5"
```

## Step by step

1. Parse the command and arguments for **Retrieve member score** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Sort members by `(float(score), member_name)` ascending, handle inclusive/exclusive bounds safely, and remove empty sorted-set keys after deletes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 98`.
4. Confirm your implementation covers these test cases: `zscore`.
5. Run `python tester.py 98` to confirm every earlier base and `sorted-sets` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 98
```

## Common mistakes

- Returning a RESP integer instead of a bulk string.
