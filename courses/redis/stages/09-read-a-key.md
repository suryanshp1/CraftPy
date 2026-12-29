---
order: 9
id: read-a-key
title: Read a key
difficulty: medium
extension: persistence-rdb
estimate: 30
concepts:
  - RDB binary format
  - opcodes
  - KEYS *
test: test_09_read_a_key.py
hints:
  - If `os.path.join(directory, filename)` does not exist, start cleanly with an empty store.
  - Skip the 9-byte header (`REDIS0011`), then loop on opcode bytes until `0xFF`.
  - "Implement length-prefixed integer decoding (top 2 bits: `00` 6-bit, `01` 14-bit, `10` 32-bit
    BE, `11` special int encoding)."
ref_files:
  - app/rdb.py
  - app/main.py
---

> **Extension:** `persistence-rdb` — builds on the base server.

Parse the binary RDB file on startup and return loaded keys for `KEYS *`.

## What you need to know

An RDB file starts with `REDIS` + 4-byte ASCII version (e.g. `0011`), followed by opcode sections: `0xFA` metadata, `0xFE` DB selector, `0xFB` resize-db, `0xFC`/`0xFD` expiry, value type `0x00` + key string + value string, and `0xFF` EOF + 8-byte checksum.

## Wire format example

```text
KEYS * -> *1\r\n$3\r\nfoo\r\n
```

## Step by step

1. Parse the command and arguments for **Read a key** in `app/resp.py` and dispatch it to `app/rdb.py` from `app/main.py`.
2. Validate RDB binary boundaries carefully: big-endian magic/version header, length-encoded ints (2-bit prefix), little-endian expiries, and CRC64/EOF handling.
3. Update `app/rdb.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 9`.
4. Confirm your implementation covers these test cases: `rdb read single key`.
5. Run `python tester.py 9` to confirm every earlier base and `persistence-rdb` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 9
```

## Common mistakes

- Crashing when the RDB file does not exist.
- Reading `0xFB` table sizes as raw single bytes instead of size-encoded lengths.
