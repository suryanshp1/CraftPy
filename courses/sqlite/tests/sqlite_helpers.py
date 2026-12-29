"""Shared helpers for Build your own SQLite stage tests.

Tests generate real SQLite 3 database files using Python's built-in ``sqlite3``
module so everything works offline with zero binary fixtures. The learner's
program under ``app/`` must parse the raw binary format itself without
importing ``sqlite3``.
"""

from __future__ import annotations

import ast
import sqlite3
import struct
from pathlib import Path
from typing import Iterable, Optional

from harness import ROOT, Result, fail, run_program


def assert_no_sqlite3_import() -> None:
    """Fail if any Python file under ``app/`` imports ``sqlite3``."""
    app_dir = ROOT / "app"
    if not app_dir.exists():
        return
    for py_file in app_dir.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "sqlite3" or alias.name.startswith("sqlite3."):
                        fail(
                            f"{py_file.relative_to(ROOT)} imports '{alias.name}'.\n"
                            "The goal of this course is to parse the raw SQLite binary file format "
                            "yourself using only standard library helpers like `struct` and file I/O."
                        )
            elif isinstance(node, ast.ImportFrom):
                if node.module and (node.module == "sqlite3" or node.module.startswith("sqlite3.")):
                    fail(
                        f"{py_file.relative_to(ROOT)} imports from '{node.module}'.\n"
                        "The goal of this course is to parse the raw SQLite binary file format "
                        "yourself using only standard library helpers like `struct` and file I/O."
                    )


def run_sqlite(db_path: Path, command: str, timeout: float = 10) -> Result:
    """Run ``python -m app.main <db_path> <command>`` and return its Result."""
    res = run_program(str(db_path), command, timeout=timeout)
    if res.returncode != 0:
        fail(
            f"Your program exited with code {res.returncode} for command {command!r} on {db_path.name}.",
            res.logs,
        )
    return res


def output_lines(res: Result) -> list[str]:
    """Return stdout split into lines without a trailing empty line."""
    text = res.stdout.replace("\r\n", "\n")
    if text.endswith("\n"):
        text = text[:-1]
    if not text:
        return []
    return text.split("\n")


def read_page_type(db_path: Path, page_num: int) -> int:
    """Read the B-tree page type byte of 1-indexed ``page_num`` from a raw .db file."""
    with open(db_path, "rb") as f:
        header = f.read(100)
        page_size = struct.unpack_from(">H", header, 16)[0]
        if page_size == 1:
            page_size = 65536
        offset = (page_num - 1) * page_size + (100 if page_num == 1 else 0)
        f.seek(offset)
        return f.read(1)[0]


def get_rootpage(db_path: Path, obj_type: str, name: str) -> int:
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT rootpage FROM sqlite_schema WHERE type = ? AND name = ?",
            (obj_type, name),
        ).fetchone()
        assert row is not None, f"{obj_type} {name!r} not found in {db_path}"
        return int(row[0])
    finally:
        conn.close()


def create_db(
    path: Path,
    ddl: Iterable[str],
    inserts: Optional[Iterable[tuple[str, tuple]]] = None,
    page_size: Optional[int] = None,
) -> Path:
    """Create a real SQLite 3 database file at ``path``."""
    if path.exists():
        path.unlink()
    conn = sqlite3.connect(path)
    try:
        if page_size is not None:
            conn.execute(f"PRAGMA page_size = {page_size}")
        conn.execute("PRAGMA journal_mode = DELETE")
        for stmt in ddl:
            conn.execute(stmt)
        if inserts:
            for sql, params in inserts:
                conn.execute(sql, params)
        conn.commit()
    finally:
        conn.close()
    return path


def create_sample_db(path: Path) -> Path:
    """Create a small sample database with apples and oranges tables."""
    ddl = [
        """
        CREATE TABLE apples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            color TEXT,
            weight INTEGER,
            notes TEXT
        )
        """,
        """
        CREATE TABLE oranges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT
        )
        """,
        """
        CREATE TABLE bananas (
            id INTEGER PRIMARY KEY,
            name TEXT,
            origin TEXT
        )
        """,
    ]
    inserts = [
        ("INSERT INTO apples (name, color, weight, notes) VALUES (?, ?, ?, ?)", ("Granny Smith", "Light Green", 180, "Tart")),
        ("INSERT INTO apples (name, color, weight, notes) VALUES (?, ?, ?, ?)", ("Fuji", "Red", 210, "Sweet")),
        ("INSERT INTO apples (name, color, weight, notes) VALUES (?, ?, ?, ?)", ("Honeycrisp", "Blush Red", 240, None)),
        ("INSERT INTO apples (name, color, weight, notes) VALUES (?, ?, ?, ?)", ("Golden Delicious", "Yellow", 190, "Crisp")),
        ("INSERT INTO apples (name, color, weight, notes) VALUES (?, ?, ?, ?)", ("Gala", "Red", 170, "Mild")),
        ("INSERT INTO apples (name, color, weight, notes) VALUES (?, ?, ?, ?)", ("Opal", "Yellow", 0, "Zero note")),
        ("INSERT INTO oranges (name, description) VALUES (?, ?)", ("Mandarin", "great for snacking")),
        ("INSERT INTO oranges (name, description) VALUES (?, ?)", ("Tangelo", "sweet and tart")),
        ("INSERT INTO oranges (name, description) VALUES (?, ?)", ("Clementine", "easy to peel")),
        ("INSERT INTO oranges (name, description) VALUES (?, ?)", ("Valencia Orange", "best for juicing")),
        ("INSERT INTO oranges (name, description) VALUES (?, ?)", ("Navel Orange", "seedless")),
        ("INSERT INTO oranges (name, description) VALUES (?, ?)", ("Blood Orange", "crimson flesh")),
        ("INSERT INTO bananas (id, name, origin) VALUES (?, ?, ?)", (10, "Cavendish", "Ecuador")),
        ("INSERT INTO bananas (id, name, origin) VALUES (?, ?, ?)", (25, "Plantain", "Colombia")),
    ]
    return create_db(path, ddl, inserts)
