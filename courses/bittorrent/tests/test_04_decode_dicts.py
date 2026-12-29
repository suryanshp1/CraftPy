"""Stage 4 — Decode bencoded dictionaries."""
from harness import run_program
from bt_helpers import assert_json_output


def test_decode_dicts():
    for raw, expected in [
        ("d3:foo3:bar5:helloi52ee", {"foo": "bar", "hello": 52}),
        ("de", {}),
        ("d5:innerd1:ai1e1:bli2ei3eee4:name4:teste", {"inner": {"a": 1, "b": [2, 3]}, "name": "test"}),
        ("d4:listl3:one3:twoe3:numi-7ee", {"list": ["one", "two"], "num": -7}),
    ]:
        res = run_program("decode", raw)
        assert_json_output(res, expected, f"decode {raw!r}")
