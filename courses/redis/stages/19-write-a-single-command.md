---
order: 19
id: write-a-single-command
title: Write a single command
difficulty: hard
extension: persistence-aof
estimate: 25
concepts:
  - AOF logging
  - RESP serialization
  - fsync
test: test_19_write_a_single_command.py
hints:
  - Encode commands with `encode_command(*args)`.
  - Protect writes to the shared file handle with a `threading.Lock()`.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Append each mutating command to the incremental AOF file in RESP2 wire format.

## What you need to know

AOF stores the exact RESP2 array representation of every write command. Flush the buffer after writing, and call `os.fsync()` immediately when `appendfsync == "always"`.

## Wire format example

```text
SET foo bar -> appends *3\r\n$3\r\nSET\r\n$3\r\nfoo\r\n$3\r\nbar\r\n
```

## Step by step

1. Implement **Write a single command** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 19`.
4. Confirm your implementation covers these test cases: `aof write single command`.
5. Run `python tester.py 19` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 19
```

## Common mistakes

- Forgetting to flush Python's buffered file object before tests inspect the file.
- Logging the reply (`+OK`) instead of the command (`SET foo bar`).
