---
order: 42
id: the-type-command
title: The TYPE command
difficulty: easy
extension: streams
estimate: 15
concepts:
  - TYPE
  - metadata
test: test_42_the_type_command.py
hints:
  - Purge expired keys before checking type.
  - Return `SimpleString(...)`, not a bulk string.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Implement `TYPE <key>` returning a RESP2 simple string describing the key's value type.

## What you need to know

Return `+string`, `+list`, `+stream`, `+zset`, or `+none` (for missing or expired keys).

## Wire format example

```text
TYPE missing -> +none\r\n
TYPE s -> +string\r\n
```

## Step by step

1. Parse the command and arguments for **The TYPE command** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 42`.
4. Confirm your implementation covers these test cases: `type command`.
5. Run `python tester.py 42` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 42
```

## Common mistakes

- Returning a bulk string `$6\r\nstring\r\n` instead of `+string\r\n`.
