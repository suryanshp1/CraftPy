---
order: 8
id: rdb-file-config
title: RDB file config
difficulty: easy
extension: persistence-rdb
estimate: 20
concepts:
  - CLI flags
  - argparse
  - CONFIG GET
test: test_08_rdb_file_config.py
hints:
  - Add `--dir` (default `.`) and `--dbfilename` (default `dump.rdb`) to `argparse`.
  - Handle `CONFIG GET dir` and `CONFIG GET dbfilename` returning `[param, value]`.
ref_files:
  - app/rdb.py
  - app/main.py
---

> **Extension:** `persistence-rdb` — builds on the base server.

Accept `--dir` and `--dbfilename` CLI flags and reply to `CONFIG GET <param>`.

## What you need to know

Redis reports runtime settings via `CONFIG GET <parameter>`, returning a flat 2-element RESP2 array `[parameter_name, value]`. Keep parameter lookup case-insensitive.

## Wire format example

```text
CONFIG GET dir -> *2\r\n$3\r\ndir\r\n$4\r\n/tmp\r\n
```

## Step by step

1. Implement **RDB file config** in `app/rdb.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Validate RDB binary boundaries carefully: big-endian magic/version header, length-encoded ints (2-bit prefix), little-endian expiries, and CRC64/EOF handling.
3. Update `app/rdb.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 8`.
4. Confirm your implementation covers these test cases: `rdb config get`.
5. Run `python tester.py 8` to confirm every earlier base and `persistence-rdb` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 8
```

## Common mistakes

- Returning a single bulk string instead of a 2-element array `[param, value]`.
- Failing to support `--port` alongside `--dir`/`--dbfilename`.
