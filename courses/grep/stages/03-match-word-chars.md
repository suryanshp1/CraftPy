---
order: 3
id: match-word-chars
title: Match word characters
difficulty: very_easy
extension: base
estimate: 10
concepts:
  - character classes
  - identifiers
test: test_03_word_chars.py
hints:
  - A word character is an ASCII letter (`a`–`z`, `A`–`Z`), digit (`0`–`9`), or underscore (`_`).
  - Write a tiny helper `is_word(ch)` — you will reuse it when you combine classes in stage 6.
ref_files:
  - app/main.py
check:
  question: Which character below is matched by `\w`?
  options:
    - Hyphen (`-`)
    - Underscore (`_`)
    - Space (` `)
  answer: 1
  explanation: "`\\w` matches ASCII letters, digits, and underscore (`[a-zA-Z0-9_]`), not hyphens or spaces."
---

The `\w` class matches any **word character**: uppercase or lowercase ASCII letters, digits,
and the underscore `_`.

## Your task

Support `pattern == r"\w"`: exit `0` if the input contains at least one alphanumeric
character or `_`, and `1` otherwise.

## What you need to know

A clean helper makes the rest of the course much easier to maintain:

```python
def is_word(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9") or ch == "_"
```

Punctuation like `$`, `!`, `?`, `-`, and whitespace are **not** word characters.

## Step by step

1. Add `is_word(ch)` (and `is_digit(ch)` if you haven't already).
2. Handle `pattern == r"\w"` in `match_pattern()`.
3. Verify both stages 1–3 still pass.

## Try it yourself

```bash
echo -n "alpha-num3ric" | python -m app.main -E '\w'
echo $?   # 0

echo -n "$!?" | python -m app.main -E '\w'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting underscore `_`** — `_` counts as a word character in regexes.
- **Using `str.isalpha()`** — that misses digits and `_`.
