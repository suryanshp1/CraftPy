---
order: 3
id: merge-pair
title: Merge a pair
difficulty: easy
extension: base
estimate: 20
concepts:
  - BPE merge
  - non-overlapping replacement
  - two-pointer scan
test: test_03_merge_pair.py
hints:
  - Use a `while i < len(ids):` loop instead of `for` so you can advance by `i += 2` after a match
    and `i += 1` otherwise.
  - Check `i + 1 < len(ids)` before reading `ids[i + 1]` so you never hit an `IndexError` on the
    last token.
  - |-
    ```python
    def merge_pair(ids, a_id, b_id, new_id):
        out = []
        i = 0
        while i < len(ids):
            if i + 1 < len(ids) and ids[i] == a_id and ids[i + 1] == b_id:
                out.append(new_id)
                i += 2
            else:
                out.append(ids[i])
                i += 1
        return out
    ```
ref_files:
  - app/main.py
check:
  question: For the sequence `[1, 1, 1]` and merge rule `(1, 1) -> 256`, what is the result after a
    single left-to-right pass?
  options:
    - "`[256, 256]`"
    - "`[256, 1]`"
    - "`[1, 256]`"
  answer: 1
  explanation: Non-overlapping left-to-right replacement merges indices 0–1 into `256` and advances by
    2, leaving trailing `1`.
---

Now that you can *find* the most frequent pair, the next step is to **replace** every
occurrence of that pair with a brand-new token ID. This is the core rewrite rule of
Byte-Pair Encoding.

## Your task

Handle the `merge` subcommand:

```bash
python -m app.main merge <a_id> <b_id> <new_id>
```

Read a list of integer token IDs from `stdin` (reuse your `parse_ids` helper so both
space-separated ints and JSON arrays work). Replace every non-overlapping left-to-right
occurrence of `(a_id, b_id)` with `new_id`, and print the updated IDs separated by spaces.

## Why left-to-right non-overlapping matters

Consider the input `1 1 1` with merge rule `(1, 1) -> 99`:

- At `i = 0`: `ids[0]` and `ids[1]` are both `1` → emit `99` and **skip ahead by 2** to
  `i = 2`.
- At `i = 2`: only one `1` remains → emit `1` and advance to `i = 3`.
- Result: `99 1` (NOT `99 99`, and NOT `1 99`).

And for `1 1 1 1` with `(1, 1) -> 99`:

- Match at `i = 0..1` → emit `99`, jump to `i = 2`.
- Match at `i = 2..3` → emit `99`, jump to `i = 4`.
- Result: `99 99`.

## Step by step

1. Write `merge_pair(ids: list[int], a_id: int, b_id: int, new_id: int) -> list[int]`.
2. In `main()`, handle `cmd == "merge"`: parse `a_id`, `b_id`, `new_id` from `sys.argv[2:5]`.
3. Read and parse IDs from `sys.stdin.read()`.
4. Print the merged list joined with single spaces.

## Try it yourself

```bash
echo "1 2 3 1 2" | python -m app.main merge 1 2 99
# 99 3 99

echo "1 1 1" | python -m app.main merge 1 1 99
# 99 1

echo "1 1 1 1" | python -m app.main merge 1 1 99
# 99 99
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Advancing by `i += 1` after a match** — that causes `1 1 1` to turn into `99 99`,
  double-consuming the middle `1`. Always advance by `2` after a match.
- **Modifying `ids` in place while looping** — building a fresh `out` list is simpler,
  safer, and faster (`O(n)` instead of `O(n²)` from `list.pop()`).
