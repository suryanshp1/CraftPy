---
order: 103
id: read-bits-as-a-string
title: Read bits as a string
difficulty: easy
extension: bitmaps
estimate: 15
concepts:
  - GET
  - binary bulk strings
test: test_103_read_bits_as_a_string.py
hints:
  - Store raw `bytes` in `Entry("string", bytes(buf))`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_103_read_bits_as_a_string.py` and re-run `python tester.py --only 103 -v` to inspect
    any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `bitmaps` — builds on the base server.

Verify a bitmap built with `SETBIT` reads back directly as the corresponding byte string via `GET`.

## What you need to know

Setting bits 1 and 7 produces `0b01000001 = 0x41 = b"A"`.

## Wire format example

```text
SETBIT s 1 1, SETBIT s 7 1 -> GET s == b"A"
```

## Step by step

1. Parse the command and arguments for **Read bits as a string** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Respect Redis big-endian MSB-first bit numbering inside each byte (`7 - (offset % 8)`), auto-zero-extending backing bytearrays on `SETBIT` writes.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 103`.
4. Confirm your implementation covers these test cases: `read bits as string`.
5. Run `python tester.py 103` to confirm every earlier base and `bitmaps` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 103
```

## Common mistakes

- Storing a Python `list[int]` of bits instead of packed `bytes`.
