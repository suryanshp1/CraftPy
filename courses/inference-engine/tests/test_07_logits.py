"""Stage 7 — Logits: full GPT-2 forward pass with final LayerNorm and tied lm_head."""

from ie_helpers import assert_allclose, build_tiny_gpt2, parse_json_output, ref_gpt2_logits, run_ok


def test_full_gpt2_logits(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=707,
        vocab_size=14,
        n_positions=10,
        n_embd=8,
        n_head=2,
        n_layer=2,
    )
    prompt = [1, 4, 9, 2]
    res = run_ok("logits", model_path, ",".join(map(str, prompt)))
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_gpt2_logits(prompt, meta, tensors)
    assert_allclose(got, expected, tol=1e-4, what="GPT-2 logits", logs=res.logs)


def test_logits_are_causal_across_layers(tmp_path):
    model_path, _meta, _tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=708,
        vocab_size=12,
        n_positions=10,
        n_embd=6,
        n_head=3,
        n_layer=2,
    )
    short = parse_json_output(run_ok("logits", model_path, "2,5").stdout)
    longer = parse_json_output(run_ok("logits", model_path, "2,5,11,0").stdout)
    assert_allclose(longer[:2], short, tol=1e-5, what="prefix logits stay invariant when appending tokens")
