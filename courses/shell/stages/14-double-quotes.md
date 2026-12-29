---
order: 14
id: double-quotes
title: Double quotes
difficulty: medium
extension: quoting
estimate: 20
concepts:
  - lexer
  - double-quotes
  - tokenization
test: test_14_double_quotes.py
hints:
  - Track `in_single` and `in_double` independently.
  - A `'` inside double quotes must NOT start single-quote mode.
  - Check `if in_single:` first, then `elif in_double:`, then unquoted rules.
ref_files:
  - app/main.py
---

Double quotes work like single quotes for preserving whitespace, except they still allow certain escapes and variable expansion (which you will add next).

## Your task

Support double-quoted strings `"..."`: preserve spaces and single quotes literally inside double quotes, and concatenate adjacent parts (`"a""b"` -> `ab`).

## What you need to know

Add an `in_double` state parallel to `in_single`. Single quotes inside `"..."` are ordinary characters, and double quotes inside `'...'` are ordinary characters.

## Step by step

1. Add `in_double = False` to your tokenizer.
2. Toggle `in_double` only when not `in_single`.
3. Preserve whitespace and `'` literally while `in_double` is True.

## Try it yourself

```bash
python -m app.main
$ echo "hello    world"
$ echo "it's" 'a "test"'
```

## Run the tests

```bash
python tester.py 14
```

## Common mistakes

- **Using `str.split()` instead of a stateful lexer** — whitespace inside quotes and backslash-escaped spaces must stay inside the same argument token.
- **Interpreting backslashes inside single quotes** — single quotes preserve every character literally until the closing `'`.
- **Dropping empty quoted strings** — arguments like `""` or `''` still produce an empty string token in `argv`.
