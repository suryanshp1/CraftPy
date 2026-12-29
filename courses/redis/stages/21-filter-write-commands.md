---
order: 21
id: filter-write-commands
title: Filter write commands
difficulty: easy
extension: persistence-aof
estimate: 20
concepts:
  - write filtering
  - read commands
test: test_21_filter_write_commands.py
hints:
  - Check `cmd.upper() in WRITE_COMMANDS` inside `aof.append(args)`.
  - Include `SET`, `DEL`, `INCR`, `RPUSH`, `LPUSH`, `LPOP`, `XADD`, `ZADD`, `ZREM`, `SETBIT`,
    `BITOP`, `GEOADD`.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Filter out read-only commands so only state-mutating commands are appended to AOF.

## What you need to know

Logging `GET`, `PING`, `ECHO`, or `KEYS` wastes disk space and slows recovery. Maintain an explicit allow-list (`WRITE_COMMANDS`) of mutating commands.

## Wire format example

```text
PING, GET, ECHO, KEYS -> NOT written to AOF
```

## Step by step

1. Implement **Filter write commands** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 21`.
4. Confirm your implementation covers these test cases: `aof filter write commands`.
5. Run `python tester.py 21` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 21
```

## Common mistakes

- Logging `CONFIG GET`, `PING`, or `GET` into the AOF file.
