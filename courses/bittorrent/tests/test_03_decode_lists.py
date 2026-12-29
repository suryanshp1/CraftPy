"""Stage 3 — Decode bencoded lists."""
from harness import run_program
from bt_helpers import assert_json_output


def test_decode_lists():
    for raw, expected in [
        ("l5:helloi52ee", ["hello", 52]),
        ("le", []),
        ("ll4:spami1eel3:egg4:hamsee", [["spam", 1], ["egg", "hams"]]),
        ("li-10e0:l3:abcee", [-10, "", ["abc"]]),
    ]:
        res = run_program("decode", raw)
        assert_json_output(res, expected, f"decode {raw!r}")
