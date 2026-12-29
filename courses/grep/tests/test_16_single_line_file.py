"""Stage 16 — Search a single-line file."""
from grep_helpers import assert_stdout, run_grep


def test_single_line_file_match(tmp_path):
    f = tmp_path / "fruits.txt"
    f.write_text("banana\n")
    assert_stdout("ban", "banana\n", str(f), exit_code=0)


def test_single_line_file_no_match(tmp_path):
    f = tmp_path / "fruits.txt"
    f.write_text("banana\n")
    res = run_grep("-E", "apple", str(f))
    assert res.returncode == 1, f"Expected exit code 1, got {res.returncode}.\n{res.logs}"
    assert res.stdout == "", f"Expected empty stdout, got {res.stdout!r}.\n{res.logs}"
