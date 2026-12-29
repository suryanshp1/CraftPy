---
order: 5
id: encode
title: Encode
difficulty: medium
extension: base
estimate: 25
concepts:
  - BPE encoding
  - merge priority order
  - rank lookup
test: test_05_encode.py
hints:
  - Load `merges.json` with `json.load(f)["merges"]`. Each entry `[a, b, new_id]` has a priority
    rank equal to its index in the list (0 is highest priority).
  - Build a dictionary `merge_map[(a, b)] = (rank, new_id)`.
  - While `len(ids) >= 2`, count adjacent pairs currently in `ids`, pick the pair with the smallest
    `rank`, stop if none is in `merge_map`, otherwise merge that pair into `new_id`.
  - |-
    ```python
    while len(ids) >= 2:
        counts = count_pairs(ids)
        best = min(counts, key=lambda p: merge_map[p][0] if p in merge_map else float("inf"))
        if best not in merge_map:
            break
        _rank, new_id = merge_map[best]
        ids = merge_pair(ids, best[0], best[1], new_id)
    ```
ref_files:
  - app/main.py
check:
  question: During `encode()`, why must learned merges be applied in **training rank order** rather
    than left-to-right greedily?
  options:
    - Later merges depend on earlier composite tokens existing first, matching how the vocabulary
      was built
    - Rank order is only needed for emojis
    - Greedy order skips spaces
  answer: 0
  explanation: Always merging the lowest-rank available pair reproduces the exact tokenization
    hierarchy learned during training.
---

Training produces a merge table (`merges.json`). Now you use that table to **encode** new
text that the tokenizer has never seen before.

## Your task

Handle the `encode` subcommand:

```bash
python -m app.main encode <merges.json> <text>
```

Load the `"merges"` list from `<merges.json>`, apply the learned merges to the UTF-8 bytes
of `<text>` in **priority order**, and print the resulting token IDs separated by spaces.

## Why priority order matters

Suppose a merge table says:

```json
{"merges": [[98, 99, 256], [97, 98, 257]], "vocab_size": 258}
```

- Rank `0` (highest priority): `(98, 99) -> 256` (`"bc"`)
- Rank `1` (lower priority): `(97, 98) -> 257` (`"ab"`)

Now encode `"abc"` (`[97, 98, 99]`). Both `(97, 98)` and `(98, 99)` are present! Which one
fires?

The **earliest-learned merge** (lowest rank) always wins: `(98, 99)` merges first, turning
`[97, 98, 99]` into `[97, 256]`. Now `(97, 98)` is no longer adjacent, so encoding finishes
with `97 256`.

This is the exact same rule used by GPT-2's encoder in Stage 8!

## Step by step

1. Load `merges = json.load(f)["merges"]` from `<merges.json>`.
2. Convert `<text>` to `ids = list(text.encode("utf-8"))`.
3. Build `merge_map` mapping `(a, b)` → `(rank, new_id)`.
4. Repeat while `len(ids) >= 2`:
   - Find the adjacent pair currently in `ids` with the **lowest rank** in `merge_map`.
   - If no adjacent pair is in `merge_map`, break.
   - Replace all non-overlapping left-to-right occurrences of that pair with `new_id`.
5. Print the final IDs separated by spaces.

## Try it yourself

```bash
printf "aaabdaaabac" > /tmp/sample.txt
python -m app.main train 259 /tmp/sample.txt > /tmp/merges.json
python -m app.main encode /tmp/merges.json "aaabdaaabac"
# 258 100 258 97 99

python -m app.main encode /tmp/merges.json "ab😀"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Merging by frequency during encoding** — frequency is only used during *training*. During
  *encoding*, always merge by **rank** (the order stored in `merges.json`).
- **Merging in string order instead of rank order** — if `(98, 99)` has rank 0 and `(97, 98)`
  has rank 1, `(98, 99)` must fire first even though `(97, 98)` appears earlier in `"abc"`.
- **Forgetting unseen bytes** — bytes not covered by any merge simply stay as their raw byte
  IDs (`0..255`).
