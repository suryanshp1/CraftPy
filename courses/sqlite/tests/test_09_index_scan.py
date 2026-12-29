"""Stage 9 — Retrieve data using an index B-tree (0x02 interior + 0x0a leaf)."""
import sqlite3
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


def _build_companies_db(path: Path) -> Path:
    countries = [
        "united states",
        "united kingdom",
        "canada",
        "germany",
        "france",
        "australia",
        "india",
        "brazil",
        "japan",
        "mexico",
        "spain",
        "italy",
        "netherlands",
        "sweden",
        "poland",
    ]
    inserts = []
    # Enough rows + index keys to guarantee both an interior table B-tree (0x05)
    # and an interior index B-tree (0x02).
    total_rows = 12000
    for i in range(1, total_rows + 1):
        if i in (19, 1500, 4820, 7777, 9999, 11980):
            country = "eritrea"
        elif i == 6001:
            country = "tuvalu"
        else:
            country = countries[i % len(countries)]
        name = f"Company {i:05d} LLC"
        domain = f"company-{i:05d}.example.com"
        inserts.append((
            "INSERT INTO companies (id, name, domain, country, description) VALUES (?, ?, ?, ?, ?)",
            (i, name, domain, country, "industrial widgets " * 4),
        ))
    create_db(
        path,
        [
            """
            CREATE TABLE companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                domain TEXT,
                country TEXT,
                description TEXT
            )
            """,
            "CREATE INDEX idx_companies_country ON companies (country)",
        ],
        inserts,
    )
    return path


def _expected_rows(db: Path, country: str) -> list[str]:
    conn = sqlite3.connect(db)
    try:
        rows = conn.execute(
            "SELECT id, name FROM companies WHERE country = ?",
            (country,),
        ).fetchall()
        return [f"{r[0]}|{r[1]}" for r in rows]
    finally:
        conn.close()


def test_index_lookup_with_interior_index_pages(tmp_path: Path):
    assert_no_sqlite3_import()
    db = _build_companies_db(tmp_path / "companies.db")

    tbl_root = get_rootpage(db, "table", "companies")
    idx_root = get_rootpage(db, "index", "idx_companies_country")
    check(read_page_type(db, tbl_root) == 0x05, "Test DB should have an interior table page (0x05)")
    check(read_page_type(db, idx_root) == 0x02, "Test DB should have an interior index page (0x02)")

    res = run_sqlite(db, "SELECT id, name FROM companies WHERE country = 'eritrea'", timeout=5)
    expect_eq(
        Counter(output_lines(res)),
        Counter(_expected_rows(db, "eritrea")),
        "companies in eritrea",
        res.logs,
    )

    res_single = run_sqlite(db, "SELECT id, name FROM companies WHERE country = 'tuvalu'", timeout=5)
    expect_eq(
        Counter(output_lines(res_single)),
        Counter(_expected_rows(db, "tuvalu")),
        "company in tuvalu",
        res_single.logs,
    )

    res_none = run_sqlite(db, "SELECT id, name FROM companies WHERE country = 'atlantis'", timeout=5)
    expect_eq(output_lines(res_none), [], "companies in atlantis (none)", res_none.logs)
