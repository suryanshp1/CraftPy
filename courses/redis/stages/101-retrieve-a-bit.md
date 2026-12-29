---
order: 101
id: retrieve-a-bit
title: Retrieve a bit
difficulty: easy
extension: bitmaps
estimate: 15
concepts:
  - GETBIT
test: test_101_retrieve_a_bit.py
hints:
  - Return `0` immediately when `byte_idx >= len(raw)`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_101_retrieve_a_bit.py`
    and re-run `python tester.py --only 101 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Implement `GETBIT <key> <offset>` returning `0` for unset bits, out-of-range offsets, or missing keys.

## What you need to know

Do NOT grow the underlying byte string on `GETBIT`.

## Wire format example

```text
GETBIT bm 3 -> :1\r\n
GETBIT bm 100 -> :0\r\n
```

## Step by step

1. Parse the command and arguments for **Retrieve a bit** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 101`.
4. Confirm your implementation covers these test cases: `getbit`.
5. Run `python tester.py 101` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 101
```

## Common mistakes

- Allocating zero bytes on read.
