---
order: 4
id: learn-merges
title: Learn merges
difficulty: medium
extension: base
estimate: 25
concepts:
- BPE training
- vocabulary size
- JSON serialization
test: test_04_learn_merges.py
hints:
- Start with `ids = list(text.encode("utf-8"))`. Your base vocabulary is the 256 byte values `0..255`,
  so the first new token ID is `256`.
- Loop `vocab_size - 256` times. On each step call `top_pair(ids)`. If it returns `None`, `break` early
  (the corpus has no more pairs to merge).
- Record `[a, b, new_id]` in `merges`, then update `ids = merge_pair(ids, a, b, new_id)`.
- 'Return the actual learned vocab size (`256 + len(merges)`):

  ```python

  print(json.dumps({"merges": merges, "vocab_size": 256 + len(merges)}))

  ```'
ref_files:
- app/main.py
check:
  question: Why must BPE `encode()` apply learned merges in their original training order (lowest merge
    rank first)?
  options:
  - Because Python dicts lose order otherwise
  - Later merges depend on earlier composite tokens already existing in the sequence
  - Higher token IDs sort alphabetically first
  answer: 1
  explanation: Applying merges by lowest merge index (earliest learned) reproduces the exact token hierarchy
    built during training.
---

You now have all three building blocks of Byte-Pair Encoding training:

1. Convert text to UTF-8 byte IDs (`0..255`).
2. Find the most frequent adjacent pair (breaking ties by first appearance).
3. Merge that pair into the next unused token ID (`256`, `257`, `258`, …).

In this stage you loop steps 2 and 3 to **train a tokenizer** on a text file.

## Your task

Handle the `train` subcommand:

```bash
python -m app.main train <vocab_size> <file>
```

Read the UTF-8 file at `<file>`, learn up to `vocab_size - 256` merges, and print a single
JSON object:

```json
{"merges": [[a, b, new_id], ...], "vocab_size": 259}
```

- Validate that `vocab_size >= 256`.
- Assign new token IDs sequentially starting at `256`.
- If fewer than 2 tokens remain before reaching `vocab_size`, **stop early**.
- Set `"vocab_size"` in the output JSON to `256 + len(merges)` (the actual vocabulary size
  learned — equal to the requested `vocab_size` whenever the corpus has enough pairs).

## Tracing an example by hand

Take the classic Wikipedia BPE example: `"aaabdaaabac"` with `vocab_size = 259` (3 merges).

Bytes: `[97, 97, 97, 98, 100, 97, 97, 97, 98, 97, 99]` (`a=97`, `b=98`, `c=99`, `d=100`).

1. Top pair is `(97, 97)` (count 4) → merge into **`256`**:
   `[256, 97, 98, 100, 256, 97, 98, 97, 99]`
2. `(256, 97)` and `(97, 98)` both appear 2 times. By first appearance, `(256, 97)` wins →
   merge into **`257`**:
   `[257, 98, 100, 257, 98, 97, 99]`
3. Top pair is `(257, 98)` (count 2) → merge into **`258`**:
   `[258, 100, 258, 97, 99]`

Output:

```json
{"merges": [[97, 97, 256], [256, 97, 257], [257, 98, 258]], "vocab_size": 259}
```

Notice how the sequence shrank from **11 tokens** down to **5 tokens**!

## Step by step

1. Parse `vocab_size = int(sys.argv[2])` and read `<file>` with `encoding="utf-8"`.
2. Initialize `ids = text_to_bytes(text)` and `merges = []`.
3. Loop `i` from `0` to `vocab_size - 256 - 1`:
   - Find `best = top_pair(ids)`. Break if `None`.
   - Set `new_id = 256 + i`.
   - Merge `ids = merge_pair(ids, best[0], best[1], new_id)`.
   - Append `[best[0], best[1], new_id]` to `merges`.
4. Print `json.dumps({"merges": merges, "vocab_size": 256 + len(merges)})`.

## Try it yourself

```bash
printf "aaabdaaabac" > /tmp/sample.txt
python -m app.main train 259 /tmp/sample.txt
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `vocab_size` as the number of merges** — the first 256 IDs are raw bytes, so you
  learn `vocab_size - 256` merges, not `vocab_size`.
- **Opening the file without `encoding="utf-8"`** — on some systems Python defaults to a
  legacy encoding that fails on emojis or accented letters.
- **Not stopping early on tiny corpora** — if `"ab"` is trained with `vocab_size = 260`, after
  merging `(97, 98) -> 256` only one token remains. Stop cleanly and output `"vocab_size": 257`.
