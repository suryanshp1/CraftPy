---
order: 4
id: count-rows
title: Count rows in a table
difficulty: medium
extension: base
estimate: 30
concepts:
  - rootpage
  - multi-page access
  - basic SQL parsing
test: test_04_count_rows.py
hints:
  - Look up the table in your parsed `sqlite_schema` rows (case-insensitive match on `name`) and
    grab its `rootpage` integer (column index `3`).
  - Seek to byte offset `(rootpage - 1) * page_size` — page numbers in SQLite are **1-indexed**.
  - If the table's root page is a leaf page (`0x0d`), the row count is simply its `cell_count`
    (2-byte big-endian int at offset `3` of the page).
ref_files:
  - app/main.py
check:
  question: In a SQLite leaf table B-tree page (type `0x0d`), what 2-byte field tells you how many
    rows live on that page?
  options:
    - Byte offset 0 (page type)
    - Cell count at offset 3 within the page header
    - Page size at offset 16
  answer: 1
  explanation: Bytes 3–4 (big-endian uint16) of every B-tree page header store the number of cells
    (rows/keys) on that page.
---

Now that you can read `sqlite_schema`, you know where **every** table in the database lives:
its **`rootpage`** column tells you which page holds the root of that table's B-tree.

## Your task

Support `SELECT COUNT(*) FROM <table>` (case-insensitive):

```bash
python -m app.main sample.db "SELECT COUNT(*) FROM apples"
```

Print just the integer count:

```
6
```

## What you need to know

SQLite pages are **1-indexed**:

- Page 1 starts at byte `0` (and has the 100-byte database header before its B-tree header).
- Page 2 starts at byte `1 * page_size`.
- Page `n` starts at byte `(n - 1) * page_size` (B-tree header starts at offset `0` inside the page).

When a table fits on a single page, its root page has type `0x0d` (table leaf page), and its
`cell_count` at offset `3` equals the number of rows in the table.

## Step by step

1. Parse the command to detect `SELECT COUNT(*) FROM <table>` (handle lowercase/mixed case and optional trailing `;`).
2. Find the table's `rootpage` in `sqlite_schema`.
3. Read page `rootpage` from offset `(rootpage - 1) * page_size`.
4. Read `cell_count` at offset `3` (remember: no 100-byte header on pages > 1).
5. Print the count.

## Run the tests

```bash
python tester.py
```

## Looking ahead

In Stage 8 you'll make row counting and scanning recursive so they also handle interior table
B-tree pages (`0x05`) for large multi-page tables.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 4
python tester.py 4
```

Use `python tester.py -v 4` if you want the full pytest assertion diff.

## Common mistakes

- **Using `int.from_bytes(..., "little")` instead of `"big"`** — SQLite page headers, cell pointers, and varints are all big-endian.
- **Assuming root page offsets start at 0** — page 1 includes a 100-byte database file header before its B-tree page header begins.
- **Ignoring the MSB continuation bit on varints** — stop reading when `(b & 0x80) == 0` (except the 9th byte uses all 8 bits).
