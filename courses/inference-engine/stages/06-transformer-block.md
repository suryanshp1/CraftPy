---
order: 6
id: transformer-block
title: Transformer block
difficulty: medium
extension: base
estimate: 40
concepts:
- transformer block
- pre-norm
- MLP
- GELU activation
test: test_06_transformer_block.py
hints:
- 'GPT-2 uses **pre-norm**: apply `ln_1` *before* attention and `ln_2` *before* the MLP, adding each sublayer
  output to the un-normalized residual stream `x`.'
- 'Use GPT-2''s exact tanh approximation for GELU: `0.5 * v * (1.0 + math.tanh(math.sqrt(2.0 / math.pi)
  * (v + 0.044715 * v**3)))`.'
- The MLP expands `[T, D]` → `[T, 4*D]` via `c_fc`, applies GELU elementwise, and projects back `[T, 4*D]`
  → `[T, D]` via `c_proj`.
ref_files:
- app/main.py
check:
  question: In a GPT-2 pre-norm transformer block, where is LayerNorm applied relative to attention
    and the MLP?
  options:
    - Before each sublayer, with the unmodified residual stream added directly to each sublayer
      output
    - Only once after both sublayers finish
    - Only inside the GELU activation function
  answer: 0
  explanation: Pre-norm keeps the residual highway clean (x = x + attn(ln1(x)); x = x + mlp(ln2(x))),
    stabilizing gradients in deep transformers.
---

Every GPT-2 layer is the exact same **pre-norm transformer block** stacked `n_layer` times (12 in
GPT-2 Small, 48 in GPT-2 XL). You already built every piece: LayerNorm, multi-head causal
attention, and residual addition. Now add the two-layer **GELU MLP** and wire them together.

## Your task

Implement the `block` subcommand:

```bash
python -m app.main block <input.json>
```

Input JSON schema:

```json
{
  "x": [[...]],
  "n_head": 2,
  "eps": 1e-5,
  "weights": {
    "ln_1.weight": [...],          // [D]
    "ln_1.bias": [...],            // [D]
    "attn.c_attn.weight": [[...]], // [D, 3*D]
    "attn.c_attn.bias": [...],     // [3*D]
    "attn.c_proj.weight": [[...]], // [D, D]
    "attn.c_proj.bias": [...],     // [D]
    "ln_2.weight": [...],          // [D]
    "ln_2.bias": [...],            // [D]
    "mlp.c_fc.weight": [[...]],    // [D, 4*D]
    "mlp.c_fc.bias": [...],        // [4*D]
    "mlp.c_proj.weight": [[...]],  // [4*D, D]
    "mlp.c_proj.bias": [...]       // [D]
  }
}
```

Print the output `[T, D]` 2D list of floats as JSON.

## Block diagram

```
x [T, D] ──────────────────────────────────────────┐
  │                                                │
  ▼                                                │
LN1 (ln_1) ──► MHA (c_attn, c_proj) ────────────► (+) ──► x1 [T, D] ────────────────────────┐
                                                                │                            │
                                                                ▼                            │
                                                   LN2 (ln_2) ──► c_fc [D, 4D]               │
                                                                ──► GELU                     │
                                                                ──► c_proj [4D, D] ────────► (+) ──► out [T, D]
```

## GELU formula (GPT-2 exact approximation)

GPT-2 uses the smooth **Gaussian Error Linear Unit** (`gelu_new` in Hugging Face):

$$\text{GELU}(x) = 0.5 \cdot x \cdot \left(1 + \tanh\!\left(\sqrt{\frac{2}{\pi}} \cdot \left(x + 0.044715 \cdot x^3\right)\right)\right)$$

Unlike ReLU (which hard-zeroes all negative values), GELU smoothly weights negative values by
their probability under a standard normal distribution, which avoids dead neurons and improves
language modeling quality.

## Step by step

1. `h1 = layer_norm(x, w["ln_1.weight"], w["ln_1.bias"], eps)`
2. `attn_out = multi_head_attention(h1, n_head, ...)`
3. `x = add_2d(x, attn_out)`
4. `h2 = layer_norm(x, w["ln_2.weight"], w["ln_2.bias"], eps)`
5. `fc = add_bias(matmul(h2, w["mlp.c_fc.weight"]), w["mlp.c_fc.bias"])` (`[T, 4*D]`)
6. `act = gelu(fc)` (`[T, 4*D]`)
7. `mlp_out = add_bias(matmul(act, w["mlp.c_proj.weight"]), w["mlp.c_proj.bias"])` (`[T, D]`)
8. `x = add_2d(x, mlp_out)`
9. Print `json.dumps(x)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Passing `h1` (instead of `x`) into the residual add** — in pre-norm GPT-2, you add `attn_out`
  to the original `x`, NOT the normalized `h1`.
- **Using ReLU or `math.erf` GELU instead of the tanh approximation** — match GPT-2's tanh
  formula above so float comparisons pass cleanly.
- **Swapping `ln_1` and `ln_2`** — `ln_1` feeds attention; `ln_2` feeds the MLP.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 6
python tester.py 6
```

Use `python tester.py -v 6` if you want the full pytest assertion diff.
