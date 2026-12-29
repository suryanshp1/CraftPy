---
order: 1
id: memtable-put-get
title: Memtable put and get
difficulty: very_easy
extension: base
estimate: 20
concepts:
- Memtable
- Write-Ahead Log
- CLI persistence
- UTF-8 keys and values
test: test_01_memtable_put_get.py
hints:
- Create `<db_dir>` with `Path(db_dir).mkdir(parents=True, exist_ok=True)` before touching `wal.log`.
- Append each `put` to `wal.log` using a length-prefixed frame `[4B length BE][4B crc32 BE][JSON payload]` and call `f.flush()` so every CLI process sees earlier writes.
- On startup, replay `wal.log` into an in-memory `dict` (your Memtable). For `get`, print `NOT_FOUND` when the key is absent.
ref_files:
- app/main.py
check:
  question: Why does an LSM-Tree write mutations to an append-only WAL before updating the in-memory Memtable?
  options:
  - To compress keys immediately on disk
  - To guarantee durability across process restarts and crashes using sequential writes
  - Because Python dictionaries cannot store strings
  answer: 1
  explanation: The Memtable lives in RAM and vanishes when a process exits. Appending sequentially to the WAL makes every write durable at disk-append speed.
---

An LSM-Tree starts with a simple bet: **sequential writes beat random writes**. Instead of
updating B-tree pages in place on every write, incoming mutations go into an in-memory
structure called a **Memtable** while simultaneously being appended to a sequential
**Write-Ahead Log (WAL)** so nothing is lost when the process exits.

## Your task

Implement the CLI skeleton and the first two subcommands:

```bash
python -m app.main <db_dir> put <key> <value>
python -m app.main <db_dir> get <key>
```

- On startup, create `<db_dir>` if it does not exist yet and replay `wal.log` (if present)
  into an in-memory Memtable dictionary.
- `put <key> <value>` — persist the write to `wal.log`, update the Memtable, and print `OK`
  to `stdout`.
- `get <key>` — look up `<key>` in the Memtable and print its value to `stdout`, or
  `NOT_FOUND` if the key has never been written.
- Overwriting an existing key with a new `put` replaces its value so subsequent `get` calls
  return the latest write.

## What you need to know

Because each test invocation launches a fresh `python -m app.main` process, your Memtable
is rebuilt from `wal.log` every time your program starts. Writing a clean binary frame
format right from Stage 1 saves you from rewriting the WAL in Stage 3:

```text
[4B payload_len (uint32 BE)][4B crc32 (uint32 BE)][UTF-8 JSON payload]
```

Using `struct.Struct(">II")`, `zlib.crc32(payload) & 0xFFFFFFFF`, and compact JSON
(`{"op":"PUT","key":key,"value":value}`) keeps every record self-contained, fast to parse,
and ready for corruption recovery later.

Keys and values may contain Unicode characters, spaces, or empty strings, so encode both
as UTF-8 bytes rather than assuming ASCII.

## Step by step

1. Parse `<db_dir>`, `<command>`, and remaining arguments from `sys.argv[1:]`. Exit with a
   non-zero status and print usage to `stderr` if arguments are missing or invalid.
2. Create an `LSMTree` class that ensures `db_dir` exists and replays `wal.log` into
   `self.memtable: dict[bytes, bytes]`.
3. Implement `put(key, value)` to append a length-prefixed JSON frame to `wal.log` in `"ab"`
   mode, flush and `os.fsync()` it, then update `self.memtable`.
4. Implement `get(key)` to return the decoded UTF-8 value from `self.memtable` or `None`
   when missing.
5. Wire `put` to print `OK` and `get` to print the value or `NOT_FOUND`.

## Try it yourself

```bash
python -m app.main /tmp/lsm-demo put user:1 alice
# OK
python -m app.main /tmp/lsm-demo get user:1
# alice
python -m app.main /tmp/lsm-demo put user:1 bob
# OK
python -m app.main /tmp/lsm-demo get user:1
# bob
python -m app.main /tmp/lsm-demo get user:missing
# NOT_FOUND
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to call `mkdir(parents=True, exist_ok=True)`** — the tester passes a fresh
  subdirectory path that may not exist yet.
- **Not calling `f.flush()` or `os.fsync()` after writing the WAL** — if a process exits
  abruptly or buffers output, the next invocation reads an incomplete file.
- **Printing debug messages to `stdout`** — the tester matches exact `stdout` lines. Put
  diagnostics on `stderr` with `file=sys.stderr`.
- **Using `"w"` instead of `"ab"` when opening `wal.log`** — truncating the WAL on every
  `put` wipes out all previous keys.
