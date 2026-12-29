"""Stage 3 — Merge a pair: replace non-overlapping left-to-right occurrences."""

from harness import expect_eq
from tokenizer_helpers import parse_int_list, run_ok


def test_basic_merge():
    res = run_ok("merge", "1", "2", "99", input="1 2 3 1 2")
    expect_eq(parse_int_list(res.stdout, res.logs), [99, 3, 99], "merged IDs", res.logs)


def test_non_overlapping_left_to_right():
    res = run_ok("merge", "1", "1", "99", input="1 1 1")
    expect_eq(parse_int_list(res.stdout, res.logs), [99, 1], "non-overlapping merge for [1, 1, 1]", res.logs)

    res2 = run_ok("merge", "1", "1", "99", input="1 1 1 1")
    expect_eq(parse_int_list(res2.stdout, res2.logs), [99, 99], "non-overlapping merge for [1, 1, 1, 1]", res2.logs)


def test_pair_not_present_leaves_unchanged():
    res = run_ok("merge", "7", "8", "256", input="1 2 3 4")
    expect_eq(parse_int_list(res.stdout, res.logs), [1, 2, 3, 4], "unchanged IDs", res.logs)


def test_empty_input():
    res = run_ok("merge", "1", "2", "256", input="")
    expect_eq(parse_int_list(res.stdout, res.logs), [], "empty merge result", res.logs)
