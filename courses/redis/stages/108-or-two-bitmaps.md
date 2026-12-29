---
order: 108
id: or-two-bitmaps
title: OR two bitmaps
difficulty: easy
extension: bitmaps
estimate: 15
concepts:
  - BITOP OR
  - XOR
  - NOT
test: test_108_or_two_bitmaps.py
hints:
  - Keep `AND`, `OR`, `XOR`, and `NOT` in one clean `store.bitop()` helper.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_108_or_two_bitmaps.py`
    and re-run `python tester.py --only 108 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Support `BITOP OR` (and `XOR`/`NOT`) following the same zero-padding rules.

## What you need to know

`BITOP OR` starts each output byte at `0x00` and ORs each source byte (`0` when past end). `BITOP NOT` accepts a single source key.

## Wire format example

```text
BITOP OR dest k1 k2 -> :max_len\r\n
```

## Step by step

1. Parse the command and arguments for **OR two bitmaps** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 108`.
4. Confirm your implementation covers these test cases: `bitop or`.
5. Run `python tester.py 108` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 108
```

## Common mistakes

- Initializing `OR` accumulator to `0xFF` instead of `0x00`.
