---
order: 102
id: read-a-string-as-bits
title: Read a string as bits
difficulty: medium
extension: bitmaps
estimate: 15
concepts:
  - bit inspection
  - ASCII
test: test_102_read_a_string_as_bits.py
hints:
  - Double-check `bit_idx = 7 - (offset % 8)` against `'A'` (`01000001`).
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_102_read_a_string_as_bits.py` and re-run `python tester.py --only 102 -v` to inspect
    any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Read individual bits of a regular string value (`'A'` = `0x41` = `0b01000001`).

## What you need to know

Because strings and bitmaps share the exact same `bytes` representation, no conversion layer is needed!

## Wire format example

```text
SET s A -> GETBIT s 1 == 1, GETBIT s 7 == 1
```

## Step by step

1. Parse the command and arguments for **Read a string as bits** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 102`.
4. Confirm your implementation covers these test cases: `read string as bits`.
5. Run `python tester.py 102` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 102
```

## Common mistakes

- Decoding bytes to UTF-8 text before indexing bits fails for non-ASCII byte values.
