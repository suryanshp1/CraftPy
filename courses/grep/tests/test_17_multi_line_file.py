"""Stage 17 — Search a multi-line file."""
from grep_helpers import assert_stdout, run_grep


def test_multi_line_file_filters_matching_lines(tmp_path):
    f = tmp_path / "items.txt"
    f.write_text("banana\napple\nblueberry\napricot\n")
    assert_stdout("^ap", "apple\napricot\n", str(f), exit_code=0)


def test_multi_line_file_no_match(tmp_path):
    f = tmp_path / "items.txt"
    f.write_text("banana\napple\ncherry\n")
    res = run_grep("-E", r"\d+", str(f))
    assert res.returncode == 1, f"Expected exit code 1, got {res.returncode}.\n{res.logs}"
    assert res.stdout == "", f"Expected empty stdout, got {res.stdout!r}.\n{res.logs}"
