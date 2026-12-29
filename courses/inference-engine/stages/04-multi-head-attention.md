---
order: 4
id: multi-head-attention
title: Multi-head attention
difficulty: medium
extension: base
estimate: 40
concepts:
- multi-head attention
- QKV projection
- Conv1D layout
- head concatenation
test: test_04_multi_head_attention.py
hints:
- GPT-2 stores projection weights in `[in_features, out_features]` layout (`y = x @ W + b`), so `c_attn_w`
  has shape `[D, 3*D]` — do NOT transpose it.
- Slice each QKV row into `q = row[:D]`, `k = row[D:2*D]`, `v = row[2*D:]`, then split each into `H` contiguous
  chunks of size `d_k = D // H`.
- After running `causal_attention` independently on each head `h`, concatenate `[head_out[h][i] for h
  in range(H)]` back into `[T, D]`, then project with `c_proj_w` and `c_proj_b`.
ref_files:
- app/main.py
check:
  question: When splitting a [T, D] projection into H heads, what breaks if you accidentally
    interleave dimensions across heads instead of slicing contiguous d_k blocks?
  options:
    - Each head mixes unrelated channels from the Conv1D weights, producing completely wrong
      attention scores even though shapes still match
    - Python raises a SyntaxError immediately
    - Softmax automatically reorders the dimensions
  answer: 0
  explanation: Shape bugs can stay silent! GPT-2 stores head slices contiguously within each Q/K/V
    segment of size D, so slicing order must match the trained weights.
---

One attention head can only compute one similarity pattern per position. **Multi-head attention**
runs `H` smaller attention heads in parallel — one head might track the previous word, another
might track subject-verb agreement, another punctuation — then merges their outputs with a learned
projection matrix.

## Your task

Implement the `mha` subcommand:

```bash
python -m app.main mha <input.json>
```

Input JSON schema:

```json
{
  "x": [[...]],         // [T, D]
  "n_head": 2,          // H (must divide D evenly)
  "c_attn_w": [[...]],  // [D, 3*D]  (GPT-2 Conv1D layout: x @ W + b)
  "c_attn_b": [...],    // [3*D]
  "c_proj_w": [[...]],  // [D, D]
  "c_proj_b": [...]     // [D]
}
```

Print the output matrix `[T, D]` as JSON.

## Shape flow

```
x [T, D]
  │
  │  x @ c_attn_w + c_attn_b
  ▼
qkv [T, 3*D]
  │
  ├──► Q [T, D] ──► split into H heads ──► [H, T, d_k]
  ├──► K [T, D] ──► split into H heads ──► [H, T, d_k]   (d_k = D // H)
  └──► V [T, D] ──► split into H heads ──► [H, T, d_k]
                                                │
                         causal_attention() per head h
                                                ▼
                                     head_out [H, T, d_k]
                                                │
                         concat along last dim (heads 0..H-1)
                                                ▼
                                        concat [T, D]
                                                │
                              concat @ c_proj_w + c_proj_b
                                                ▼
                                          out [T, D]
```

## Important: GPT-2's weight layout

PyTorch's `nn.Linear` stores weights as `[out, in]`, so people often write `x @ W.T`. **GPT-2**
originally used a `Conv1D` helper that stores weights as **`[in, out]`**, so the projection is
simply:

$$y = x W + b$$

Both this course's JSON inputs and its `.safetensors` files use GPT-2's authentic `[in, out]`
layout.

## Step by step

1. Implement clean `matmul(a, b)` and `add_bias(x, b)` helpers (pure Python).
2. Compute `qkv = add_bias(matmul(x, c_attn_w), c_attn_b)` → `[T, 3*D]`.
3. Split columns into `q_all = [r[:D]]`, `k_all = [r[D:2*D]]`, `v_all = [r[2*D:]]`.
4. Set `d_k = D // n_head`. For each head `h` in `0..n_head-1`:
   - Slice columns `[h * d_k : (h + 1) * d_k]` from `q_all`, `k_all`, and `v_all`.
   - Call your Stage 3 `causal_attention(qh, kh, vh)` → `[T, d_k]`.
5. Concatenate all head outputs for each token `i` back to a vector of length `D`.
6. Apply `add_bias(matmul(concat, c_proj_w), c_proj_b)` and print JSON.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Interleaving heads (`q[h::H]`) instead of contiguous slices (`q[h*d_k:(h+1)*d_k]`)** — GPT-2
  uses contiguous chunks per head.
- **Forgetting `c_attn_b` or `c_proj_b`** — biases are small but non-zero in every test.
- **Transposing `c_attn_w` or `c_proj_w`** — GPT-2 stores `[in_features, out_features]`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 4
python tester.py 4
```

Use `python tester.py -v 4` if you want the full pytest assertion diff.
