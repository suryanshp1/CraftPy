---
order: 7
id: where-clause
title: Filter data with a WHERE clause
difficulty: hard
extension: base
estimate: 30
concepts:
  - predicates
  - filtering
  - SQL parsing
test: test_07_where_clause.py
hints:
  - The column in `WHERE <col> = <val>` does **not** have to appear in the `SELECT` list — resolve
    `where_col` independently against `table.columns`.
  - Handle both single-quoted string literals (`'Yellow'`, with `''` escaping `'`) and numeric
    literals (`180`).
  - Remember to resolve `rowid` alias if the `WHERE` column is `INTEGER PRIMARY KEY`.
ref_files:
  - app/main.py
check:
  question: In SQLite table records, why is an `INTEGER PRIMARY KEY` column often stored as `NULL` in
    the row payload?
  options:
    - The value was deleted
    - SQLite aliases `INTEGER PRIMARY KEY` directly to the cell’s `rowid` varint to avoid storing
      the integer twice
    - Primary keys live only in WAL files
  answer: 1
  explanation: Checking serial type 0 / `rowid` alias recovers the true primary key whenever the
    payload column is NULL.
---

Now let's filter rows before printing them.

## Your task

Support `WHERE <column> = <value>` on `SELECT` queries:

```bash
python -m app.main sample.db "SELECT name, color FROM apples WHERE color = 'Yellow'"
```

Output:

```
Golden Delicious|Yellow
Opal|Yellow
```

If no rows match, print nothing and exit with code `0`.

## What you need to know

A `SELECT` query now looks like:

```sql
SELECT <col1>, <col2>, ...
FROM <table>
[WHERE <filter_col> = <literal>]
```

Two details to handle cleanly:

1. **Unselected filter column**: `SELECT name FROM apples WHERE weight = 180` filters on
   `weight` even though only `name` is printed.
2. **Literal types**:
   - `'Yellow'` → string `"Yellow"` (unescape `''` → `'`)
   - `180` → integer `180`
   - `3.14` → float `3.14`
   - `NULL` → `None`

## Step by step

1. Extend `parse_select` with an optional `WHERE` clause regex/parser.
2. Parse the column name and literal value from the `WHERE` clause.
3. Resolve `where_idx` from the table schema.
4. For each row, skip it unless `get_value(where_idx, rowid, record) == where_val`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Leaving single quotes around the value** — `'Yellow'` in SQL must match `"Yellow"` in the record, not `"'Yellow'"`.
- **Comparing `"180"` (str) to `180` (int)** — parse unquoted integers into Python `int`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 7
python tester.py 7
```

Use `python tester.py -v 7` if you want the full pytest assertion diff.
