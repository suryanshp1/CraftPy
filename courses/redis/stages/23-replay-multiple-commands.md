---
order: 23
id: replay-multiple-commands
title: Replay multiple commands
difficulty: medium
extension: persistence-aof
estimate: 20
concepts:
  - AOF replay
  - INCR
  - ordering
test: test_23_replay_multiple_commands.py
hints:
  - Loop until the end of the byte buffer, stopping cleanly on partial frames.
  - Apply every command through the exact same executor as live clients (with `from_replay=True`).
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Replay multiple commands in order so overwrites and increments produce the exact final state.

## What you need to know

Stop gracefully if the tail of the AOF contains an incomplete/truncated command frame rather than crashing the server.

## Wire format example

```text
SET a 1 -> SET b 2 -> SET a 3 -> INCR counter -> INCR counter
```

## Step by step

1. Implement **Replay multiple commands** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 23`.
4. Confirm your implementation covers these test cases: `aof replay multiple commands`.
5. Run `python tester.py 23` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 23
```

## Common mistakes

- Skipping `INCR` during replay or failing to stop on trailing partial frames.
