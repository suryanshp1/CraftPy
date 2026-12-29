---
order: 21
id: match-exactly-n-times
title: Match exactly n times
difficulty: hard
extension: quantifiers
estimate: 20
concepts:
- bounded quantifiers
- parser backtracking
test: test_21_exact_quantifier.py
hints:
- Parse `{n}` into `Repeat(atom, n, n)`.
- If the text after `{` is not a valid quantifier (like `{abc}`), restore `self.pos` and return `None`
  so `{` stays a literal.
ref_files:
- app/main.py
---

Brace quantifiers give you exact control over repetition counts. The simplest form is `{n}`,
which matches the preceding atom **exactly `n` times**.

## Your task

Support `{n}` so `^a{3}$` matches `"aaa"` (not `"aa"` or `"aaaa"`) and `^\d{4}-\d{2}-\d{2}$`
matches `"2026-12-29"`.

## What you need to know

In `parse_quantifier()`, when you see `{`:

1. Save `saved = self.pos`.
2. Consume `{` and read one or more digits as `min_c`.
3. If the next character is `}`, consume it and return `(min_c, min_c)`.
4. Otherwise restore `self.pos = saved` and return `None`.

Remember `n = 0` (`ab{0}c` matching `"ac"`) is valid too!

## Step by step

1. Add `_try_parse_brace_quantifier()` to `Parser`.
2. Handle `{n}` returning `(n, n)`.
3. Verify `match_repeat()` handles `min_c == max_c == 0` correctly (returns `cont(pos, caps)`).

## Try it yourself

```bash
echo -n "2026-12-29" | python -m app.main -E '^\d{4}-\d{2}-\d{2}$'
echo $?   # 0

echo -n "26-12-29" | python -m app.main -E '^\d{4}-\d{2}-\d{2}$'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Only accepting single-digit `n`** — read all consecutive digits (`{10}`, `{12}`).
- **Allowing `{n}` to match more than `n` times** — `^a{3}$` must reject `"aaaa"`.
