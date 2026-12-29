---
order: 5
id: residual-connections
title: Residual connections
difficulty: medium
extension: base
estimate: 25
concepts:
- LayerNorm
- residual stream
- population variance
- epsilon stability
test: test_05_residual_connections.py
hints:
- LayerNorm uses **population** variance (divide by `D`, NOT `D - 1`), matching PyTorch `nn.LayerNorm`
  and GPT-2.
- 'Always add `eps` *inside* the square root: `1.0 / math.sqrt(var + eps)` — otherwise a constant row
  divides by zero.'
- 'For each row:

  ```python

  mean = sum(row) / len(row)

  var = sum((v - mean) ** 2 for v in row) / len(row)

  inv = 1.0 / math.sqrt(var + eps)

  normed = [((v - mean) * inv) * w + b for v, w, b in zip(row, ln_w, ln_b)]

  ```'
ref_files:
- app/main.py
check:
  question: Why does LayerNorm divide by sqrt(variance + eps) using population variance instead of
    sample variance (n - 1)?
  options:
    - LayerNorm normalizes a fixed feature vector per token matching the exact training formula, and
      eps prevents division by zero on constant rows
    - Sample variance cannot be computed in Python
    - eps is only used to randomize outputs
  answer: 0
  explanation: Both PyTorch LayerNorm and GPT-2 checkpoints define normalization with population
    variance (dividing by D) and epsilon inside the square root.
---

Deep transformers stack dozens or hundreds of layers. Two simple tricks keep gradients healthy and
activations well-scaled across all of them:

1. **Residual connections** add each sublayer's output directly back onto the input stream
   (`x + sublayer`), creating an unimpeded gradient highway.
2. **LayerNorm** re-centers and re-scales every token vector across its feature dimension `D`,
   preventing values from exploding or vanishing.

## Your task

Implement the `residual` subcommand:

```bash
python -m app.main residual <input.json>
```

Input JSON schema:

```json
{
  "x": [[...]],         // [T, D]
  "sublayer": [[...]],  // [T, D]
  "ln_w": [...],        // [D]  (gamma / scale)
  "ln_b": [...],        // [D]  (beta / shift)
  "eps": 1e-5           // optional, default 1e-5
}
```

Compute `LayerNorm(x + sublayer, ln_w, ln_b, eps)` row-wise across `D` and print the `[T, D]`
result as JSON.

## Formula

For each token row $u \in \mathbb{R}^D$ where $u = x[t] + \text{sublayer}[t]$:

$$\mu = \frac{1}{D} \sum_{d=0}^{D-1} u_d, \qquad \sigma^2 = \frac{1}{D} \sum_{d=0}^{D-1} (u_d - \mu)^2$$

$$\text{LayerNorm}(u)_d = \frac{u_d - \mu}{\sqrt{\sigma^2 + \varepsilon}} \cdot \gamma_d + \beta_d$$

```
x [T, D] ─────────┐
                  ├──► (+) ──► u [T, D] ──► row-wise mean/var ──► normalize ──► * γ + β ──► Out [T, D]
sublayer [T, D] ──┘
```

> **Note on Pre-Norm vs Post-Norm:** This stage tests the two primitives together as post-norm
> `LayerNorm(x + sublayer)`. In Stage 6 (GPT-2's actual architecture), you will call the **same**
> `layer_norm()` helper *before* each sublayer: `x = x + mha(layer_norm(x))`. Pre-norm keeps the
> residual stream completely unscaled, which stabilizes training in deep LLMs.

## Step by step

1. Parse `x`, `sublayer`, `ln_w`, `ln_b`, and `eps = data.get("eps", 1e-5)`.
2. Add `x` and `sublayer` elementwise to produce `u` (`[T, D]`).
3. Implement a reusable `layer_norm(matrix, weight, bias, eps)` function — Stages 6 and 7 call it
   directly!
4. Print `json.dumps(result)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Dividing variance by `D - 1` (sample variance)** — PyTorch `nn.LayerNorm` and GPT-2 always
  divide by `D` (population variance).
- **Normalizing across tokens (`T`) instead of features (`D`)** — that would be BatchNorm-style
  and would leak future tokens! LayerNorm operates strictly on one token row at a time.
- **Putting `eps` outside the square root (`sqrt(var) + eps`)** — it must be `sqrt(var + eps)`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 5
python tester.py 5
```

Use `python tester.py -v 5` if you want the full pytest assertion diff.
