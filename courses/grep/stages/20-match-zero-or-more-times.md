---
order: 20
id: match-zero-or-more-times
title: Match zero or more times
difficulty: hard
extension: quantifiers
estimate: 15
concepts:
- quantifiers
- Kleene star
- backtracking
test: test_20_star_quantifier.py
hints:
- With `Repeat(node, min_count, max_count)`, `*` is simply `Repeat(atom, 0, None)`.
- Make sure your zero-width loop guard prevents infinite recursion on patterns like `(a*)*`.
ref_files:
- app/main.py
---

The Kleene star `*` matches the preceding element **zero or more times**. It is one of the
classic building blocks of regular expressions.

## Your task

Support `*` after any atom so `^ca*t$` matches `"ct"`, `"cat"`, and `"caaaat"`, and `a*a`
backtracks cleanly on `"aaa"`.

## What you need to know

In `parse_quantifier()`, add:

```python
if ch == "*":
    self.advance()
    return (0, None)
```

Because `match_repeat()` already handles `min_count=0` and `max_count=None`, you get full
greedy matching and backtracking for free.

## Step by step

1. Add the `*` branch returning `(0, None)` in `parse_quantifier()`.
2. Double-check your empty-input handling (`^\d*$` should match `""`).

## Try it yourself

```bash
echo -n "ct" | python -m app.main -E '^ca*t$'
echo $?   # 0

echo -n "caaaat" | python -m app.main -E '^ca*t$'
echo $?   # 0
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping empty line `""` when matching `^\d*$`** — make sure `splitlines()` vs empty
  input behaves consistently (note: in `grep`, `echo ""` sends `"\n"` so `splitlines()` yields `[""]`).
