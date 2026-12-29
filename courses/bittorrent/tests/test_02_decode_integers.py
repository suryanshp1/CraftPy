"""Stage 2 — Decode bencoded integers."""
from harness import run_program
from bt_helpers import assert_json_output


def test_decode_integers():
    for raw, expected in [
        ("i52e", 52),
        ("i-52e", -52),
        ("i0e", 0),
        ("i4294967296e", 4294967296),
    ]:
        res = run_program("decode", raw)
        assert_json_output(res, expected, f"decode {raw!r}")
