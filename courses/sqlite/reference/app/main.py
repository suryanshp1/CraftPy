"""Reference solution for Build your own SQLite (all stages).

Parses the raw SQLite 3 binary file format using only the Python standard library
(no ``sqlite3`` import).
"""

from __future__ import annotations

import re
import struct
import sys
from dataclasses import dataclass
from typing import BinaryIO, Iterator, Optional

SQLITE_MAGIC = b"SQLite format 3\x00"

PAGE_INDEX_INTERIOR = 0x02
PAGE_TABLE_INTERIOR = 0x05
PAGE_INDEX_LEAF = 0x0A
PAGE_TABLE_LEAF = 0x0D

TABLE_CONSTRAINTS = {"PRIMARY", "UNIQUE", "CHECK", "FOREIGN", "CONSTRAINT"}


@dataclass
class DBHeader:
    page_size: int
    reserved_space: int

    @property
    def usable_size(self) -> int:
        return self.page_size - self.reserved_space


@dataclass
class ColumnDef:
    name: str
    declared_type: str
    is_rowid_alias: bool


@dataclass
class TableSchema:
    name: str
    rootpage: int
    columns: list[ColumnDef]


@dataclass
class IndexSchema:
    name: str
    table_name: str
    rootpage: int
    columns: list[str]


def read_header(f: BinaryIO) -> DBHeader:
    f.seek(0)
    raw = f.read(100)
    if len(raw) < 100 or raw[:16] != SQLITE_MAGIC:
        raise ValueError("Not a valid SQLite 3 database file")
    page_size = struct.unpack_from(">H", raw, 16)[0]
    if page_size == 1:
        page_size = 65536
    reserved_space = raw[20]
    return DBHeader(page_size=page_size, reserved_space=reserved_space)


def read_page(f: BinaryIO, page_num: int, page_size: int) -> bytes:
    if page_num < 1:
        raise ValueError(f"Invalid page number: {page_num}")
    f.seek((page_num - 1) * page_size)
    data = f.read(page_size)
    if len(data) != page_size:
        raise ValueError(f"Short read for page {page_num}")
    return data


def read_varint(buf: bytes, offset: int) -> tuple[int, int]:
    """Decode a SQLite big-endian Huffman varint (1 to 9 bytes)."""
    value = 0
    for i in range(8):
        byte = buf[offset + i]
        value = (value << 7) | (byte & 0x7F)
        if (byte & 0x80) == 0:
            return value, offset + i + 1
    byte = buf[offset + 8]
    value = (value << 8) | byte
    return value, offset + 9


