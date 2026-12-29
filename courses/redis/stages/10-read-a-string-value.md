---
order: 10
id: read-a-string-value
title: Read a string value
difficulty: medium
extension: persistence-rdb
estimate: 25
concepts:
  - RDB string encoding
  - GET
test: test_10_read_a_string_value.py
hints:
  - Support `0xC0`/`0xC1`/`0xC2` integer-encoded strings (8-, 16-, 32-bit signed little-endian).
  - Store raw bytes so binary values remain lossless.
ref_files:
  - app/rdb.py
  - app/main.py
---

> **Extension:** `persistence-rdb` — builds on the base server.

Store the decoded string value from the RDB file so `GET <key>` returns it.

## What you need to know

After reading the key string following value-type byte `0x00`, read the value string with the exact same length/string decoder and insert `(value, expiry_ms)` into your store.

## Wire format example

```text
GET strawberry -> $9\r\nblueberry\r\n
```

## Step by step

1. Parse the command and arguments for **Read a string value** in `app/resp.py` and dispatch it to `app/rdb.py` from `app/main.py`.
2. Validate RDB binary boundaries carefully: big-endian magic/version header, length-encoded ints (2-bit prefix), little-endian expiries, and CRC64/EOF handling.
3. Update `app/rdb.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 10`.
4. Confirm your implementation covers these test cases: `rdb read string value`.
5. Run `python tester.py 10` to confirm every earlier base and `persistence-rdb` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 10
```

## Common mistakes

- Decoding `0xC0` integers as ASCII bytes instead of unpacking with `struct.unpack_from`.
- Skipping the value bytes without advancing the offset.
