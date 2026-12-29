"""Stage 25 — Print multiple matching lines."""
from grep_helpers import assert_stdout


def test_prints_all_matching_lines_only():
    data = "first line\nsecond apple\nthird line\nfourth pineapple\n"
    assert_stdout("apple", "second apple\nfourth pineapple\n", input=data, exit_code=0)


def test_preserves_order_and_skips_non_matches():
    data = "err: disk full\nok: health\nerr: timeout\nwarn: slow\n"
    assert_stdout("^err:", "err: disk full\nerr: timeout\n", input=data, exit_code=0)
