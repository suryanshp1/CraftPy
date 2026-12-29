---
order: 2
id: match-digits
title: Match digits
difficulty: very_easy
extension: base
estimate: 10
concepts:
  - character classes
  - escape sequences
test: test_02_digits.py
hints:
  - 'In Python string literals passed on the command line, `\d` is a two-character string: `pattern
    == r"\d"`.'
  - Check ASCII digits with `any('0' <= ch <= '9' for ch in input_line)` or `any(ch.isdigit() for ch
    in input_line)`.
ref_files:
  - app/main.py
check:
  question: In basic ASCII regex semantics, what does `\d` match?
  options:
    - Any digit 0–9
    - Any letter or digit
    - Only whitespace characters
  answer: 0
  explanation: In ASCII mode `\d` matches characters in `"0123456789"` (`ch.isdigit()` in Python also
    matches Unicode superscripts like `²`).
---

Matching one fixed letter only gets you so far. Character classes let a single token stand
for a whole set of characters. The first class you support is `\d`, which matches any decimal
digit from `0` to `9`.

## Your task

Extend `match_pattern()` so that `pattern == r"\d"` matches any input containing at least one
ASCII digit (`0`–`9`), exiting `0` on match and `1` otherwise.

## What you need to know

When someone runs `python -m app.main -E '\d'`, `sys.argv[2]` contains two characters: a
backslash `\` followed by the letter `d`. In Python write that as a raw string `r"\d"` so the
backslash is treated literally.

Checking `'0' <= ch <= '9'` matches standard ASCII digits (and avoids matching Unicode
superscripts like `²` that `str.isdigit()` accepts).

## Step by step

1. Check `if pattern == r"\d":` in `match_pattern()`.
2. Return `True` if any character in `input_line` is between `'0'` and `'9'`.
3. Keep single-character literal matching working.

## Try it yourself

```bash
echo -n "abc123" | python -m app.main -E '\d'
echo $?   # 0

echo -n "apple" | python -m app.main -E '\d'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting the raw string prefix `r`** — `"\d"` triggers a `SyntaxWarning` in modern Python.
- **Matching `"d"` instead of digits** — `\d` is a two-character token, not the literal letter `d`.
