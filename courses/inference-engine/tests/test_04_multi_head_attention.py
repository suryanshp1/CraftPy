"""Stage 4 — Multi-head attention: QKV projection, split heads, concat, output projection."""

import json
import random

from ie_helpers import assert_allclose, parse_json_output, ref_mha, run_ok


def _make_mha_payload(seed: int, t: int, d: int, n_head: int) -> dict:
    rng = random.Random(seed)
    return {
        "x": [[rng.uniform(-0.8, 0.8) for _ in range(d)] for _ in range(t)],
        "n_head": n_head,
        "c_attn_w": [[rng.uniform(-0.4, 0.4) for _ in range(3 * d)] for _ in range(d)],
        "c_attn_b": [rng.uniform(-0.1, 0.1) for _ in range(3 * d)],
        "c_proj_w": [[rng.uniform(-0.4, 0.4) for _ in range(d)] for _ in range(d)],
        "c_proj_b": [rng.uniform(-0.1, 0.1) for _ in range(d)],
    }


def test_mha_two_heads(tmp_path):
    payload = _make_mha_payload(seed=21, t=4, d=8, n_head=2)
    inp = tmp_path / "mha2.json"
    inp.write_text(json.dumps(payload), encoding="utf-8")
    res = run_ok("mha", inp)
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_mha(
        payload["x"],
        payload["n_head"],
        payload["c_attn_w"],
        payload["c_attn_b"],
        payload["c_proj_w"],
        payload["c_proj_b"],
    )
    assert_allclose(got, expected, tol=1e-5, what="2-head attention", logs=res.logs)


def test_mha_three_heads(tmp_path):
    payload = _make_mha_payload(seed=55, t=3, d=6, n_head=3)
    inp = tmp_path / "mha3.json"
    inp.write_text(json.dumps(payload), encoding="utf-8")
    res = run_ok("mha", inp)
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_mha(
        payload["x"],
        payload["n_head"],
        payload["c_attn_w"],
        payload["c_attn_b"],
        payload["c_proj_w"],
        payload["c_proj_b"],
    )
    assert_allclose(got, expected, tol=1e-5, what="3-head attention", logs=res.logs)
