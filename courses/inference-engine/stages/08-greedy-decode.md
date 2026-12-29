---
order: 8
id: greedy-decode
title: Greedy decode
difficulty: medium
extension: base
estimate: 20
concepts:
- autoregressive decoding
- argmax
- greedy search
- context window
test: test_08_greedy_decode.py
hints:
- Only look at the **last** position's logits (`logits[-1]`) to predict the next token.
- 'In Python, `max(range(len(row)), key=lambda i: row[i])` returns the argmax index and breaks ties by
  picking the smallest token ID.'
- 'Loop `steps` times: run forward pass → pick `next_id` → `ids.append(next_id)`. Return the full `ids`
  list (`prompt + generated`).'
ref_files:
- app/main.py
check:
  question: During autoregressive greedy decoding of a sequence, which position row of the [T, V]
    logits tensor determines the next token?
  options:
    - Only the last row (index T - 1), which summarizes all preceding tokens via causal attention
    - The first row (index 0), because it anchors the prompt
    - The average of every row in the matrix
  answer: 0
  explanation: Row T - 1 predicts token T conditioned on positions 0..T-1; using an earlier row
    ignores the newest generated context.
---

Now your model can actually *generate* tokens! **Autoregressive generation** is a surprisingly
simple loop:

1. Run the model on the current sequence of token IDs.
2. Read the logit vector at the **last** position (`logits[-1]`, shape `[V]`).
3. Pick the token ID with the highest score (`argmax`).
4. Append that token ID to the sequence and repeat.

## Your task

Implement the `greedy` subcommand:

```bash
python -m app.main greedy <model.safetensors> <id1,id2,...> <steps>
```

Print a JSON list containing the **full sequence** (`prompt_ids + generated_ids`, length
`len(prompt) + steps`). When `steps == 0`, return `prompt_ids` unchanged.

## Decoding loop

```
Step 0: [t0, t1, t2]          ──► logits[-1] ──► argmax = t3
Step 1: [t0, t1, t2, t3]      ──► logits[-1] ──► argmax = t4
Step 2: [t0, t1, t2, t3, t4]  ──► logits[-1] ──► argmax = t5
...
Output: [t0, t1, t2, t3, t4, t5, ...]
```

Notice why Stage 3's **causal mask** matters here: every step only needs the prediction at the
newest position, and previous positions' representations never change when new tokens are appended
at the end.

Notice also why this naive loop is **slow** for long outputs: at step `k`, you recompute the
keys and values for all `P + k` previous tokens from scratch! In Stage 10 you will fix that with
a **KV cache**.

## Step by step

1. Load `(metadata, tensors)` from `model.safetensors`.
2. Parse `ids = parse_token_ids(token_ids_arg)` and `steps = int(steps_arg)`.
3. Repeat `steps` times:
   - `logits = gpt2_logits(ids, metadata, tensors)`
   - `next_id = max(range(len(logits[-1])), key=lambda i: logits[-1][i])`
   - `ids.append(next_id)`
4. Print `json.dumps(ids)`.

## Try it yourself

```bash
python -m app.main greedy path/to/gpt2.safetensors 3,7,1 5
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Returning only the newly generated tokens** — return `prompt + generated` (length
  `len(prompt) + steps`).
- **Taking `argmax` of `logits[0]` instead of `logits[-1]`** — `logits[0]` predicts token 1;
  `logits[-1]` predicts the next token after the end of the sequence.
- **Forgetting to handle `steps == 0`** — `range(0)` skips the loop and prints the prompt list.
