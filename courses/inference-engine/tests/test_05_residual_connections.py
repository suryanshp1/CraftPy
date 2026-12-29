"""Stage 5 — Residual connections: add residual stream and apply LayerNorm."""

import json
import random

from ie_helpers import assert_allclose, parse_json_output, ref_add_2d, ref_layer_norm, run_ok


def test_residual_layernorm_matches_reference(tmp_path):
    rng = random.Random(303)
    t, d = 4, 8
    x = [[rng.uniform(-2.0, 2.0) for _ in range(d)] for _ in range(t)]
    sub = [[rng.uniform(-1.0, 1.0) for _ in range(d)] for _ in range(t)]
    ln_w = [rng.uniform(0.5, 1.5) for _ in range(d)]
    ln_b = [rng.uniform(-0.3, 0.3) for _ in range(d)]
    eps = 1e-5
    inp = tmp_path / "res.json"
    inp.write_text(
        json.dumps({"x": x, "sublayer": sub, "ln_w": ln_w, "ln_b": ln_b, "eps": eps}),
        encoding="utf-8",
    )

    res = run_ok("residual", inp)
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_layer_norm(ref_add_2d(x, sub), ln_w, ln_b, eps)
    assert_allclose(got, expected, tol=1e-5, what="residual + layernorm", logs=res.logs)


def test_layernorm_constant_row_uses_eps(tmp_path):
    # Variance is 0.0; without eps inside sqrt this divides by zero
    x = [[5.0, 5.0, 5.0, 5.0]]
    sub = [[-2.0, -2.0, -2.0, -2.0]]
    ln_w = [1.0, 2.0, 3.0, 4.0]
    ln_b = [0.5, -0.5, 1.0, -1.0]
    inp = tmp_path / "const.json"
    inp.write_text(
        json.dumps({"x": x, "sublayer": sub, "ln_w": ln_w, "ln_b": ln_b, "eps": 1e-5}),
        encoding="utf-8",
    )

    res = run_ok("residual", inp)
    got = parse_json_output(res.stdout, res.logs)
    assert_allclose(got, [ln_b], tol=1e-5, what="constant row yields beta", logs=res.logs)
