---
order: 46
id: fully-auto-generated-ids
title: Fully auto-generated IDs
difficulty: medium
extension: streams
estimate: 20
concepts:
  - full auto ID
  - "*"
test: test_46_fully_auto_generated_ids.py
hints:
  - "Check `if has_items and ms <= last_ms: ms, seq = last_ms, last_seq + 1`."
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_46_fully_auto_generated_ids.py` and re-run `python tester.py --only 46 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Support `*` IDs generating both timestamp (epoch ms) and sequence number automatically.

## What you need to know

Use `int(time.time() * 1000)`. If the clock hasn't advanced past `last_ms` (or jumped backward), reuse `last_ms` and increment `last_seq + 1` to guarantee strict monotonicity.

## Wire format example

```text
XADD s * a 1 -> "<epoch_ms>-0"
```

## Step by step

1. Parse the command and arguments for **Fully auto-generated IDs** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 46`.
4. Confirm your implementation covers these test cases: `full auto ids`.
5. Run `python tester.py 46` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 46
```

## Common mistakes

- Clock ties in tight loops creating duplicate IDs when not bumping `seq`.
