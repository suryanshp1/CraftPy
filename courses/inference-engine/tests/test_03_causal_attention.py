"""Stage 3 — Causal attention: single-head scaled dot-product attention with causal mask."""

import json
import random

from ie_helpers import assert_allclose, parse_json_output, ref_causal_attn, run_ok


def test_causal_attention_matches_reference(tmp_path):
    rng = random.Random(101)
    t, dk, dv = 5, 4, 3
    q = [[rng.uniform(-1.0, 1.0) for _ in range(dk)] for _ in range(t)]
    k = [[rng.uniform(-1.0, 1.0) for _ in range(dk)] for _ in range(t)]
    v = [[rng.uniform(-2.0, 2.0) for _ in range(dv)] for _ in range(t)]
    inp = tmp_path / "attn.json"
    inp.write_text(json.dumps({"q": q, "k": k, "v": v}), encoding="utf-8")

    res = run_ok("causal-attn", inp)
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_causal_attn(q, k, v)
    assert_allclose(got, expected, tol=1e-5, what="causal attention", logs=res.logs)


def test_causal_mask_blocks_future_tokens(tmp_path):
    q = [[1.0, 0.0], [0.5, 0.5], [0.0, 1.0]]
    k = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
    v1 = [[10.0, 0.0], [0.0, 10.0], [999.0, -999.0]]
    v2 = [[10.0, 0.0], [0.0, 10.0], [-500.0, 500.0]]

    p1 = tmp_path / "a1.json"
    p2 = tmp_path / "a2.json"
    p1.write_text(json.dumps({"q": q, "k": k, "v": v1}), encoding="utf-8")
    p2.write_text(json.dumps({"q": q, "k": k, "v": v2}), encoding="utf-8")

    r1 = run_ok("causal-attn", p1)
    r2 = run_ok("causal-attn", p2)
    o1 = parse_json_output(r1.stdout, r1.logs)
    o2 = parse_json_output(r2.stdout, r2.logs)
    # Row 0 and row 1 must be completely unaffected by changing future token 2
    assert_allclose(o1[0], v1[0], tol=1e-5, what="row 0 attends only to token 0", logs=r1.logs)
    assert_allclose(o1[:2], o2[:2], tol=1e-6, what="past rows ignore future value changes", logs=r1.logs)


def test_softmax_numerical_stability(tmp_path):
    # Huge scores would overflow math.exp(s) without subtracting max(scores)
    q = [[1000.0, 1000.0], [1000.0, -1000.0]]
    k = [[1000.0, 1000.0], [1000.0, -1000.0]]
    v = [[1.0, 2.0], [3.0, 4.0]]
    inp = tmp_path / "large.json"
    inp.write_text(json.dumps({"q": q, "k": k, "v": v}), encoding="utf-8")

    res = run_ok("causal-attn", inp)
    got = parse_json_output(res.stdout, res.logs)
    assert_allclose(got, ref_causal_attn(q, k, v), tol=1e-5, what="stable causal attention", logs=res.logs)
