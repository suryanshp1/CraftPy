---
order: 22
id: replay-a-single-command
title: Replay a single command
difficulty: hard
extension: persistence-aof
estimate: 30
concepts:
  - AOF recovery
  - RESP stream parsing
test: test_22_replay_a_single_command.py
hints:
  - Read manifest entries line by line (`file <name> seq <n> type <i>`).
  - Replay before calling `aof.init_files()` or pass `from_replay=True` to skip re-logging.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Parse and replay commands from the AOF file on server startup before accepting clients.

## What you need to know

Before opening the file for appending, parse concatenated RESP2 command arrays from each file listed in the manifest and execute them against the store with `from_replay=True` so they are NOT re-appended back into the log.

## Wire format example

```text
Startup replays SET replayed yes -> GET replayed == "yes"
```

## Step by step

1. Implement **Replay a single command** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 22`.
4. Confirm your implementation covers these test cases: `aof replay single command`.
5. Run `python tester.py 22` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 22
```

## Common mistakes

- Re-appending replayed commands duplicates the entire AOF on every restart!
