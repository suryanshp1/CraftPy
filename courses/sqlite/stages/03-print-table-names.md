---
order: 3
id: print-table-names
title: Print table names
difficulty: hard
extension: base
estimate: 60
concepts:
  - cell pointer array
  - varints
  - record format
  - serial types
test: test_03_table_names.py
hints:
  - "Immediately after the 8-byte B-tree leaf header (at offset `108` on page 1) sits the **cell
    pointer array**: `cell_count` big-endian 2-byte offsets measured from the **start of the page**
    (`0`), not offset `100`."
  - "Each table leaf cell contains: `payload_size` (varint), `rowid` (varint), and `payload` (a
    SQLite **record**)."
  - The `sqlite_schema` columns are `(type, name, tbl_name, rootpage, sql)`. Print `name` for every
    row where `type == "table"` and `name != "sqlite_sequence"`.
ref_files:
  - app/main.py
check:
  question: Where does SQLite store the database schema (`CREATE TABLE` / `CREATE INDEX` definitions)?
  options:
    - In a separate `.schema` text file
    - Inside the `sqlite_schema` table rooted at **page 1** (right after the 100-byte DB header)
    - In OS environment variables
  answer: 1
  explanation: "Page 1 is self-describing: the first 100 bytes hold DB metadata, followed immediately
    by the `sqlite_schema` B-tree header."
---

To print table names, you now need to decode real SQLite **cells**, **varints**, and
**records** — the core primitives used by every stage from here to the end of the project.

## Your task

Implement the `.tables` command:

```bash
python -m app.main sample.db ".tables"
```

Print the table names separated by single spaces on one line, excluding the internal
`sqlite_sequence` table:

```
apples oranges bananas
```

## What you need to know

### 1. Cell pointer array

Right after the 8-byte leaf header (byte `108` on page 1, byte `8` on any other page) is an
array of `cell_count` big-endian 2-byte integers. Each integer is the byte offset of a cell
**relative to the start of the page**.

### 2. Varints (variable-length integers)

SQLite encodes integers like sizes and rowids in 1 to 9 bytes:

- For bytes 1–8: the **high bit** (`0x80`) says whether another byte follows. The **lower 7 bits** hold data in big-endian order.
- If a 9th byte is reached, all 8 bits are data.

```python
def read_varint(buf: bytes, offset: int) -> tuple[int, int]:
    value = 0
    for i in range(8):
        byte = buf[offset + i]
        value = (value << 7) | (byte & 0x7F)
        if (byte & 0x80) == 0:
            return value, offset + i + 1
    byte = buf[offset + 8]
    return (value << 8) | byte, offset + 9
```

### 3. Table leaf cell (`0x0d`)

```
[ payload_size (varint) | rowid (varint) | payload (record bytes) ]
```

### 4. Record format

A record starts with a **header** followed immediately by the **body**:

```
[ header_size (varint) | serial_type_1 (varint) | ... | value_1 | value_2 | ... ]
```

`header_size` includes itself! So keep reading serial-type varints until your offset reaches
`header_size`, then decode each value from the body starting at `header_size`.

Common serial types (you'll implement the full table by Stage 5):

| Serial type | Meaning | Bytes |
|---|---|---|
| `0` | `NULL` | 0 |
| `1` | 8-bit signed int | 1 |
| `2` | 16-bit signed int | 2 |
| `3` | 24-bit signed int | 3 |
| `4` | 32-bit signed int | 4 |
| `5` | 48-bit signed int | 6 |
| `6` | 64-bit signed int | 8 |
| `7` | IEEE 754 float64 | 8 |
| `8` | integer constant `0` | 0 |
| `9` | integer constant `1` | 0 |
| `>= 12` (even) | BLOB | `(st - 12) // 2` |
| `>= 13` (odd) | UTF-8 TEXT | `(st - 13) // 2` |

### 5. `sqlite_schema` columns

Every row in page 1 has 5 columns:

| Index | Column | Example |
|---|---|---|
| `0` | `type` | `"table"` or `"index"` |
| `1` | `name` | `"apples"` |
| `2` | `tbl_name` | `"apples"` |
| `3` | `rootpage` | `2` |
| `4` | `sql` | `"CREATE TABLE apples (...)"` |

## Step by step

1. Write `read_varint(buf, offset)`.
2. Write `parse_record(payload)` handling all serial types above.
3. Read page 1, iterate over its cell pointers, decode each `sqlite_schema` record.
4. For `.tables`, filter `rec[0] == "table"` and `rec[1] != "sqlite_sequence"`, then print `" ".join(names)`.
5. Also update `.dbinfo` to count `rec[0] == "table"` instead of raw `cell_count`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Adding `100` to cell pointer offsets** — cell pointers are always measured from byte `0` of the page.
- **Misreading `header_size`** — `header_size` counts the bytes of `header_size` itself, so start reading body values at offset `header_size`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 3
python tester.py 3
```

Use `python tester.py -v 3` if you want the full pytest assertion diff.
