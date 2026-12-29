"""Stage 6 — Transformer block: full GPT-2 pre-norm block (LN1 -> MHA -> + -> LN2 -> MLP -> +)."""

import json
import random

from ie_helpers import assert_allclose, parse_json_output, ref_block, run_ok


def test_transformer_block_matches_reference(tmp_path):
    rng = random.Random(606)
    t, d, n_head = 4, 8, 2
    x = [[rng.uniform(-1.0, 1.0) for _ in range(d)] for _ in range(t)]
    weights = {
        "ln_1.weight": [rng.uniform(0.7, 1.3) for _ in range(d)],
        "ln_1.bias": [rng.uniform(-0.1, 0.1) for _ in range(d)],
        "attn.c_attn.weight": [[rng.uniform(-0.35, 0.35) for _ in range(3 * d)] for _ in range(d)],
        "attn.c_attn.bias": [rng.uniform(-0.1, 0.1) for _ in range(3 * d)],
        "attn.c_proj.weight": [[rng.uniform(-0.35, 0.35) for _ in range(d)] for _ in range(d)],
        "attn.c_proj.bias": [rng.uniform(-0.1, 0.1) for _ in range(d)],
        "ln_2.weight": [rng.uniform(0.7, 1.3) for _ in range(d)],
        "ln_2.bias": [rng.uniform(-0.1, 0.1) for _ in range(d)],
        "mlp.c_fc.weight": [[rng.uniform(-0.3, 0.3) for _ in range(4 * d)] for _ in range(d)],
        "mlp.c_fc.bias": [rng.uniform(-0.1, 0.1) for _ in range(4 * d)],
        "mlp.c_proj.weight": [[rng.uniform(-0.3, 0.3) for _ in range(d)] for _ in range(4 * d)],
        "mlp.c_proj.bias": [rng.uniform(-0.1, 0.1) for _ in range(d)],
    }
    inp = tmp_path / "block.json"
    inp.write_text(
        json.dumps({"x": x, "n_head": n_head, "eps": 1e-5, "weights": weights}),
        encoding="utf-8",
    )

    res = run_ok("block", inp)
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_block(x, weights, n_head, eps=1e-5)
    assert_allclose(got, expected, tol=1e-5, what="transformer block output", logs=res.logs)
