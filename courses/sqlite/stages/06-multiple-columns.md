---
order: 6
id: multiple-columns
title: Read data from multiple columns
difficulty: hard
extension: base
estimate: 25
concepts:
  - projection
  - SQL quoting
  - pipe-delimited output
test: test_06_multiple_columns.py
hints:
  - Split the column list between `SELECT` and `FROM` on top-level commas, strip whitespace and
    quotes (`"`, `` ` ``, `[...]`).
  - Preserve the order requested in the `SELECT` clause — `SELECT color, name FROM apples` prints
    `color|name`, not `name|color`.
  - Join each row's formatted values with `"|"`.
ref_files:
  - app/main.py
check:
  question: How does SQLite map a `SELECT b, a` query to the values stored in each row payload?
  options:
    - By sorting columns alphabetically
    - Using each requested column’s 0-based position from `CREATE TABLE` in `sqlite_schema`
    - Every column stores its own name next to its value
  answer: 1
  explanation: Rows omit column names on disk; only the `CREATE TABLE` order determines which payload
    slot holds `a` vs `b`.
---

Selecting multiple columns builds directly on Stage 5: resolve each requested column name to
its index, then format the values in the **requested** order separated by `|`.

## Your task

Support multi-column `SELECT` queries, including quoted table and column names:

```bash
python -m app.main sample.db "SELECT name, color FROM apples"
```

Output format (SQLite CLI default list mode — pipe-separated, one row per line):

```
Granny Smith|Light Green
Fuji|Red
Honeycrisp|Blush Red
Golden Delicious|Yellow
Gala|Red
Opal|Yellow
```

## What you need to know

SQLite allows three styles of quoted identifiers (for table or column names containing spaces
or keywords):

- Double quotes: `"fresh fruits"`
- Backticks: `` `fresh fruits` ``
- Square brackets: `[fresh fruits]`

When you parse both `CREATE TABLE` DDL and `SELECT` queries, strip surrounding quotes (and
unescape doubled quotes like `""` → `"`). Match table and column names case-insensitively.

## Step by step

1. Update `parse_select` to parse a comma-separated list of columns.
2. Write a small `_split_top_level` helper so commas inside quotes or parentheses don't break splitting.
3. Resolve each column name to its index in `table.columns`.
4. For each row, print `"|".join(format_value(get_value(i, rowid, record)) for i in col_indices)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Outputting columns in table order instead of query order** — `SELECT color, name` must print `color|name`.
- **Breaking on spaces inside quoted names** — using `.split()` naively splits `"fresh fruits"` in two.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 6
python tester.py 6
```

Use `python tester.py -v 6` if you want the full pytest assertion diff.
