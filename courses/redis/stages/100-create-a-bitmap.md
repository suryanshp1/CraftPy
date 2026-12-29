---
order: 100
id: create-a-bitmap
title: Create a bitmap
difficulty: medium
extension: bitmaps
estimate: 20
concepts:
  - SETBIT
  - MSB ordering
test: test_100_create_a_bitmap.py
hints:
  - Validate `bit in (0, 1)` and `offset >= 0`.
  - Compute `byte_idx = offset // 8` and `bit_idx = 7 - (offset % 8)`.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Implement `SETBIT <key> <offset> <0|1>` returning the previous bit value.

## What you need to know

Redis bitmaps live directly in the string key space using **big-endian** bit ordering: offset `0` is the **most significant bit** (bit 7) of byte `0` (`bit_idx = 7 - (offset % 8)`).

## Wire format example

```text
SETBIT bm 0 1 -> :0\r\n
SETBIT bm 0 0 -> :1\r\n
```

## Step by step

1. Parse the command and arguments for **Create a bitmap** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 100`.
4. Confirm your implementation covers these test cases: `create bitmap`.
5. Run `python tester.py 100` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 100
```

## Common mistakes

- Using little-endian bit order (`offset % 8`) breaks compatibility with Redis strings.
