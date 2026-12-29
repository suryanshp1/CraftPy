"""Stage 2 — Most frequent pair: count adjacent pairs with first-appearance tie-breaking."""

from harness import expect_eq
from tokenizer_helpers import parse_int_list, run_ok


def test_clear_winner_cli_args():
    res = run_ok("top-pair", "1", "2", "1", "2", "3")
    expect_eq(parse_int_list(res.stdout, res.logs), [1, 2, 2], "top pair for [1, 2, 1, 2, 3]", res.logs)


def test_tie_breaks_by_first_appearance():
    res = run_ok("top-pair", "5", "6", "7", "8", "7", "8", "5", "6")
    # Both (5, 6) and (7, 8) appear twice; (5, 6) appears first.
    expect_eq(parse_int_list(res.stdout, res.logs), [5, 6, 2], "tie-break top pair", res.logs)


def test_stdin_space_separated():
    res = run_ok("top-pair", input="10 20 20 20 30\n")
    # Adjacent pairs: (10,20):1, (20,20):2, (20,30):1
    expect_eq(parse_int_list(res.stdout, res.logs), [20, 20, 2], "top pair from stdin ints", res.logs)


def test_stdin_json_array():
    res = run_ok("top-pair", input="[97, 98, 97, 98, 97, 98]")
    # Adjacent pairs: (97,98):3, (98,97):2
    expect_eq(parse_int_list(res.stdout, res.logs), [97, 98, 3], "top pair from stdin JSON", res.logs)


def test_too_few_tokens_prints_nothing():
    for args in [("top-pair", "42"), ("top-pair",)]:
        res = run_ok(*args, input="" if len(args) == 1 else None)
        expect_eq(res.stdout.strip(), "", f"output for {args}", res.logs)
