---
order: 12
id: read-multiple-string-values
title: Read multiple string values
difficulty: medium
extension: persistence-rdb
estimate: 15
concepts:
  - RDB values
  - multi-key load
test: test_12_read_multiple_string_values.py
hints:
  - Test your decoder with short strings (<64 bytes), medium strings, and integer-encoded strings.
  - Store values as raw `bytes` so UTF-8 and binary strings round-trip identically.
ref_files:
  - app/rdb.py
  - app/main.py
---

> **Extension:** `persistence-rdb` — builds on the base server.

Verify every key loaded from a multi-key RDB snapshot serves its exact value.

## What you need to know

Double-check big-endian 14-bit lengths (`((b & 0x3F) << 8) | next_byte`) and multi-byte string boundaries when keys and values appear back-to-back.

## Wire format example

```text
GET apple -> red, GET banana -> yellow, GET grape -> purple
```

## Step by step

1. Parse the command and arguments for **Read multiple string values** in `app/resp.py` and dispatch it to `app/rdb.py` from `app/main.py`.
2. Validate RDB binary boundaries carefully: big-endian magic/version header, length-encoded ints (2-bit prefix), little-endian expiries, and CRC64/EOF handling.
3. Update `app/rdb.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 12`.
4. Confirm your implementation covers these test cases: `rdb read multiple values`.
5. Run `python tester.py 12` to confirm every earlier base and `persistence-rdb` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 12
```

## Common mistakes

- Off-by-one byte offset after reading metadata or resize-db sections.
