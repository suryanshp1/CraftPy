---
order: 43
id: create-a-stream
title: Create a stream
difficulty: medium
extension: streams
estimate: 25
concepts:
  - XADD
  - streams
test: test_43_create_a_stream.py
hints:
  - Store each stream entry as `((ms, seq), id_str, [(k, v), ...])`.
  - Notify stream waiters (`stream_cond.notify_all()`) after appending.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Implement `XADD <key> <id> <field> <value> [...]` to create and append to a stream.

## What you need to know

A stream is an append-only log of `(id, field_value_pairs)` ordered by `(millisecondsTime, sequenceNumber)`. `XADD` returns the added entry ID as a bulk string.

## Wire format example

```text
XADD events 1526919030474-0 temp 36 -> "1526919030474-0"
```

## Step by step

1. Parse the command and arguments for **Create a stream** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 43`.
4. Confirm your implementation covers these test cases: `create stream`.
5. Run `python tester.py 43` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 43
```

## Common mistakes

- Returning a simple string instead of a bulk string for the entry ID.
