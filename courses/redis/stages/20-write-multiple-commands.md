---
order: 20
id: write-multiple-commands
title: Write multiple commands
difficulty: medium
extension: persistence-aof
estimate: 15
concepts:
  - AOF ordering
  - durability
test: test_20_write_multiple_commands.py
hints:
  - Use a single file handle opened in `"ab"` mode.
  - Log writes only after the command executes successfully.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Append multiple commands sequentially while preserving exact execution order.

## What you need to know

Because AOF is an append-only redo log, order determines final state (`SET k1 v1` then `SET k1 v3` must replay to `v3`). Keep the lock across write + flush.

## Wire format example

```text
k1=v1, k2=v2, k1=v3 appended in order
```

## Step by step

1. Implement **Write multiple commands** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 20`.
4. Confirm your implementation covers these test cases: `aof write multiple commands`.
5. Run `python tester.py 20` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 20
```

## Common mistakes

- Re-opening and truncating the file on every write.
