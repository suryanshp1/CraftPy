---
order: 27
id: print-multiple-matches
title: Print multiple matches
difficulty: medium
extension: multiple-matches
estimate: 15
concepts:
- non-overlapping spans
- scanning
test: test_27_only_matching_multiple.py
hints:
- Loop `pos` through `line`; when a match `(pos, end)` is found, record it and advance `pos = end` (or
  `pos += 1` if `end == pos`).
- Print each matched substring on its own line.
ref_files:
- app/main.py
---

A single line can contain several matches. With `-o`, `grep` prints **every non-overlapping
match** on its own line, left to right.

## Your task

Support multiple matches on one line with `-o`:

```bash
echo "a12 b34 c567" | python -m app.main -o -E '\d+'
# 12
# 34
# 567
```

Non-overlapping means matching `aa` against `"aaaaa"` produces **two** matches (`aa`, `aa`),
not four.

## What you need to know

Write a helper `find_all_matches(ast, line) -> list[tuple[int, int]]`:

```python
spans = []
pos = 0
while pos <= len(line):
    res = match_node(ast, line, pos, {}, lambda p, c: (p, c))
    if res is not None:
        end, _ = res
        spans.append((pos, end))
        pos = end if end > pos else pos + 1
    else:
        pos += 1
return spans
```

Notice the `else pos + 1` branch — that guarantees termination even on zero-width patterns.

## Step by step

1. Implement `find_all_matches(ast, line)`.
2. When `only_matching` is `True`, iterate over every `(start, end)` span and write
   `f"{prefix}{line[start:end]}\n"`.
3. Reuse `find_all_matches` later when highlighting multiple matches on a line!

## Try it yourself

```bash
echo "aaaaa" | python -m app.main -o -E "aa"
# aa
# aa
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Advancing `pos += 1` instead of `pos = end`** — produces overlapping matches (`aa` four
  times on `"aaaaa"`).
- **Infinite loop on zero-width match** — when `end == pos`, always increment `pos += 1`.
