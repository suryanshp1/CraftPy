"""Stage 8 — Greedy decode: repeatedly append argmax of the last position's logits."""

from harness import expect_eq
from ie_helpers import build_tiny_gpt2, parse_json_output, ref_greedy, run_ok


def test_greedy_decode_sequence(tmp_path):
    model_path, meta, tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors",
        seed=808,
        vocab_size=16,
        n_positions=16,
        n_embd=8,
        n_head=2,
        n_layer=2,
    )
    prompt = [3, 7, 1]
    steps = 5
    res = run_ok("greedy", model_path, ",".join(map(str, prompt)), steps)
    got = parse_json_output(res.stdout, res.logs)
    expected = ref_greedy(prompt, steps, meta, tensors)
    expect_eq(got, expected, "greedy decoded token IDs", res.logs)


def test_greedy_zero_steps_returns_prompt(tmp_path):
    model_path, _meta, _tensors = build_tiny_gpt2(
        tmp_path / "gpt2.safetensors", seed=809, vocab_size=12, n_positions=12, n_embd=6, n_head=2, n_layer=1
    )
    res = run_ok("greedy", model_path, "4,2", 0)
    expect_eq(parse_json_output(res.stdout, res.logs), [4, 2], "0-step greedy output", res.logs)
