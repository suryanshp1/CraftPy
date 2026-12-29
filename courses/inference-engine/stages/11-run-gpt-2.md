---
order: 11
id: run-gpt-2
title: Run GPT-2
difficulty: medium
extension: base
estimate: 25
concepts:
- end-to-end inference
- vocabulary lookup
- text generation
test: test_11_run_gpt2.py
hints:
- 'Build the inverse map `id_to_token = {v: k for k, v in vocab.items()}` to decode token IDs back to
  strings.'
- Encode the prompt with `prompt.lower().split()` and look up each token using `vocab.get(tok, unk_id)`
  where `unk_id = vocab.get('<unk>', 0)`.
- Reuse your Stage 10 `kv_cache_decode(prompt_ids, steps, metadata, tensors)` to generate tokens, then
  slice `generated_ids = full_ids[len(prompt_ids):]`.
ref_files:
- app/main.py
check:
  question: When converting the full token ID list back to text in end-to-end decoding, why does a
    single naive split-by-space tokenizer fail on real GPT-2 models?
  options:
    - Subword/BPE tokens carry leading-space markers and split rare words across multiple byte
      tokens, so exact vocabulary lookup rules matter
    - Real models only output uppercase letters
    - JSON dictionaries cannot store integer keys or values
  answer: 0
  explanation: Real GPT-2 uses byte-level BPE (built in the Tokenizer course), where whitespace and
    UTF-8 bytes are part of the tokens themselves.
---

Everything comes together! In this final stage you connect your safetensors loader, embedding
layer, multi-head causal attention, LayerNorm, GELU MLP blocks, tied `lm_head`, and KV cache to a
vocabulary file and generate real readable text from a prompt.

## Your task

Implement the `generate` subcommand:

```bash
python -m app.main generate <model.safetensors> <vocab.json> <prompt> <steps>
```

`vocab.json` maps token strings to integer IDs:

```json
{
  "<unk>": 0,
  "<eos>": 1,
  "the": 2,
  "cat": 3,
  "sat": 4,
  "on": 5,
  "mat": 6,
  ".": 7
}
```

Encode the prompt by lowercasing and splitting on whitespace (`prompt.lower().split()`), mapping
unknown words to `vocab.get("<unk>", 0)`. Run KV-cached greedy decoding for `steps` new tokens,
decode every token ID back to text joined with `" "`, and print JSON:

```json
{
  "prompt": "the cat",
  "prompt_ids": [2, 3],
  "generated_ids": [4, 5, 6, 7],
  "text": "the cat sat on mat ."
}
```

## End-to-end pipeline

```
"the cat" ──► lower().split() ──► vocab lookup ──► [2, 3]
                                                      │
                                      KV-cached GPT-2 forward pass (× steps)
                                                      │
                                                      ▼
"the cat sat on mat ." ◄── " ".join(id_to_tok) ◄── [2, 3, 4, 5, 6, 7]
```

## What you just built

With zero ML libraries — not even NumPy — you implemented every core component inside modern LLM
inference engines like `llama.cpp`, `vLLM`, and Hugging Face Transformers:

- Binary `.safetensors` header and IEEE-754 float32 buffer parsing
- Token + learned positional embeddings (`wte` + `wpe`)
- Numerically stable softmax and causal scaled dot-product attention
- Multi-head attention with GPT-2's Conv1D `[in, out]` weight layout
- LayerNorm with population variance and epsilon stability
- Pre-norm transformer blocks with the tanh GELU MLP
- Weight-tied `lm_head` logit projection
- Greedy and seeded temperature/top-k inverse-CDF sampling
- Per-layer KV caching reducing decode complexity from $O(T^2)$ to $O(T)$ per step

From here, you can plug in your BPE tokenizer (from the **Build your own Tokenizer** course), load
real GPT-2 Small (124M) `.safetensors` weights, or accelerate the `matmul` inner loop with NumPy,
C, or CUDA/Metal kernels!

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting `.lower()` when encoding the prompt** — `"Once upon"` must match lowercase `"once"`
  and `"upon"` in `vocab.json`.
- **Putting `full_ids` in `generated_ids`** — `generated_ids` holds only the `steps` newly
  generated IDs; `text` joins `prompt_ids + generated_ids`.
- **Modifying `prompt` in the output JSON** — echo the original `prompt` string verbatim.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 11
python tester.py 11
```

Use `python tester.py -v 11` if you want the full pytest assertion diff.
