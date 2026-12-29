---
order: 74
id: create-a-list
title: Create a list
difficulty: easy
extension: lists
estimate: 15
concepts:
  - RPUSH
  - lists
test: test_74_create_a_list.py
hints:
  - Return the integer length of the list after pushing.
  - Report `"list"` from `TYPE <key>`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Implement `RPUSH <key> <element>` to create a list and return its new length.

## What you need to know

Store lists as Python `list[bytes]` under `Entry("list", [...])`. Wake any blocked `BLPOP` waiters with `list_cond.notify_all()`.

## Wire format example

```text
RPUSH mylist a -> :1\r\n
```

## Step by step

1. Parse the command and arguments for **Create a list** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 74`.
4. Confirm your implementation covers these test cases: `create list`.
5. Run `python tester.py 74` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 74
```

## Common mistakes

- Returning `+OK` instead of the integer length.
