---
order: 11
id: read-multiple-keys
title: Read multiple keys
difficulty: medium
extension: persistence-rdb
estimate: 20
concepts:
  - RDB loop
  - KEYS *
test: test_11_read_multiple_keys.py
hints:
  - Reset `expiry_ms = None` after inserting each key-value pair.
  - Do not stop after reading a single key.
ref_files:
  - app/rdb.py
  - app/main.py
---

> **Extension:** `persistence-rdb` — builds on the base server.

Continue parsing all key-value pairs in the RDB database until the `0xFF` EOF opcode.

## What you need to know

Make sure your parser loops cleanly through every entry in the database section and matches `KEYS` patterns using `fnmatch.fnmatchcase`.

## Wire format example

```text
KEYS * -> *3\r\n$5\r\nalpha\r\n$4\r\nbeta\r\n$5\r\ngamma\r\n
```

## Step by step

1. Parse the command and arguments for **Read multiple keys** in `app/resp.py` and dispatch it to `app/rdb.py` from `app/main.py`.
2. Validate RDB binary boundaries carefully: big-endian magic/version header, length-encoded ints (2-bit prefix), little-endian expiries, and CRC64/EOF handling.
3. Update `app/rdb.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 11`.
4. Confirm your implementation covers these test cases: `rdb read multiple keys`.
5. Run `python tester.py 11` to confirm every earlier base and `persistence-rdb` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 11
```

## Common mistakes

- Forgetting to reset `expiry_ms = None`, which leaks one key's TTL onto the next key.
