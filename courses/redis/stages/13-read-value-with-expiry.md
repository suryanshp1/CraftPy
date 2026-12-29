---
order: 13
id: read-value-with-expiry
title: Read value with expiry
difficulty: medium
extension: persistence-rdb
estimate: 25
concepts:
  - RDB expiry
  - "0xFC"
  - "0xFD"
  - little-endian
test: test_13_read_value_with_expiry.py
hints:
  - Use `struct.unpack_from('<Q', data, pos)[0]` for `0xFC` and `struct.unpack_from('<I', data,
    pos)[0] * 1000` for `0xFD`.
  - Filter out expired keys both on load and lazily during `GET`/`KEYS`.
ref_files:
  - app/rdb.py
  - app/main.py
---

> **Extension:** `persistence-rdb` — builds on the base server.

Decode RDB millisecond (`0xFC`) and second (`0xFD`) expiry timestamps and skip expired keys.

## What you need to know

Unlike RDB length encodings (big-endian), expiry timestamps are **little-endian**: `0xFC` is an 8-byte unsigned int in milliseconds (`<Q`), and `0xFD` is a 4-byte unsigned int in seconds (`<I`, multiplied by 1000).

## Wire format example

```text
0xFC <uint64 LE ms> 0x00 <key> <val>
```

## Step by step

1. Parse the command and arguments for **Read value with expiry** in `app/resp.py` and dispatch it to `app/rdb.py` from `app/main.py`.
2. Validate RDB binary boundaries carefully: big-endian magic/version header, length-encoded ints (2-bit prefix), little-endian expiries, and CRC64/EOF handling.
3. Update `app/rdb.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 13`.
4. Confirm your implementation covers these test cases: `rdb read with expiry`.
5. Run `python tester.py 13` to confirm every earlier base and `persistence-rdb` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 13
```

## Common mistakes

- Unpacking expiry timestamps as big-endian (`>Q`/`>I`) instead of little-endian (`<Q`/`<I`).
- Returning expired keys in `KEYS *`.
