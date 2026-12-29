"""Stage 19 — Recursive search (-r)."""
import os

from grep_helpers import run_grep


def test_recursive_search_finds_nested_matches(tmp_path):
    sub = tmp_path / "dir" / "nested"
    sub.mkdir(parents=True)
    (tmp_path / "dir" / "a.txt").write_text("pear\napple pie\n")
    (tmp_path / "dir" / "b.txt").write_text("orange\n")
    (sub / "c.txt").write_text("green apple\nbanana\n")

    res = run_grep("-r", "-E", "apple", "dir", cwd=tmp_path)
    assert res.returncode == 0, f"Expected exit code 0, got {res.returncode}.\n{res.logs}"
    got = sorted(res.stdout.splitlines())
    expected = sorted([
        f"{os.path.join('dir', 'a.txt')}:apple pie",
        f"{os.path.join('dir', 'nested', 'c.txt')}:green apple",
    ])
    assert got == expected, f"Expected lines {expected!r}, got {got!r}.\n{res.logs}"


def test_recursive_search_no_match(tmp_path):
    d = tmp_path / "dir"
    d.mkdir()
    (d / "a.txt").write_text("hello\n")
    res = run_grep("-r", "-E", "zebra", "dir", cwd=tmp_path)
    assert res.returncode == 1, f"Expected exit code 1, got {res.returncode}.\n{res.logs}"
    assert res.stdout == "", f"Expected empty stdout, got {res.stdout!r}.\n{res.logs}"
