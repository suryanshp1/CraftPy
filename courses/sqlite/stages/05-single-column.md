---
order: 5
id: single-column
title: Read data from a single column
difficulty: hard
extension: base
estimate: 50
concepts:
  - CREATE TABLE parsing
  - column indexing
  - rowid alias
  - serial types
test: test_05_single_column.py
hints:
  - Column index comes from parsing the `sql` string (`CREATE TABLE ... (...)`) in `sqlite_schema`.
  - Columns declared `INTEGER PRIMARY KEY` (including `AUTOINCREMENT`) are stored as `NULL` in the
    record payload — return the cell's `rowid` instead!
  - Check serial types `8` (constant `0`), `9` (constant `1`), signed ints `1`–`6`, and `0` (`NULL`,
    printed as an empty string `""`).
ref_files:
  - app/main.py
check:
  question: Why does SQLite encode record header sizes and column serial types as varints?
  options:
    - "To save space: small numbers like column lengths < 128 fit in 1 byte instead of 8 bytes"
    - Varints encrypt string columns
    - Fixed-width integers cannot be big-endian
  answer: 0
  explanation: Big-endian 7-bit continuation varints keep tiny record metadata compact while still
    scaling up to 64-bit values.
---

To answer `SELECT name FROM apples`, you need to map the column name `"name"` to its
position inside each row's record payload. That mapping comes directly from the `CREATE TABLE`
statement stored in `sqlite_schema`.

## Your task

Support single-column `SELECT` queries:

```bash
python -m app.main sample.db "SELECT name FROM apples"
```

Print one value per line:

```
Granny Smith
Fuji
Honeycrisp
Golden Delicious
Gala
Opal
```

## What you need to know

### 1. Mapping column names to indexes

In `sqlite_schema`, column index `4` (`sql`) holds the original DDL:

```sql
CREATE TABLE apples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    color TEXT,
    weight INTEGER,
    notes TEXT
)
```

Split the list inside the outer parentheses on top-level commas, ignoring table-level
constraints (`PRIMARY KEY (...)`, `UNIQUE (...)`, `FOREIGN KEY (...)`, `CHECK (...)`,
`CONSTRAINT ...`). The first word (or quoted identifier) of each column definition is its
column name, and its position in that list is its index in the row record!

### 2. The `rowid` alias gotcha

When a column is declared `INTEGER PRIMARY KEY` (with or without `AUTOINCREMENT`), SQLite
uses it as an alias for the B-tree cell's **`rowid`** and writes **`NULL`** (serial type `0`)
in that slot of the record to save space.

So when reading that column, return the cell's `rowid` instead of `record[col_index]`.

### 3. Formatting values

- `None` (`NULL`) → `""` (empty string)
- `int` / `float` / `str` → `str(value)`
- Signed integers use two's complement big-endian (`int.from_bytes(raw, "big", signed=True)` handles 1, 2, 3, 4, 6 and 8-byte ints cleanly!).

## Step by step

1. Write `parse_create_table(sql)` returning a list of `(name, is_rowid_alias)`.
2. Parse `SELECT <col> FROM <table>`.
3. Look up the table's `rootpage` and column index.
4. For each cell in the table's leaf page, extract `(rowid, record)`.
5. If `is_rowid_alias`, print `rowid`; otherwise print `format_value(record[col_index])`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting serial types `8` and `9`** — SQLite saves space by storing integer `0` as serial type `8` (0 bytes) and `1` as serial type `9` (0 bytes).
- **Printing `"None"` instead of `""`** — SQLite outputs an empty string for `NULL`.
- **Using `record[0]` for `INTEGER PRIMARY KEY`** — always return `rowid` for that column!

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 5
python tester.py 5
```

Use `python tester.py -v 5` if you want the full pytest assertion diff.
