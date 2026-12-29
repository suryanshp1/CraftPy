"""Stage 10 — KV cache: cached decoding must match uncached greedy decoding exactly."""

from harness import check, expect_eq
from ie_helpers import build_tiny_gpt2, parse_json_output, ref_greedy, run_ok


def test_kv_cache_matches_uncached_multi_layer(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=1010,
        vocab_size=20,
        n_positions=24,
        n_embd=12,
        n_head=3,
        n_layer=3,
    )
    prompt = [4, 11, 2, 17, 0]
    steps = 8
    res = run_ok("kv-cache", model_path, ",".join(map(str, prompt)), steps)
    data = parse_json_output(res.stdout, res.logs)

    expected = ref_greedy(prompt, steps, meta, tensors)
    expect_eq(data.get("uncached"), expected, "uncached greedy sequence", res.logs)
    expect_eq(data.get("cached"), expected, "cached greedy sequence", res.logs)
    expect_eq(data.get("matches"), True, "matches flag", res.logs)
    expect_eq(data.get("prefill_tokens"), len(prompt), "prefill_tokens", res.logs)
    expect_eq(data.get("decode_steps"), steps - 1, "decode_steps", res.logs)
    expected_cache_len = len(prompt) + steps - 1
    expect_eq(data.get("cache_lengths"), [expected_cache_len] * 3, "cache_lengths per layer", res.logs)


def test_kv_cache_single_token_prompt(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=1011,
        vocab_size=14,
        n_positions=16,
        n_embd=8,
        n_head=2,
        n_layer=2,
    )
    prompt = [9]
    steps = 6
    res = run_ok("kv-cache", model_path, "9", steps)
    data = parse_json_output(res.stdout, res.logs)
    expected = ref_greedy(prompt, steps, meta, tensors)
    check(data.get("matches") is True, "matches must be True", res.logs)
    expect_eq(data.get("cached"), expected, "cached sequence for single-token prompt", res.logs)
    expect_eq(data.get("cache_lengths"), [len(prompt) + steps - 1] * 2, "cache_lengths", res.logs)
