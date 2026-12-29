"""Stage 11 — Run GPT-2: end-to-end text generation from a prompt and vocabulary."""

from harness import expect_eq
from ie_helpers import build_story_gpt2, parse_json_output, run_ok


def test_generate_cat_story(tmp_path):
    model_path, vocab_path, vocab = build_story_gpt2(tmp_path / "story.safetensors", tmp_path / "vocab.json")
    res = run_ok("generate", model_path, vocab_path, "the cat", 4)
    data = parse_json_output(res.stdout, res.logs)
    expect_eq(data.get("prompt"), "the cat", "prompt", res.logs)
    expect_eq(data.get("prompt_ids"), [vocab["the"], vocab["cat"]], "prompt_ids", res.logs)
    expect_eq(
        data.get("generated_ids"),
        [vocab["sat"], vocab["on"], vocab["mat"], vocab["."]],
        "generated_ids",
        res.logs,
    )
    expect_eq(data.get("text"), "the cat sat on mat .", "generated text", res.logs)


def test_generate_once_upon_a_time(tmp_path):
    model_path, vocab_path, vocab = build_story_gpt2(tmp_path / "story.safetensors", tmp_path / "vocab.json")
    res = run_ok("generate", model_path, vocab_path, "Once upon", 2)
    data = parse_json_output(res.stdout, res.logs)
    expect_eq(data.get("prompt_ids"), [vocab["once"], vocab["upon"]], "prompt_ids (lowercased)", res.logs)
    expect_eq(data.get("generated_ids"), [vocab["a"], vocab["time"]], "generated_ids", res.logs)
    expect_eq(data.get("text"), "once upon a time", "generated text", res.logs)
