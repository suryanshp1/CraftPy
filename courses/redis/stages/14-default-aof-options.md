---
order: 14
id: default-aof-options
title: Default AOF options
difficulty: easy
extension: persistence-aof
estimate: 15
concepts:
  - AOF
  - CONFIG GET
  - defaults
test: test_14_default_aof_options.py
hints:
  - Add these four parameters to your `CONFIG GET` lookup map.
  - Return `[param_name, value]` as a 2-element RESP array.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Expose Redis's default AOF configuration via `CONFIG GET`.

## What you need to know

Default options match Redis 7: `appendonly = "no"`, `appenddirname = "appendonlydir"`, `appendfilename = "appendonly.aof"`, and `appendfsync = "everysec"`.

## Wire format example

```text
CONFIG GET appendonly -> ["appendonly", "no"]
```

## Step by step

1. Implement **Default AOF options** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 14`.
4. Confirm your implementation covers these test cases: `default aof options`.
5. Run `python tester.py 14` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 14
```

## Common mistakes

- Returning `"yes"` by default instead of `"no"`.
