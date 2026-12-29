---
order: 17
id: create-append-only-file
title: Create append-only file
difficulty: easy
extension: persistence-aof
estimate: 15
concepts:
  - AOF
  - incremental file
test: test_17_create_append_only_file.py
hints:
  - Touch/open `<appendfilename>.1.incr.aof` in `"ab"` mode.
  - Keep the handle open for fast sequential appends.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Create the incremental AOF file `<appendfilename>.1.incr.aof` on startup.

## What you need to know

Redis 7 names incremental log segments `<filename>.<seq>.incr.aof`. Open it in append-binary mode (`"ab"`) so existing data survives restarts.

## Wire format example

```text
<dir>/<appenddirname>/<appendfilename>.1.incr.aof
```

## Step by step

1. Implement **Create append-only file** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 17`.
4. Confirm your implementation covers these test cases: `create aof file`.
5. Run `python tester.py 17` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 17
```

## Common mistakes

- Opening with `"wb"` wipes out previously persisted commands on restart!
