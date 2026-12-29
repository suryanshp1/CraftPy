---
order: 106
id: and-two-bitmaps
title: AND two bitmaps
difficulty: medium
extension: bitmaps
estimate: 20
concepts:
  - BITOP AND
  - bitwise
test: test_106_and_two_bitmaps.py
hints:
  - Combine byte `i` with `val &= b[i]`, writing result to `dest`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_106_and_two_bitmaps.py`
    and re-run `python tester.py --only 106 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Implement `BITOP AND <dest> <k1> [<k2> ...]` combining byte arrays with bitwise AND and returning the result byte length.

## What you need to know

Store the resulting byte array at `<dest>` and return `:len(res)\r\n`.

## Wire format example

```text
BITOP AND dest k1 k2 -> :len\r\n
```

## Step by step

1. Parse the command and arguments for **AND two bitmaps** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 106`.
4. Confirm your implementation covers these test cases: `bitop and`.
5. Run `python tester.py 106` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 106
```

## Common mistakes

- Returning the result bytes instead of the byte length integer.
