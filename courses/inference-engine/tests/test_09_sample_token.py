"""Stage 9 — Sample a token: deterministic seeded temperature + top-k inverse-CDF sampling."""

from harness import expect_eq
from ie_helpers import build_tiny_gpt2, parse_json_output, ref_greedy, ref_sample, run_ok


def test_seeded_sample_matches_reference(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=909,
        vocab_size=16,
        n_positions=16,
        n_embd=8,
        n_head=2,
        n_layer=2,
    )
    prompt = [2, 6]
    res = run_ok("sample", model_path, "2,6", 5, "--temp", "0.8", "--top-k", "5", "--seed", "123")
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_sample(prompt, 5, 0.8, 5, 123, meta, tensors)
    expect_eq(got, expected, "top-k sampled token IDs", res.logs)


def test_sample_full_vocab_without_top_k(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=910,
        vocab_size=16,
        n_positions=16,
        n_embd=8,
        n_head=2,
        n_layer=2,
    )
    prompt = [0, 5, 10]
    res = run_ok("sample", model_path, "0,5,10", 4, "--temp", "1.3", "--top-k", "0", "--seed", "99")
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_sample(prompt, 4, 1.3, 0, 99, meta, tensors)
    expect_eq(got, expected, "full-vocab sampled token IDs", res.logs)


def test_sample_temp_zero_matches_greedy(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=911,
        vocab_size=12,
        n_positions=12,
        n_embd=6,
        n_head=2,
        n_layer=1,
    )
    prompt = [1, 3]
    res = run_ok("sample", model_path, "1,3", 4, "--temp", "0", "--top-k", "3", "--seed", "7")
    got = parse_json_output(res.stdout, res.logs)
    expect_eq(got, ref_greedy(prompt, 4, meta, tensors), "temp=0 falls back to greedy", res.logs)
