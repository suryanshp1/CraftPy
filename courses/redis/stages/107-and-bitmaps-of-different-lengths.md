---
order: 107
id: and-bitmaps-of-different-lengths
title: AND bitmaps of different lengths
difficulty: medium
extension: bitmaps
estimate: 20
concepts:
  - BITOP AND
  - zero padding
test: test_107_and_bitmaps_of_different_lengths.py
hints:
  - Use `b[i] if i < len(b) else 0` when reading past the end of a shorter string.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_107_and_bitmaps_of_different_lengths.py` and re-run `python tester.py --only 107 -v`
    to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Pad shorter input strings with zero bytes (`0x00`) up to the length of the longest input string.

## What you need to know

Matches Redis's exact `BITOP` rule: result length is `max(len(s) for s in inputs)`, NOT `min(...)`!

## Wire format example

```text
short=0xff, long=0x0faa55 -> BITOP AND -> 0x0f0000 (len 3)
```

## Step by step

1. Parse the command and arguments for **AND bitmaps of different lengths** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 107`.
4. Confirm your implementation covers these test cases: `bitop and different lengths`.
5. Run `python tester.py 107` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 107
```

## Common mistakes

- Truncating the output to the shortest input length.
