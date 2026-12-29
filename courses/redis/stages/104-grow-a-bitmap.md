---
order: 104
id: grow-a-bitmap
title: Grow a bitmap
difficulty: easy
extension: bitmaps
estimate: 15
concepts:
  - zero padding
  - sparse grow
test: test_104_grow_a_bitmap.py
hints:
  - Initialize newly grown bytes to zero before setting the target bit.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_104_grow_a_bitmap.py`
    and re-run `python tester.py --only 104 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Automatically grow the bitmap with zero bytes (`\x00`) when setting a bit beyond the current length.

## What you need to know

Calculate `byte_idx = offset // 8` and extend with `b"\x00" * (byte_idx + 1 - len(buf))`.

## Wire format example

```text
SETBIT g 15 1 -> GET g == b"\x00\x01"
```

## Step by step

1. Parse the command and arguments for **Grow a bitmap** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 104`.
4. Confirm your implementation covers these test cases: `grow bitmap`.
5. Run `python tester.py 104` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 104
```

## Common mistakes

- Growing by only 1 byte instead of `byte_idx + 1 - len(buf)`.
