---
order: 22
id: match-at-least-n-times
title: Match at least n times
difficulty: hard
extension: quantifiers
estimate: 15
concepts:
- bounded quantifiers
- backtracking
test: test_22_at_least_quantifier.py
hints:
- Parse `{n,}` into `(n, None)` — the exact same representation as `+` except `min_count` is `n` instead
  of `1`.
- Greedy backtracking ensures `a{2,}a` matches `"aaa"`.
ref_files:
- app/main.py
---

Adding a trailing comma inside braces gives `{n,}`: match the preceding element **at least
`n` times** (with no upper limit).

## Your task

Support `{n,}` so `^a{3,}$` matches `"aaa"` and `"aaaaa"` while rejecting `"aa"`, and
`a{2,}a` matches `"aaa"`.

## What you need to know

Inside `_try_parse_brace_quantifier()`, after reading `min_c`:

```python
if ch == ",":
    self.advance()
    if self.peek() == "}":
        self.advance()
        return (min_c, None)
```

`match_repeat()` already supports any `min_count` with `max_count=None`!

## Step by step

1. Extend `_try_parse_brace_quantifier()` to recognize `{n,}` and return `(min_c, None)`.
2. Test boundary counts `n - 1`, `n`, and `n + 2`, plus backtracking (`a{2,}a` vs `"aaa"`).

## Try it yourself

```bash
echo -n "aaaaa" | python -m app.main -E '^a{3,}$'
echo $?   # 0

echo -n "aa" | python -m app.main -E '^a{3,}$'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to backtrack below the greedy max** — `a{2,}a` fails on `"aaa"` if you don't
  give back one `'a'`.
