---
order: 45
id: partially-auto-generated-ids
title: Partially auto-generated IDs
difficulty: medium
extension: streams
estimate: 20
concepts:
  - partial auto ID
  - <ms>-*
test: test_45_partially_auto_generated_ids.py
hints:
  - Still reject `ms` values smaller than `last_ms`.
  - Handle `0-*` on an empty stream producing `0-1`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Support `<ms>-*` IDs where the sequence number is auto-generated.

## What you need to know

If `ms` matches the last entry's ms, pick `last_seq + 1`. Otherwise pick `1` when `ms == 0` (to stay `> 0-0`) and `0` when `ms > 0`.

## Wire format example

```text
XADD s 0-* a 1 -> "0-1"
XADD s 1-* a 2 -> "1-0"
XADD s 1-* a 3 -> "1-1"
```

## Step by step

1. Parse the command and arguments for **Partially auto-generated IDs** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 45`.
4. Confirm your implementation covers these test cases: `partial auto ids`.
5. Run `python tester.py 45` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 45
```

## Common mistakes

- Generating `0-0` on an empty stream when `ms == 0`.
