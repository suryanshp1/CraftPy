"""Stage 2 — Embed tokens: sum token embeddings (wte) and position embeddings (wpe)."""

from ie_helpers import assert_allclose, build_tiny_gpt2, parse_json_output, run_ok


def test_embed_sequence(tmp_path):
    model_path, _meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors", seed=7, vocab_size=16, n_positions=12, n_embd=6, n_head=2, n_layer=1
    )
    token_ids = [3, 0, 15, 3]  # repeated token ID verifies positional embeddings differ
    res = run_ok("embed", model_path, ",".join(map(str, token_ids)))
    got = parse_json_output(res.stdout, res.logs)
    expected = [
        [a + b for a, b in zip(tensors["wte.weight"][tid], tensors["wpe.weight"][pos])]
        for pos, tid in enumerate(token_ids)
    ]
    assert_allclose(got, expected, tol=1e-5, what="embeddings", logs=res.logs)
    # Token 3 appears at pos 0 and pos 3; their embeddings must differ because of wpe
    assert got[0] != got[3], "Repeated token IDs at different positions must get different position embeddings."


def test_embed_single_token(tmp_path):
    model_path, _meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors", seed=13, vocab_size=10, n_positions=6, n_embd=4, n_head=2, n_layer=1
    )
    res = run_ok("embed", model_path, "5")
    got = parse_json_output(res.stdout, res.logs)
    expected = [[a + b for a, b in zip(tensors["wte.weight"][5], tensors["wpe.weight"][0])]]
    assert_allclose(got, expected, tol=1e-5, what="single token embedding", logs=res.logs)
