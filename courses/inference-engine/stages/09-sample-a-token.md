---
order: 9
id: sample-a-token
title: Sample a token
difficulty: medium
extension: base
estimate: 30
concepts:
- temperature scaling
- top-k filtering
- inverse-CDF sampling
- reproducibility
test: test_09_sample_token.py
hints:
- If `temp <= 0`, fall back to greedy `argmax` instead of dividing by zero.
- For `0 < top_k < V`, sort indices by `(-scaled[i], i)` and take the first `top_k` — then compute softmax
  strictly over those `top_k` logits.
- "Deterministic inverse-CDF draw with `rng = random.Random(seed)`:\n```python\nu = rng.random()\ncdf\
  \ = 0.0\nchosen = indices[-1]\nfor idx, p in zip(indices, probs):\n    cdf += p\n    if u <= cdf:\n\
  \        chosen = idx\n        break\n```"
ref_files:
- app/main.py
check:
  question: What happens as temperature approaches 0 (without dividing by 0), and why do we apply
    top-k filtering before inverse-CDF sampling?
  options:
    - The probability mass sharpens onto the highest-logit token (approaching greedy), and top-k
      cuts off the noisy low-probability tail
    - Temperature 0 makes every token equally likely
    - Top-k increases the probability of random invalid tokens
  answer: 0
  explanation: Dividing logits by a smaller T amplifies gaps before softmax; filtering to top-k
    prevents rare tail tokens from derailing generation.
---

Greedy decoding is deterministic, but it often gets stuck in boring, repetitive loops (`"I don't
know. I don't know. I don't know."`). Real chatbots sample from the model's probability
distribution using **temperature** and **top-k** filtering.

## Your task

Implement the `sample` subcommand:

```bash
python -m app.main sample <model.safetensors> <id1,id2,...> <steps> --temp <t> --top-k <k> --seed <s>
```

Defaults: `--temp 1.0`, `--top-k 0` (disabled), `--seed 0`. Print the JSON list of the full token
sequence (`prompt_ids + generated_ids`).

## Sampling pipeline

```
last_logits [V]
      │
      ├──► if temp <= 0: return argmax(last_logits)
      │
      ▼
divide by temp: scaled = [v / temp for v in last_logits]
      │
      ▼
top-k filter: if 0 < top_k < V, keep top_k indices sorted by (-scaled[i], i)
      │       else keep [0, 1, ..., V-1]
      ▼
numerically stable softmax over the kept logits ──► probs
      │
      ▼
inverse-CDF draw: u = rng.random()  (using ONE random.Random(seed) for the whole loop)
      │
      ▼
return first idx where cumulative sum >= u  (fallback: indices[-1])
```

## Intuition

- **Temperature (`temp`)**:
  - `temp < 1.0` sharpens the distribution — high-probability tokens dominate.
  - `temp == 1.0` leaves the model's raw probabilities untouched.
  - `temp > 1.0` flattens the distribution — rarer, more "creative" tokens get picked more often.
  - `temp == 0.0` collapses to greedy `argmax`.
- **Top-k**: cuts off the long tail of near-zero-probability junk tokens before re-normalizing
  with softmax.
- **Seeded `random.Random(seed)`**: makes stochastic sampling 100% reproducible across runs and
  matches the tester's exact reference draw.

## Step by step

1. Add `--temp` (`float`), `--top-k` (`int`), and `--seed` (`int`) options to your `sample`
   subparser.
2. Create `rng = random.Random(seed)` **once** before the `for _ in range(steps):` loop.
3. At each step, compute `last_logits = gpt2_logits(ids, metadata, tensors)[-1]`.
4. Scale by `1 / temp`, apply top-k selection with tie-breaking `(-scaled[i], i)`, apply stable
   `softmax`, and draw the next token using the inverse-CDF snippet above.
5. Append the chosen ID and print `json.dumps(ids)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Creating `random.Random(seed)` inside the loop** — every step would draw the exact same `u`!
  Create it once before the loop.
- **Applying softmax before top-k without re-normalizing** — probabilities after dropping tokens
  must still sum to `1.0`.
- **Sorting ties inconsistently** — use `key=lambda i: (-scaled[i], i)` so ties break by smaller
  token ID.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 9
python tester.py 9
```

Use `python tester.py -v 9` if you want the full pytest assertion diff.
