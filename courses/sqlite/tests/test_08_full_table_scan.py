"""Stage 8 — Retrieve data using a full-table scan across interior table B-tree pages."""
from collections import Counter
from pathlib import Path

from harness import check, expect_eq
from sqlite_helpers import (
    assert_no_sqlite3_import,
    create_db,
    get_rootpage,
    output_lines,
    read_page_type,
    run_sqlite,
)


def _build_superheroes_db(path: Path) -> tuple[Path, list[str]]:
    eye_colors = ["Blue Eyes", "Brown Eyes", "Green Eyes", "Black Eyes", "Red Eyes", "Hazel Eyes"]
    expected_pink = []
    inserts = []
    # Enough rows + text padding to force SQLite to create interior table B-tree pages (0x05).
    for i in range(1, 2501):
        if i in (7, 412, 1250, 2100, 2499):
            eye = "Pink Eyes"
            name = f"Hero-{i}"
            expected_pink.append(f"{i}|{name}")
        else:
            eye = eye_colors[i % len(eye_colors)]
            name = f"Hero-{i}"
        bio = ("x" * 110) + f"-record-{i}"
        inserts.append((
            "INSERT INTO superheroes (id, name, eye_color, bio) VALUES (?, ?, ?, ?)",
            (i, name, eye, bio),
        ))
    create_db(
        path,
        [
            """
            CREATE TABLE superheroes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                eye_color TEXT,
                bio TEXT
            )
            """
        ],
        inserts,
    )
    return path, expected_pink


def test_full_table_scan_across_interior_pages(tmp_path: Path):
    assert_no_sqlite3_import()
    db, expected_pink = _build_superheroes_db(tmp_path / "superheroes.db")
    rootpage = get_rootpage(db, "table", "superheroes")
    ptype = read_page_type(db, rootpage)
    check(ptype == 0x05, f"Test DB setup error: expected interior table page (0x05), got 0x{ptype:02x}")

    res_count = run_sqlite(db, "SELECT COUNT(*) FROM superheroes")
    expect_eq(output_lines(res_count), ["2500"], "COUNT(*) across interior pages", res_count.logs)

    res = run_sqlite(db, "SELECT id, name FROM superheroes WHERE eye_color = 'Pink Eyes'")
    expect_eq(Counter(output_lines(res)), Counter(expected_pink), "superheroes with Pink Eyes", res.logs)

    res_empty = run_sqlite(db, "SELECT id, name FROM superheroes WHERE eye_color = 'Octarine Eyes'")
    expect_eq(output_lines(res_empty), [], "superheroes with Octarine Eyes (none)", res_empty.logs)
