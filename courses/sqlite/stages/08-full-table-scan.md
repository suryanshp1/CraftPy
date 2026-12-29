---
order: 8
id: full-table-scan
title: Retrieve data using a full-table scan
difficulty: hard
extension: base
estimate: 45
concepts:
  - B-trees
  - interior table pages
  - recursive traversal
test: test_08_full_table_scan.py
hints:
  - "An **interior table page** has page type `0x05` and a **12-byte** header: the extra 4 bytes
    (offset `8..12`) are the big-endian **right-most child page number**."
  - Each cell in an interior table page contains `[left_child_page (4 bytes big-endian) | key_rowid
    (varint)]` — there is no record payload on interior table pages.
  - "To scan all rows in order: recursively visit each cell's `left_child_page`, then recursively
    visit `right_child_page`."
ref_files:
  - app/main.py
check:
  question: What is the difference between a leaf table page (`0x0d`) and an interior table page (`0x05`)?
  options:
    - Interior pages (`0x05`) hold child page pointers plus a right-most pointer; leaf pages
      (`0x0d`) hold actual row payloads
    - Leaf pages store indexes only
    - Interior pages contain SQL comments
  answer: 0
  explanation: Traversing every child pointer (plus the 4-byte right-most pointer at offset 8) visits
    all rows in a multi-page table.
---

So far every table fit on a single **leaf page** (`0x0d`). Real tables have thousands or
millions of rows, so SQLite organizes them into a **B-tree** (specifically a B+tree) where
rows live on leaf pages and **interior pages** (`0x05`) route between them.

## Your task

Make table scans and `SELECT COUNT(*)` recursively traverse multi-page table B-trees.

The tester creates a `superheroes` table with **2,500 rows** (verified to have an interior
table page `0x05` as its rootpage) and runs:

```bash
python -m app.main superheroes.db "SELECT COUNT(*) FROM superheroes"
python -m app.main superheroes.db "SELECT id, name FROM superheroes WHERE eye_color = 'Pink Eyes'"
```

## What you need to know

```
              [ Interior Page 0x05 ]
              /          |          \
     [Leaf 0x0d]    [Leaf 0x0d]   [Leaf 0x0d]
      rows 1..400   401..800       801..1200
```

An **interior table page** (`0x05`) has:

1. A **12-byte** B-tree header:
   - byte `0`: `0x05`
   - bytes `3..5`: `cell_count` (big-endian uint16)
   - bytes `8..12`: **`right_child`** page number (big-endian uint32)
2. A cell pointer array starting at offset `12` (`cell_count` × 2-byte big-endian offsets).
3. Cells of the form:
   ```
   [ left_child_page (4 bytes big-endian uint32) | key_rowid (varint) ]
   ```

Every row inside `left_child_page` has `rowid <= key_rowid`. Every row inside `right_child`
has `rowid` greater than the last cell's `key_rowid`.

## Step by step

1. Write a recursive generator `iter_table_rows(f, page_num, header)`:
   - Read page `page_num`.
   - If `page_type == 0x0d`: decode and `yield (rowid, record)` for each cell.
   - If `page_type == 0x05`: for each cell, `yield from iter_table_rows(f, left_child, header)`, then `yield from iter_table_rows(f, right_child, header)`.
2. Also make `count_table_rows` recursive (for `0x0d` return `cell_count`; for `0x05` sum all children).
3. Reuse `iter_table_rows` for `sqlite_schema` (page 1) too — large schemas can also span multiple pages!

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using an 8-byte header offset for `0x05` pages** — interior pages have a 12-byte header, so the cell pointer array starts at `12`, not `8`.
- **Forgetting `right_child`** — you will silently miss every row in the last subtree!
- **Applying the 100-byte offset to non-root pages** — only page `1` has the 100-byte database header.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 8
python tester.py 8
```

Use `python tester.py -v 8` if you want the full pytest assertion diff.