def _local_payload_size(total_size: int, usable_size: int, is_table_leaf: bool) -> int:
    """Compute how many bytes of payload live locally on the B-tree page."""
    if is_table_leaf:
        max_local = usable_size - 35
    else:
        max_local = ((usable_size - 12) * 64 // 255) - 23
    if total_size <= max_local:
        return total_size
    min_local = ((usable_size - 12) * 32 // 255) - 23
    surplus = min_local + ((total_size - min_local) % (usable_size - 4))
    if surplus <= max_local:
        return surplus
    return min_local


def read_payload(
    f: BinaryIO,
    page: bytes,
    offset: int,
    total_size: int,
    header: DBHeader,
    is_table_leaf: bool,
) -> bytes:
    local_size = _local_payload_size(total_size, header.usable_size, is_table_leaf)
    chunks = [page[offset : offset + local_size]]
    remaining = total_size - local_size
    if remaining > 0:
        overflow_page_num = struct.unpack_from(">I", page, offset + local_size)[0]
        while remaining > 0 and overflow_page_num != 0:
            ov = read_page(f, overflow_page_num, header.page_size)
            next_page_num = struct.unpack_from(">I", ov, 0)[0]
            take = min(remaining, header.usable_size - 4)
            chunks.append(ov[4 : 4 + take])
            remaining -= take
            overflow_page_num = next_page_num
    return b"".join(chunks)


def decode_serial_value(serial_type: int, data: bytes, pos: int):
    if serial_type == 0:
        return None, pos
    if serial_type == 1:
        return struct.unpack_from(">b", data, pos)[0], pos + 1
    if serial_type == 2:
        return struct.unpack_from(">h", data, pos)[0], pos + 2
    if serial_type == 3:
        raw = data[pos : pos + 3]
        val = int.from_bytes(raw, byteorder="big", signed=True)
        return val, pos + 3
    if serial_type == 4:
        return struct.unpack_from(">i", data, pos)[0], pos + 4
    if serial_type == 5:
        raw = data[pos : pos + 6]
        val = int.from_bytes(raw, byteorder="big", signed=True)
        return val, pos + 6
    if serial_type == 6:
        return struct.unpack_from(">q", data, pos)[0], pos + 8
    if serial_type == 7:
        return struct.unpack_from(">d", data, pos)[0], pos + 8
    if serial_type == 8:
        return 0, pos
    if serial_type == 9:
        return 1, pos
    if serial_type in (10, 11):
        return None, pos
    if serial_type >= 12:
        if serial_type % 2 == 0:
            length = (serial_type - 12) // 2
            return data[pos : pos + length], pos + length
        length = (serial_type - 13) // 2
        return data[pos : pos + length].decode("utf-8", errors="replace"), pos + length
    raise ValueError(f"Unknown serial type: {serial_type}")


def parse_record(payload: bytes) -> list:
    header_size, pos = read_varint(payload, 0)
    serial_types = []
    while pos < header_size:
        st, pos = read_varint(payload, pos)
        serial_types.append(st)
    values = []
    data_pos = header_size
    for st in serial_types:
        val, data_pos = decode_serial_value(st, payload, data_pos)
        values.append(val)
    return values


def _cell_pointers(page: bytes, page_num: int) -> tuple[int, list[int], Optional[int]]:
    hdr_offset = 100 if page_num == 1 else 0
    page_type = page[hdr_offset]
    cell_count = struct.unpack_from(">H", page, hdr_offset + 3)[0]
    right_child = None
    if page_type in (PAGE_INDEX_INTERIOR, PAGE_TABLE_INTERIOR):
        right_child = struct.unpack_from(">I", page, hdr_offset + 8)[0]
        ptrs_start = hdr_offset + 12
    elif page_type in (PAGE_INDEX_LEAF, PAGE_TABLE_LEAF):
        ptrs_start = hdr_offset + 8
    else:
        raise ValueError(f"Unsupported B-tree page type: 0x{page_type:02x} on page {page_num}")
    ptrs = list(struct.unpack_from(f">{cell_count}H", page, ptrs_start))
    return page_type, ptrs, right_child


def iter_table_rows(f: BinaryIO, page_num: int, header: DBHeader) -> Iterator[tuple[int, list]]:
    """Yield ``(rowid, record_values)`` for every row in a table B-tree."""
    page = read_page(f, page_num, header.page_size)
    page_type, ptrs, right_child = _cell_pointers(page, page_num)

    if page_type == PAGE_TABLE_LEAF:
        for ptr in ptrs:
            payload_size, pos = read_varint(page, ptr)
            rowid, pos = read_varint(page, pos)
            payload = read_payload(f, page, pos, payload_size, header, is_table_leaf=True)
            yield rowid, parse_record(payload)
    elif page_type == PAGE_TABLE_INTERIOR:
        for ptr in ptrs:
            left_child = struct.unpack_from(">I", page, ptr)[0]
            yield from iter_table_rows(f, left_child, header)
        if right_child is not None:
            yield from iter_table_rows(f, right_child, header)
    else:
        raise ValueError(f"Expected table B-tree page, got 0x{page_type:02x}")


def count_table_rows(f: BinaryIO, page_num: int, header: DBHeader) -> int:
    page = read_page(f, page_num, header.page_size)
    page_type, ptrs, right_child = _cell_pointers(page, page_num)
    if page_type == PAGE_TABLE_LEAF:
        return len(ptrs)
    if page_type == PAGE_TABLE_INTERIOR:
        total = 0
        for ptr in ptrs:
            left_child = struct.unpack_from(">I", page, ptr)[0]
            total += count_table_rows(f, left_child, header)
        if right_child is not None:
            total += count_table_rows(f, right_child, header)
        return total
    raise ValueError(f"Expected table B-tree page, got 0x{page_type:02x}")


def lookup_row_by_rowid(
    f: BinaryIO, page_num: int, header: DBHeader, target_rowid: int
) -> Optional[tuple[int, list]]:
    page = read_page(f, page_num, header.page_size)
    page_type, ptrs, right_child = _cell_pointers(page, page_num)
    if page_type == PAGE_TABLE_INTERIOR:
        for ptr in ptrs:
            left_child = struct.unpack_from(">I", page, ptr)[0]
            key_rowid, _ = read_varint(page, ptr + 4)
            if target_rowid <= key_rowid:
                return lookup_row_by_rowid(f, left_child, header, target_rowid)
        if right_child is not None:
            return lookup_row_by_rowid(f, right_child, header, target_rowid)
        return None
    if page_type == PAGE_TABLE_LEAF:
        lo, hi = 0, len(ptrs) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            ptr = ptrs[mid]
            payload_size, pos = read_varint(page, ptr)
            rowid, pos = read_varint(page, pos)
            if rowid == target_rowid:
                payload = read_payload(f, page, pos, payload_size, header, is_table_leaf=True)
                return rowid, parse_record(payload)
            if rowid < target_rowid:
                lo = mid + 1
            else:
                hi = mid - 1
        return None
    raise ValueError(f"Expected table B-tree page, got 0x{page_type:02x}")


def _sqlite_cmp(a, b) -> int:
    """Compare two SQLite values using SQLite storage-class ordering."""
    def rank(v):
        if v is None:
            return 0
        if isinstance(v, (int, float)):
            return 1
        if isinstance(v, str):
            return 2
        if isinstance(v, (bytes, bytearray)):
            return 3
        return 4

    ra, rb = rank(a), rank(b)
    if ra != rb:
        return -1 if ra < rb else 1
    if a is None:
        return 0
    if a < b:
        return -1
    if a > b:
        return 1
    return 0


def index_lookup_rowids(
    f: BinaryIO, page_num: int, header: DBHeader, target_value
) -> list[int]:
    """Return matching rowids from an index B-tree for ``indexed_col = target_value``."""
    results: list[int] = []

    def search(pnum: int) -> None:
        page = read_page(f, pnum, header.page_size)
        page_type, ptrs, right_child = _cell_pointers(page, pnum)
        if page_type == PAGE_INDEX_LEAF:
            for ptr in ptrs:
                payload_size, pos = read_varint(page, ptr)
                payload = read_payload(f, page, pos, payload_size, header, is_table_leaf=False)
                rec = parse_record(payload)
                cmp = _sqlite_cmp(rec[0], target_value)
                if cmp == 0:
                    results.append(int(rec[-1]))
                elif cmp > 0:
                    return
        elif page_type == PAGE_INDEX_INTERIOR:
            for ptr in ptrs:
                left_child = struct.unpack_from(">I", page, ptr)[0]
                payload_size, pos = read_varint(page, ptr + 4)
                payload = read_payload(f, page, pos, payload_size, header, is_table_leaf=False)
                rec = parse_record(payload)
                cmp = _sqlite_cmp(rec[0], target_value)
                if cmp >= 0:
                    search(left_child)
                if cmp == 0:
                    results.append(int(rec[-1]))
                elif cmp > 0:
                    return
            if right_child is not None:
                search(right_child)
        else:
            raise ValueError(f"Expected index B-tree page, got 0x{page_type:02x}")

    search(page_num)
    return results


# --------------------------------------------------------------------------- #
# SQL schema & query parsing
# --------------------------------------------------------------------------- #
def _strip_quotes(ident: str) -> str:
    ident = ident.strip()
    if len(ident) >= 2:
        if (ident[0] == '"' and ident[-1] == '"') or (ident[0] == "`" and ident[-1] == "`"):
            return ident[1:-1].replace(ident[0] * 2, ident[0])
        if ident[0] == "[" and ident[-1] == "]":
            return ident[1:-1]
    return ident


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    quote: Optional[str] = None
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if quote is not None:
            buf.append(ch)
            if quote == "[" and ch == "]":
                quote = None
            elif ch == quote:
                if i + 1 < n and text[i + 1] == quote:
                    buf.append(text[i + 1])
                    i += 1
                else:
                    quote = None
        else:
            if ch in ('"', "'", "`", "["):
                quote = ch
                buf.append(ch)
            elif ch == "(":
                depth += 1
                buf.append(ch)
            elif ch == ")":
                depth = max(0, depth - 1)
                buf.append(ch)
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _read_identifier(text: str, pos: int) -> tuple[str, int]:
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n:
        return "", pos
    ch = text[pos]
    if ch in ('"', "`"):
        quote = ch
        pos += 1
        chars = []
        while pos < n:
            c = text[pos]
            if c == quote:
                if pos + 1 < n and text[pos + 1] == quote:
                    chars.append(quote)
                    pos += 2
                    continue
                pos += 1
                break
            chars.append(c)
            pos += 1
        return "".join(chars), pos
    if ch == "[":
        end = text.find("]", pos + 1)
        if end == -1:
            return text[pos + 1 :], n
        return text[pos + 1 : end], end + 1
    start = pos
    while pos < n and not text[pos].isspace() and text[pos] not in ",()=;":
        pos += 1
    return text[start:pos], pos


def parse_create_table(sql: str) -> list[ColumnDef]:
    open_idx = sql.find("(")
    close_idx = sql.rfind(")")
    if open_idx == -1 or close_idx == -1 or close_idx <= open_idx:
        return []
    body = sql[open_idx + 1 : close_idx]
    columns: list[ColumnDef] = []
    for item in _split_top_level(body):
        item = item.strip()
        if not item:
            continue
        name, rest_pos = _read_identifier(item, 0)
        rest = item[rest_pos:].strip()
        # Skip table-level constraints (unquoted leading keyword)
        if not item.startswith(('"', "`", "[")) and name.upper() in TABLE_CONSTRAINTS:
            continue
        upper_rest = re.sub(r"\s+", " ", rest.upper())
        # Type name is the leading word(s) before constraints
        type_match = re.match(r"([A-Za-z]+)", rest)
        declared_type = type_match.group(1).upper() if type_match else ""
        is_rowid_alias = (
            declared_type == "INTEGER"
            and re.search(r"\bPRIMARY\s+KEY\b", upper_rest) is not None
            and re.search(r"\bPRIMARY\s+KEY\s+DESC\b", upper_rest) is None
        )
        columns.append(ColumnDef(name=name, declared_type=declared_type, is_rowid_alias=is_rowid_alias))
    return columns


def parse_create_index(sql: str, name: str, table_name: str, rootpage: int) -> Optional[IndexSchema]:
    m = re.search(r"\bON\b\s+(?:(?:\"[^\"]+\"|`[^`]+`|\[[^\]]+\]|[^\s(]+))\s*\(([^)]+)\)", sql, re.IGNORECASE)
    if not m:
        return None
    cols = []
    for part in _split_top_level(m.group(1)):
        col_name, _ = _read_identifier(part, 0)
        if col_name:
            cols.append(col_name.lower())
    return IndexSchema(name=name, table_name=table_name.lower(), rootpage=rootpage, columns=cols)


def load_schema(f: BinaryIO, header: DBHeader) -> tuple[list[tuple], dict[str, TableSchema], list[IndexSchema]]:
    rows = [rec for _, rec in iter_table_rows(f, 1, header)]
    tables: dict[str, TableSchema] = {}
    indexes: list[IndexSchema] = []
    for rec in rows:
        if len(rec) < 5:
            continue
        obj_type, name, tbl_name, rootpage, sql = rec[:5]
        if not sql:
            continue
        if obj_type == "table" and isinstance(rootpage, int) and rootpage > 0:
            tables[name.lower()] = TableSchema(
                name=name,
                rootpage=rootpage,
                columns=parse_create_table(sql),
            )
        elif obj_type == "index" and isinstance(rootpage, int) and rootpage > 0:
            idx = parse_create_index(sql, name, tbl_name, rootpage)
            if idx is not None:
                indexes.append(idx)
    return rows, tables, indexes


def parse_where_clause(where_str: str) -> tuple[str, object]:
    col, pos = _read_identifier(where_str, 0)
    rest = where_str[pos:].strip()
    if not rest.startswith("="):
        raise ValueError(f"Unsupported WHERE condition: {where_str!r}")
    val_str = rest[1:].strip()
    if val_str.startswith("'") and val_str.endswith("'") and len(val_str) >= 2:
        value: object = val_str[1:-1].replace("''", "'")
    elif val_str.startswith('"') and val_str.endswith('"') and len(val_str) >= 2:
        value = val_str[1:-1].replace('""', '"')
    elif val_str.upper() == "NULL":
        value = None
    elif re.fullmatch(r"-?\d+", val_str):
        value = int(val_str)
    elif re.fullmatch(r"-?\d+\.\d+", val_str):
        value = float(val_str)
    else:
        value = val_str
    return col, value


def parse_select(query: str) -> tuple[list[str], str, Optional[tuple[str, object]]]:
    cleaned = query.strip().rstrip(";").strip()
    m = re.match(
        r"^SELECT\s+(.+?)\s+FROM\s+((?:\"[^\"]+\"|`[^`]+`|\[[^\]]+\]|[^\s;]+))(?:\s+WHERE\s+(.+))?$",
        cleaned,
        re.IGNORECASE | re.DOTALL,
    )
    if not m:
        raise ValueError(f"Unsupported SQL query: {query!r}")
    select_part = m.group(1).strip()
    table_name = _strip_quotes(m.group(2))
    where_part = m.group(3).strip() if m.group(3) else None

    columns = [_strip_quotes(c) for c in _split_top_level(select_part)]
    where = parse_where_clause(where_part) if where_part else None
    return columns, table_name, where


def format_value(val) -> str:
    if val is None:
        return ""
    if isinstance(val, bytes):
        return val.decode("utf-8", errors="replace")
    return str(val)


def get_column_value(col_index: int, table: TableSchema, rowid: int, record: list):
    if table.columns[col_index].is_rowid_alias:
        return rowid
    if col_index < len(record):
        return record[col_index]
    return None


def values_match(actual, target) -> bool:
    if actual is None or target is None:
        return actual is None and target is None
    if isinstance(actual, (int, float)) and isinstance(target, (int, float)):
        return actual == target
    return actual == target


def execute_select(f: BinaryIO, header: DBHeader, tables: dict[str, TableSchema], indexes: list[IndexSchema], query: str) -> None:
    select_cols, table_name, where = parse_select(query)
    table = tables.get(table_name.lower())
    if table is None:
        raise ValueError(f"Table not found: {table_name}")

    if len(select_cols) == 1 and re.fullmatch(r"COUNT\s*\(\s*\*\s*\)", select_cols[0], re.IGNORECASE) and where is None:
        print(count_table_rows(f, table.rootpage, header))
        return

    col_lookup = {col.name.lower(): idx for idx, col in enumerate(table.columns)}
    if select_cols == ["*"]:
        out_indices = list(range(len(table.columns)))
    else:
        out_indices = []
        for col in select_cols:
            idx = col_lookup.get(col.lower())
            if idx is None:
                raise ValueError(f"Column not found: {col} in table {table.name}")
            out_indices.append(idx)

    where_idx: Optional[int] = None
    where_val = None
    matching_index: Optional[IndexSchema] = None
    if where is not None:
        where_col, where_val = where
        where_idx = col_lookup.get(where_col.lower())
        if where_idx is None:
            raise ValueError(f"Column not found in WHERE: {where_col} in table {table.name}")
        # Prefer an index whose leading column matches the WHERE column
        for idx in indexes:
            if idx.table_name == table.name.lower() and idx.columns and idx.columns[0] == where_col.lower():
                matching_index = idx
                break

    if matching_index is not None and where_idx is not None:
        rowids = index_lookup_rowids(f, matching_index.rootpage, header, where_val)
        for rid in rowids:
            found = lookup_row_by_rowid(f, table.rootpage, header, rid)
            if found is None:
                continue
            rowid, rec = found
            if values_match(get_column_value(where_idx, table, rowid, rec), where_val):
                print("|".join(format_value(get_column_value(i, table, rowid, rec)) for i in out_indices))
        return

    if where_idx is not None and table.columns[where_idx].is_rowid_alias and isinstance(where_val, int):
        found = lookup_row_by_rowid(f, table.rootpage, header, where_val)
        if found is not None:
            rowid, rec = found
            print("|".join(format_value(get_column_value(i, table, rowid, rec)) for i in out_indices))
        return

    for rowid, rec in iter_table_rows(f, table.rootpage, header):
        if where_idx is not None:
            if not values_match(get_column_value(where_idx, table, rowid, rec), where_val):
                continue
        print("|".join(format_value(get_column_value(i, table, rowid, rec)) for i in out_indices))


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python -m app.main <database_path> <command>", file=sys.stderr)
        sys.exit(1)

    database_file_path = sys.argv[1]
    command = sys.argv[2]

    with open(database_file_path, "rb") as f:
        header = read_header(f)
        schema_rows, tables, indexes = load_schema(f, header)

        if command == ".dbinfo":
            table_count = sum(1 for r in schema_rows if len(r) >= 1 and r[0] == "table")
            print(f"database page size: {header.page_size}")
            print(f"number of tables: {table_count}")
        elif command == ".tables":
            names = [
                r[1]
                for r in schema_rows
                if len(r) >= 2 and r[0] == "table" and r[1] != "sqlite_sequence"
            ]
            print(" ".join(names))
        elif command.lstrip().upper().startswith("SELECT"):
            execute_select(f, header, tables, indexes, command)
        else:
            print(f"Unknown command: {command}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
