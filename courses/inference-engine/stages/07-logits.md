---
order: 7
id: logits
title: Logits
difficulty: medium
extension: base
estimate: 30
concepts:
- forward pass
- final LayerNorm
- weight tying
- lm_head
- logits
test: test_07_logits.py
hints:
- Read `n_layer`, `n_head`, and `eps` from the safetensors `__metadata__` dict (defaulting `eps` to `1e-5`).
- Layer weights in the `.safetensors` file are prefixed with `h.0.`, `h.1.`, ..., `h.{n_layer-1}.` — strip
  the prefix before passing them to your Stage 6 `transformer_block()`.
- GPT-2 ties `lm_head.weight` to `wte.weight` (`[V, D]`). Compute `x @ wte.T`, which means each logit
  `logits[t][v]` is the dot product of `x[t]` with `wte[v]`.
ref_files:
- app/main.py
check:
  question: What does weight tying between wte.weight and lm_head mean when computing logits?
  options:
    - The output projection reuses the transposed token embedding matrix [V, D] instead of storing a
      separate output weight tensor
    - Every token receives the exact same logit value
    - Only the first token in the prompt gets multiplied
  answer: 0
  explanation: GPT-2 shares wte.weight with the unembedding head, cutting parameter count
    significantly while keeping input/output token spaces aligned.
---

You now have a complete forward pass! In this stage you load an entire GPT-2 model from a
`.safetensors` file, embed the input tokens, pass them through every transformer block
`h.0 .. h.{L-1}`, apply the **final LayerNorm (`ln_f`)**, and project each position's hidden state
onto the vocabulary to produce raw unnormalized scores called **logits**.

## Your task

Implement the `logits` subcommand:

```bash
python -m app.main logits <model.safetensors> <id1,id2,...>
```

Print the `[T, V]` matrix of logits as JSON.

## Full GPT-2 forward pass

```
token_ids [T]
  │
  ▼
embed (wte + wpe) ──► x [T, D]
                        │
                        ▼
              ┌────────────────────┐
              │  h.0  Block        │  × n_layer
              │  h.1  Block        │
              │  ...               │
              └────────────────────┘
                        │
                        ▼
             ln_f (LayerNorm) ──► h [T, D]
                        │
                        ▼
         h @ wte.T (tied lm_head) ──► logits [T, V]
```

## Weight tying (`lm_head` == `wte`)

GPT-2 has **no separate `lm_head.weight` tensor** in its checkpoint. Instead, it reuses the token
embedding matrix `wte.weight` (`[V, D]`):

$$\text{logits}[t, v] = \sum_{d=0}^{D-1} h[t, d] \cdot \text{wte}[v, d]$$

That saves `V * D` parameters (`50,257 * 768 ≈ 38.6M` floats in GPT-2 Small!) and forces input
embeddings and output prediction vectors to live in the exact same geometric space.

## Model metadata

Our `.safetensors` files include standard `__metadata__` keys in the JSON header:

- `n_layer`: number of transformer blocks (e.g. `"2"`)
- `n_head`: number of attention heads (e.g. `"2"`)
- `eps`: LayerNorm epsilon (e.g. `"1e-5"`)

You can also infer `n_layer` by counting `h.0.ln_1.weight`, `h.1.ln_1.weight`, etc.

## Step by step

1. Load `(metadata, tensors)` via your `load_safetensors(model_path)` helper.
2. Parse `n_layer = int(metadata["n_layer"])`, `n_head = int(metadata["n_head"])`, and
   `eps = float(metadata.get("eps", 1e-5))`.
3. Run `x = embed_tokens(token_ids, tensors["wte.weight"], tensors["wpe.weight"])`.
4. For `i` in `range(n_layer)`:
   - Extract `{k[len(f"h.{i}."):]: v for k, v in tensors.items() if k.startswith(f"h.{i}.")}`.
   - Update `x = transformer_block(x, layer_weights, n_head, eps=eps)`.
5. Apply `x = layer_norm(x, tensors["ln_f.weight"], tensors["ln_f.bias"], eps)`.
6. Compute `logits = x @ wte.T` (`[T, V]`) and print `json.dumps(logits)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting `ln_f` after the last block** — pre-norm transformers leave the residual stream
  un-normalized until `ln_f`.
- **Doing `x @ wte` instead of `x @ wte.T`** — `wte` has shape `[V, D]`, so multiplying `x [T, D]`
  by `wte.T [D, V]` produces `[T, V]`.
- **Hardcoding `n_layer = 1` or `n_head = 2`** — read them from `__metadata__`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 7
python tester.py 7
```

Use `python tester.py -v 7` if you want the full pytest assertion diff.
