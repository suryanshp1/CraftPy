"""Stage 26 — Print single match (-o)."""
from grep_helpers import assert_stdout, run_grep


def test_prints_only_matching_substring():
    assert_stdout(r"\d+", "42\n", "-o", input="answer is 42 today\n", exit_code=0)
    assert_stdout("cat", "cat\n", "-o", input="the black cat sat\n", exit_code=0)


def test_only_matching_no_match():
    res = run_grep("-o", "-E", r"\d+", input="no digits here\n")
    assert res.returncode == 1, f"Expected exit code 1, got {res.returncode}.\n{res.logs}"
    assert res.stdout == "", f"Expected empty stdout, got {res.stdout!r}.\n{res.logs}"
