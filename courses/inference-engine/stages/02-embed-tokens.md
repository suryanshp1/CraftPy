---
order: 2
id: embed-tokens
title: Embed tokens
difficulty: easy
extension: base
estimate: 25
concepts:
- embeddings
- positional encoding
- F32 unpacking
- reshaping
test: test_02_embed_tokens.py
hints:
- To load an F32 tensor, seek to `8 + header_len + begin`, read `end - begin` bytes, and unpack with `struct.unpack(f'<{num_elems}f',
  raw)`.
- Token embeddings (`wte.weight`) have shape `[V, D]`; position embeddings (`wpe.weight`) have shape `[n_positions,
  D]`.
- 'For each position `pos` and token ID `tid`:

  ```python

  row = [wte[tid][d] + wpe[pos][d] for d in range(len(wte[tid]))]

  ```'
ref_files:
- app/main.py
check:
  question: Why do transformer embeddings add wte[token_id] and wpe[position] instead of concatenating them?
  options:
    - Addition preserves the fixed hidden dimension D while injecting both token identity and
      position into the residual stream
    - Concatenation is mathematically impossible on float32 arrays
    - Positional embeddings are always zero in GPT-2
  answer: 0
  explanation: Adding token and position vectors keeps every layer at width D and lets attention learn
    relative/absolute position interactions in the same vector space.
---

Language models operate on continuous vectors, not integer token IDs. In GPT-2, every input token
gets two vectors added together:

1. Its **token embedding** from `wte.weight` (what the token *is*).
2. Its **learned positional embedding** from `wpe.weight` (where the token *sits* in the prompt).

Without `wpe.weight`, self-attention would be permutation-equivariant — it could not tell
`"cat chased dog"` apart from `"dog chased cat"`.

## Your task

Implement the `embed` subcommand:

```bash
python -m app.main embed <model.safetensors> <id1,id2,...>
```

Load `wte.weight` and `wpe.weight` from the `.safetensors` file (unpacking raw little-endian
`F32` floats and reshaping them according to `shape`), sum the token and position embeddings for
each position, and print the resulting `[T, D]` 2D list of floats as JSON.

## Tensor shapes

```
token_ids: [t_0, t_1, ..., t_{T-1}]   (length T)

wte.weight  [V, D]           wpe.weight  [n_positions, D]
  row t_0  ──┐                 row 0    ──┐
  row t_1  ──┼──►  elementwise (+)  ──►  X  [T, D]
  ...        │                 ...        │
  row t_{T-1}┘                 row T-1  ──┘
```

Every output row `i` is:

$$X[i, d] = \text{wte}[\text{token\_ids}[i], d] + \text{wpe}[i, d]$$

## Loading F32 tensor buffers

Write a reusable `load_safetensors(path)` helper — you will reuse it in Stages 7–11:

1. Reuse your header parser to get `(metadata, header, data_start)` where `data_start = 8 + header_len`.
2. For each tensor with `dtype == "F32"`:
   - Check `0 <= begin <= end <= file_size - data_start`.
   - Compute `num_elems` as the product of `shape` and verify `end - begin == num_elems * 4`.
   - Seek to `data_start + begin`, read `end - begin` bytes.
   - Unpack with `struct.unpack(f"<{num_elems}f", raw)`.
   - Reshape recursively into nested Python lists matching `shape`.

## Step by step

1. Parse `token_ids` by splitting the comma-separated argument on `","`.
2. Load `wte.weight` and `wpe.weight` from `model.safetensors`.
3. Validate that each `tid` is in `[0, len(wte))` and `len(token_ids) <= len(wpe)`.
4. Compute `X[pos] = wte[tid] + wpe[pos]` elementwise.
5. Print `json.dumps(X)`.

## Try it yourself

```bash
python -m app.main embed path/to/gpt2.safetensors 3,0,15,3
```

Notice that row `0` and row `3` are different even though both are token ID `3`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `data_offsets[0]` directly with `f.seek()`** — offsets are relative to `8 + header_len`.
- **Adding `wpe[tid]` instead of `wpe[pos]`** — position embeddings are indexed by sequence
  position `0, 1, ..., T-1`, not by token ID.
- **Forgetting float32 rounding expectations** — read the values directly from the `.safetensors`
  file as `<f`; never modify them before adding.
