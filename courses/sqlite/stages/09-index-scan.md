---
order: 9
id: index-scan
title: Retrieve data using an index
difficulty: hard
extension: base
estimate: 60
concepts:
  - index B-trees
  - interior index pages
  - rowid lookup
  - query planning
test: test_09_index_scan.py
hints:
  - Index entries live in `sqlite_schema` with `type == "index"`, `tbl_name == table`, `rootpage`,
    and `sql` like `CREATE INDEX idx ON table (col)`.
  - Index cells contain a **record payload** `(indexed_value, ..., rowid)`. Unlike table B-trees,
    interior index pages (`0x02`) store **real keys** that can match your query too!
  - After collecting matching `rowid`s from the index B-tree, do a binary/B-tree search by `rowid`
    in the table B-tree (`0x05` / `0x0d`) instead of scanning every page.
ref_files:
  - app/main.py
check:
  question: What payload does a SQLite index B-tree store so it can fetch the full row from the table B-tree?
  options:
    - A duplicate copy of every table column
    - The indexed column value(s) followed by the matching row’s `rowid`
    - A raw byte offset into the database file
  answer: 1
  explanation: Index leaves map sorted key -> `rowid`, letting SQLite binary-search the table B-tree
    in O(log N) page reads.
---

A full-table scan reads every single page of a table. When a table has an **index**, SQLite
stores a separate B-tree sorted by the indexed column, letting you jump straight to matching
`rowid`s in `O(log N)` page reads and fetch only those rows from the table B-tree.

## Your task

Use an available index when filtering with `WHERE <col> = <val>`:

```bash
python -m app.main companies.db "SELECT id, name FROM companies WHERE country = 'eritrea'"
```

The tester builds a `companies` table with **12,000 rows** and:

```sql
CREATE INDEX idx_companies_country ON companies (country)
```

It verifies that both the table rootpage (`0x05`) and the index rootpage (`0x02`) are
interior B-tree pages, and checks that queries complete cleanly within 5 seconds.

## What you need to know

Unlike table B-trees (B+trees where all data lives in leaves), SQLite **index B-trees** store
`(indexed_column_value, rowid)` records in **both interior and leaf pages**:

| Page type | Header size | Cell layout |
|---|---|---|
| Index interior (`0x02`) | 12 bytes (with `right_child` at offset `8..12`) | `left_child (4B BE)` \| `payload_size (varint)` \| `payload (record)` |
| Index leaf (`0x0a`) | 8 bytes | `payload_size (varint)` \| `payload (record)` |

### Index search rule

For an index sorted by `key = record[0]`, searching for `target`:

- **Leaf (`0x0a`)**: scan cells in order.
  - If `key == target`: record `int(record[-1])` (`rowid`).
  - If `key > target`: stop early (`return`).
- **Interior (`0x02`)**: for each cell `(left_child, key, rowid)`:
  - If `key >= target`: recurse into `left_child` (keys there are `<= key`).
  - If `key == target`: record `rowid` **from this interior cell too!**
  - If `key > target`: stop early (`return`) — skip remaining cells and `right_child`.
  - If the loop finishes without stopping early, recurse into `right_child`.

### Table lookup by `rowid`

Once you have a matching `rowid`, descend the table B-tree directly:

- At table interior (`0x05`): follow the first cell whose `key_rowid >= target_rowid`, or else `right_child`.
- At table leaf (`0x0d`): binary search the cell pointer array for `cell_rowid == target_rowid`.

## Step by step

1. Parse `type == "index"` rows from `sqlite_schema` using a helper `parse_create_index`.
2. In your query executor, check whether an index exists on `(table, where_col)`.
3. If so, run `index_lookup_rowids(f, index.rootpage, header, where_val)` to gather matching rowids.
4. For each `rowid`, run `lookup_row_by_rowid(f, table.rootpage, header, rowid)` and print the projected columns.
5. Fall back to `iter_table_rows` when no matching index exists.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping the `rowid` on interior index cells (`0x02`)** — in SQLite indexes, matching keys can sit on interior pages, not just leaf pages!
- **Stopping at the first match** — duplicate values (like multiple companies in `'eritrea'`) can span across a subtree boundary; only stop when `key > target`.
- **Comparing across SQLite storage classes** — SQLite sorts `NULL < numbers < TEXT < BLOB`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 9
python tester.py 9
```

Use `python tester.py -v 9` if you want the full pytest assertion diff.
