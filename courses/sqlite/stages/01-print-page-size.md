---
order: 1
id: print-page-size
title: Print page size
difficulty: very_easy
extension: base
estimate: 15
concepts:
- binary files
- big-endian integers
- SQLite header
test: test_01_page_size.py
hints:
- Open the file in binary mode (`"rb"`), seek to byte offset `16`, and read `2` bytes.
- SQLite stores multi-byte integers in **big-endian** byte order (`int.from_bytes(data, "big")` or `struct.unpack(">H",
  data)[0]`).
- A stored value of `1` at offset 16 means a page size of `65536` bytes — don't forget that special case.
ref_files:
- app/main.py
check:
  question: Where is the 2-byte big-endian database page size stored in a SQLite file?
  options:
  - Bytes 0–1 (start of the file)
  - Bytes 16–17 inside the 100-byte database header
  - Bytes 98–99 at the end of the header
  answer: 1
  explanation: Bytes 0–15 are the magic string 'SQLite format 3\x00', and bytes 16–17 hold the big-endian
    uint16 page size (with 1 meaning 65536).
---

Every SQLite database lives in a single binary file divided into fixed-size **pages** (usually
4096 bytes). The very first 100 bytes of the file form the **database header**, which tells you
how to interpret every page that follows.

## Your task

When invoked with the `.dbinfo` command:

```bash
python -m app.main sample.db ".dbinfo"
```

Read the page size from the database header and print:

```
database page size: 4096
```

Do **not** import Python's `sqlite3` module — the whole point of this project is reading the
raw bytes yourself.

## What you need to know

| Byte offset | Size | Meaning |
|---|---|---|
| `0` | 16 bytes | Magic header string: `SQLite format 3\0` |
| `16` | 2 bytes | Database **page size** in bytes (big-endian unsigned integer) |

Two important details:

1. **Big-endian** means the most significant byte comes first. For example, `0x10 0x00` is
   `4096`, not `16`.
2. **Special value `1`**: because a 2-byte unsigned integer tops out at `65535`, SQLite
   encodes a page size of `65536` as `1`.

## Step by step

1. Open `database_file_path` in binary read mode (`"rb"`).
2. Read the first 100 bytes (or seek to offset `16` and read `2` bytes).
3. Decode the 2-byte big-endian unsigned integer. If it equals `1`, treat it as `65536`.
4. Print `f"database page size: {page_size}"`.

## Try it yourself

Run your program against any `.db` file:

```bash
python -m app.main path/to/sample.db ".dbinfo"
```

You can verify the page size with `python -c` using the `sqlite3` CLI or `xxd`:

```bash
xxd -l 20 path/to/sample.db
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `"r"` instead of `"rb"`** — binary files must be opened in binary mode.
- **Wrong endianness** — using `"little"` turns `0x10 0x00` into `16` instead of `4096`.
- **Forgetting `page_size == 1 -> 65536`** — tested explicitly in this stage.
- **Printing debug logs to stdout** — send debug output to `sys.stderr` so stdout stays clean.

### Wire layout — SQLite database header (first 100 bytes)

```text
Offset   Size  Field
──────   ────  ─────────────────────────────────────────
0          16  Magic header: "SQLite format 3\x00"
16          2  Page size in bytes (big-endian; 1 -> 65536)
18          1  File format write version
19          1  File format read version
...
100         8  Root B-tree page header (leaf table = 0x0d)
```
