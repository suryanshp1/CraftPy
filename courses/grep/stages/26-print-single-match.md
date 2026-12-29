---
order: 26
id: print-single-match
title: Print single match
difficulty: medium
extension: multiple-matches
estimate: 15
concepts:
- match spans
- CLI flags
- -o
test: test_26_only_matching_single.py
hints:
- Have your matcher return the ending position `end` (not just `True/False`) so you can slice `line[start:end]`.
- Add `-o` (`only_matching`) to your CLI parser.
ref_files:
- app/main.py
---

The `-o` (`--only-matching`) flag tells `grep` to print **only the matched substring**,
instead of the whole line.

## Your task

Support `-o` for a single match:

```bash
echo "answer is 42 today" | python -m app.main -o -E '\d+'
# 42
```

When nothing matches, print nothing and exit `1`.

## What you need to know

Your CPS matcher already knows the exact end index of every match! Calling:

```python
res = match_node(ast, line, pos, {}, lambda p, c: (p, c))
```

returns `(end, captures)` on success or `None` on failure, giving you the exact slice
`line[pos:end]` with no extra work.

## Step by step

1. Parse `-o` in your CLI flag parser.
2. Return `(start, end)` spans from your matcher instead of booleans.
3. When `only_matching` is `True`, print `line[start:end]` followed by `\n`.

## Try it yourself

```bash
echo "answer is 42 today" | python -m app.main -o -E '\d+'
# 42
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Only accepting `-E` before `-o`** — support both `-o -E pat` and `-E pat -o`.
- **Printing the entire line when `-o` is set** — output only `line[start:end]`.
