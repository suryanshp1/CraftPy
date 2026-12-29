---
order: 15
id: aof-options-from-flags
title: AOF options from flags
difficulty: easy
extension: persistence-aof
estimate: 15
concepts:
  - argparse
  - AOF flags
test: test_15_aof_options_from_flags.py
hints:
  - Add all four flags to `argparse.ArgumentParser` with Redis defaults.
  - Normalize `appendonly` and `appendfsync` to lowercase.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Accept `--appendonly`, `--appenddirname`, `--appendfilename`, and `--appendfsync` CLI flags.

## What you need to know

Parse these four flags at startup and wire them into both your AOF manager and `CONFIG GET` replies.

## Wire format example

```text
--appendonly yes --appenddirname myaof --appendfilename custom.aof --appendfsync always
```

## Step by step

1. Implement **AOF options from flags** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 15`.
4. Confirm your implementation covers these test cases: `aof options from flags`.
5. Run `python tester.py 15` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 15
```

## Common mistakes

- Hardcoding default strings in `CONFIG GET` instead of reading parsed CLI args.
