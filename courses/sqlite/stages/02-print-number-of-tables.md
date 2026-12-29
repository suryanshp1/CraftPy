---
order: 2
id: print-number-of-tables
title: Print number of tables
difficulty: hard
extension: base
estimate: 35
concepts:
- B-tree page header
- page 1 offset
- cell count
test: test_02_table_count.py
hints:
- Page 1 holds the `sqlite_schema` table, and its B-tree page header starts at byte offset **100** (right
  after the database file header).
- On a table leaf page (`0x0d`), the 2-byte big-endian **number of cells** lives 3 bytes into the B-tree
  page header — so byte offset `103` on page 1.
- When you parse records in stage 3, filter `type == "table"` so indexes don't inflate the count.
ref_files:
- app/main.py
check:
  question: In a SQLite varint, what does a most-significant bit (MSB) of 1 mean?
  options:
  - The integer is negative
  - Another byte follows as part of the same varint
  - The integer is encoded in little-endian order
  answer: 1
  explanation: 'In the first 8 bytes of a SQLite varint, bit 7 (0x80) is a continuation flag: 1 means
    keep reading, 0 means stop.'
---

Every SQLite database stores its schema (tables, indexes, views, triggers) inside a special
internal table called **`sqlite_schema`** (historically `sqlite_master`). That table always
starts on **page 1**.

## Your task

Extend `.dbinfo` so it prints both the page size and the number of tables:

```
database page size: 4096
number of tables: 3
```

Note: SQLite automatically creates an internal `sqlite_sequence` table when a table uses
`AUTOINCREMENT`. That row has `type = 'table'` in `sqlite_schema`, so **it counts** toward
`number of tables` (matching `sqlite_schema` table rows).

## What you need to know

Page 1 is unique: its first **100 bytes** are the database file header, so the B-tree page
header starts at offset **100**. Every other page starts its B-tree header at offset **0**.

Here is the layout of a B-tree page header:

| Offset (from header start) | Size | Meaning |
|---|---|---|
| `0` | 1 byte | Page type (`0x0d` = table leaf, `0x05` = table interior, `0x0a` = index leaf, `0x02` = index interior) |
| `1` | 2 bytes | First freeblock offset |
| `3` | 2 bytes | **Number of cells** on this page (big-endian) |
| `5` | 2 bytes | Start of cell content area |
| `7` | 1 byte | Fragmented free bytes |
| `8` | 4 bytes | Right-most pointer (**interior pages `0x02`/`0x05` only**) |

For a database with a handful of tables (and no indexes), page 1 is a table leaf page (`0x0d`)
where each cell is one table entry in `sqlite_schema`. Reading `cell_count` at offset `100 + 3`
gives you the count right away!

## Step by step

1. After reading the 100-byte database header, seek to offset `100` (the start of page 1's B-tree header).
2. Read the 8-byte B-tree leaf header.
3. Read the 2-byte big-endian unsigned integer at offset `3` within that header (`103` in the file).
4. Print:
   ```python
   print(f"database page size: {page_size}")
   print(f"number of tables: {number_of_tables}")
   ```

## Run the tests

```bash
python tester.py
```

## Looking ahead

Once you implement varint and record decoding in Stage 3, replace the raw cell-count shortcut
with counting actual `sqlite_schema` rows where `type == "table"`. That way your `.dbinfo`
stays accurate even when the database contains indexes (`CREATE INDEX`) or spans multiple pages.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 2
python tester.py 2
```

Use `python tester.py -v 2` if you want the full pytest assertion diff.

## Common mistakes

- **Using `int.from_bytes(..., "little")` instead of `"big"`** — SQLite page headers, cell pointers, and varints are all big-endian.
- **Assuming root page offsets start at 0** — page 1 includes a 100-byte database file header before its B-tree page header begins.
- **Ignoring the MSB continuation bit on varints** — stop reading when `(b & 0x80) == 0` (except the 9th byte uses all 8 bits).
