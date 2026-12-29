"""Stage 1 — Decode bencoded strings."""
from harness import run_program
from bt_helpers import assert_json_output


def test_decode_simple_strings():
    for raw, expected in [
        ("5:hello", "hello"),
        ("0:", ""),
        ("10:bittorrent", "bittorrent"),
        ("12:hello:world!", "hello:world!"),
    ]:
        res = run_program("decode", raw)
        assert_json_output(res, expected, f"decode {raw!r}")
