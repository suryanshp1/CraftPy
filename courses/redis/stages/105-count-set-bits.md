---
order: 105
id: count-set-bits
title: Count set bits
difficulty: medium
extension: bitmaps
estimate: 20
concepts:
  - BITCOUNT
  - popcount
test: test_105_count_set_bits.py
hints:
  - Use `sum(b.bit_count() for b in slice_bytes)`.
  - Return `0` for missing keys.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `bitmaps` — builds on the base server.

Implement `BITCOUNT <key> [start end [BYTE|BIT]]` returning the total number of set bits.

## What you need to know

Python 3.10+ provides `int.bit_count()` in C! Support optional inclusive `start`/`end` byte (default) or bit ranges, including negative indexes.

## Wire format example

```text
BITCOUNT foobar -> :26\r\n
BITCOUNT foobar 0 0 -> :4\r\n
```

## Step by step

1. Parse the command and arguments for **Count set bits** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 105`.
4. Confirm your implementation covers these test cases: `bitcount`.
5. Run `python tester.py 105` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 105
```

## Common mistakes

- Forgetting negative range indexes or `BIT` mode.
