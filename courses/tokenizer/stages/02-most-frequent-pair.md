---
order: 2
id: most-frequent-pair
title: Most frequent pair
difficulty: easy
extension: base
estimate: 20
concepts:
  - adjacent pairs
  - frequency counting
  - tie-breaking
  - stdin
test: test_02_most_frequent_pair.py
hints:
  - Loop over adjacent elements with `zip(ids, ids[1:])` and increment `counts[(a, b)]` in a Python
    `dict`.
  - "Because Python dictionaries preserve insertion order, `max(counts.items(), key=lambda item:
    item[1])` automatically breaks ties by first appearance."
  - "Check `len(sys.argv) > 2`: if IDs are passed on the command line, parse them from
    `sys.argv[2:]`; otherwise read from `sys.stdin.read()` and support both space-separated integers
    and a JSON list like `[1, 2, 1, 2]`."
  - |-
    ```python
    def count_pairs(ids):
        counts = {}
        for a, b in zip(ids, ids[1:]):
            pair = (a, b)
            counts[pair] = counts.get(pair, 0) + 1
        return counts
    ```
ref_files:
  - app/main.py
check:
  question: When two adjacent byte pairs tie for the highest frequency during BPE training, why do we
    need a deterministic tie-break rule?
  options:
    - To make training reproducible so every implementation learns the exact same merge table
    - Ties crash Python dicts
    - To avoid merging ASCII characters
  answer: 0
  explanation: Deterministic tie-breaking (e.g., lexicographically smallest pair) guarantees identical
    token IDs across runs.
---

Byte-Pair Encoding (BPE) works by repeatedly finding the **most frequent adjacent pair** of
tokens and replacing it with a single new token ID. In this stage you build the pair counter.

## Your task

Handle the `top-pair` subcommand:

```bash
python -m app.main top-pair <ids...>
```

If no IDs are passed as CLI arguments, read them from `stdin`. Accept **either**:

- whitespace-separated integers (e.g. `10 20 20 20 30`), or
- a JSON array of integers (e.g. `[97, 98, 97, 98, 97, 98]`).

Print the winning pair and its count as three space-separated integers:

```text
<a_id> <b_id> <count>
```

If fewer than 2 IDs are given (so no adjacent pair exists), print nothing and exit with
status `0`.

## Tie-breaking rule

When two pairs have the exact same maximum count, **pick the pair that appeared first** in
the input sequence.

For example, in `5 6 7 8 7 8 5 6`:

- `(5, 6)` appears **2** times (first seen at index 0).
- `(7, 8)` appears **2** times (first seen at index 2).
- Both are tied at 2, so `(5, 6)` wins → output `5 6 2`.

In Python 3.7+, `dict` preserves insertion order. If you count from left to right and call:

```python
best_pair, best_count = max(counts.items(), key=lambda item: item[1])
```

`max()` returns the **first** item that achieves the maximum value — giving you
deterministic first-appearance tie-breaking for free.

## Note on overlapping pairs

Count *every* adjacent position `(ids[i], ids[i + 1])`. In `10 20 20 20 30`, the adjacent
pairs are `(10, 20)`, `(20, 20)`, `(20, 20)`, and `(20, 30)` — so `(20, 20)` has count `2`.
(In the next stage, when we *merge*, replacements are non-overlapping.)

## Step by step

1. Write a helper `parse_ids(raw: str) -> list[int]` that handles empty strings, JSON arrays
   starting with `[`, and whitespace-separated integers.
2. Write `count_pairs(ids: list[int]) -> dict[tuple[int, int], int]`.
3. Write `top_pair(ids: list[int]) -> tuple[int, int, int] | None`.
4. Wire up the `top-pair` command in `main()`.

## Try it yourself

```bash
python -m app.main top-pair 1 2 1 2 3
# 1 2 2

echo "10 20 20 20 30" | python -m app.main top-pair
# 20 20 2

echo '[97, 98, 97, 98, 97, 98]' | python -m app.main top-pair
# 97 98 3
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Crashing on 0 or 1 tokens** — `max()` raises `ValueError` on an empty dict. Return `None`
  and print nothing when `counts` is empty.
- **Breaking ties by numeric value instead of first appearance** — don't sort keys before
  calling `max()`. Keep insertion order from scanning left to right.
- **Forgetting to skip `print` when there's no pair** — printing `None` will fail the test.
