---
order: 3
id: causal-attention
title: Causal attention
difficulty: medium
extension: base
estimate: 35
concepts:
- self-attention
- causal masking
- scaled dot product
- softmax stability
test: test_03_causal_attention.py
hints:
- Scale every dot product by `1 / math.sqrt(d_k)` before softmax so variance stays O(1) as `d_k` grows.
- Never compute `math.exp(s)` directly — subtract `m = max(scores)` first! `exp(s - m)` produces the exact
  same probabilities without overflowing float64.
- For a causal mask at query index `i`, simply restrict the loop to `j in range(i + 1)` — future tokens
  `j > i` get exact probability `0.0`.
ref_files:
- app/main.py
check:
  question: Why do we subtract the row maximum before exponentiating inside softmax, and mask future
    positions with -inf BEFORE softmax?
  options:
    - Subtracting max prevents float overflow in exp(), and -inf turns future attention weights into
      exactly 0.0 without leaking probability mass
    - It makes matrix multiplication run on fewer heads
    - Masking after softmax produces the exact same probabilities
  answer: 0
  explanation: exp(x - m) avoids overflow while leaving ratios identical, and exp(-inf) = 0 guarantees
    valid causal weights that still sum to 1.0.
---

Self-attention lets every token look back at previous tokens and gather relevant context. In a
decoder-only model like GPT-2, attention is **causal**: token `i` may only attend to tokens
`0, 1, ..., i`. It can never peek at future tokens `j > i`.

## Your task

Implement the `causal-attn` subcommand:

```bash
python -m app.main causal-attn <input.json>
```

The input JSON contains three 2D lists:

```json
{
  "q": [[...]],   // [T, d_k]
  "k": [[...]],   // [T, d_k]
  "v": [[...]]    // [T, d_v]
}
```

Print the resulting `[T, d_v]` 2D list of floats as JSON.

## Formula & matrix shapes

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{Q K^T}{\sqrt{d_k}} + M\right) V$$

where $M_{i,j} = 0$ if $j \le i$ and $-\infty$ if $j > i$.

```
Q [T, d_k]  @  K^T [d_k, T]  ──►  Scores [T, T]  (lower-triangular)

  j:  0    1    2    3
i=0 [ s00  -∞   -∞   -∞ ]
i=1 [ s10  s11  -∞   -∞ ]  ──►  row-wise softmax  ──►  W [T, T] @ V [T, d_v]  ──►  Out [T, d_v]
i=2 [ s20  s21  s22  -∞ ]
i=3 [ s30  s31  s32  s33]
```

## Numerical stability trick for softmax

Naive softmax breaks as soon as any score exceeds ~`709` (because `math.exp(710)` raises
`OverflowError` in IEEE-754 float64). Subtract the maximum score before exponentiating:

```python
def softmax(scores):
    m = max(scores)
    exps = [math.exp(s - m) for s in scores]
    total = sum(exps)
    return [e / total for e in exps]
```

Because subtracting a constant $m$ multiplies both numerator and denominator by $e^{-m}$, the
output distribution is **mathematically identical**, while the largest exponent is guaranteed to
be $e^0 = 1.0$.

## Why divide by $\sqrt{d_k}$?

If entries of `q` and `k` have mean `0` and variance `1`, their dot product has variance `d_k`.
Without dividing by $\sqrt{d_k}$, large dot products push softmax into flat regions where one entry
is ~`1.0` and gradients vanish.

## Step by step

1. Parse `q`, `k`, `v` from `input.json`.
2. Let `d_k = len(q[0])`, `d_v = len(v[0])`, and `scale = 1.0 / math.sqrt(d_k)`.
3. For each query index `i` from `0` to `T - 1`:
   - Compute scaled dot products for `j` in `0..i` (skipping `j > i` implements the causal mask!).
   - Run your numerically stable `softmax(scores)`.
   - Compute the weighted sum of `v[0..i]` using those weights.
4. Print `json.dumps(out)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Calling `math.exp(s)` without subtracting `max(scores)`** — the stability test passes huge
  scores (`1000.0`) specifically to catch this.
- **Masking with `0.0` instead of `-inf` before softmax** — `exp(0) = 1.0`, which still puts
  large probability mass on future tokens! Exclude `j > i` completely before softmax.
- **Forgetting `1 / sqrt(d_k)` scaling** — row 0 is unaffected (softmax of one element is always
  `1.0`), but rows `1..T-1` will be too sharp.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 3
python tester.py 3
```

Use `python tester.py -v 3` if you want the full pytest assertion diff.
