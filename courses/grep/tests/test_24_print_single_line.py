"""Stage 24 — Print a single matching line."""
from grep_helpers import assert_stdout, run_grep


def test_prints_single_matching_line():
    assert_stdout("cat", "my cat naps\n", input="my cat naps\n", exit_code=0)


def test_prints_nothing_on_no_match():
    res = run_grep("-E", "dog", input="my cat naps\n")
    assert res.returncode == 1, f"Expected exit code 1, got {res.returncode}.\n{res.logs}"
    assert res.stdout == "", f"Expected empty stdout, got {res.stdout!r}.\n{res.logs}"
