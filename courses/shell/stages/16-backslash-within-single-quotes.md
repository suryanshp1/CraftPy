---
order: 16
id: backslash-within-single-quotes
title: Backslash within single quotes
difficulty: medium
extension: quoting
estimate: 10
concepts:
  - escaping
  - single-quotes
test: test_16_backslash_within_single_quotes.py
hints:
  - Inside `if in_single:`, literally only `'` has special meaning.
  - If `echo 'a\nb'` prints `anb`, your backslash handler is running before the `in_single` check.
ref_files:
  - app/main.py
---

Single quotes are the strongest quoting mechanism in POSIX shells: **nothing** is special inside `'...'` — not even a backslash.

## Your task

Verify that backslashes inside single quotes are kept strictly literal (e.g. `echo 'a\nb'` prints `a\nb`).

## What you need to know

Because your `in_single` branch runs first and appends every character except `'`, backslashes inside single quotes naturally stay literal. Double-check that you do not run any escape logic inside `in_single`.

## Step by step

1. Confirm your `in_single` branch treats `\` like any ordinary character.
2. Test `echo 'shell\\\nscript'` and `echo 'hello\"world'`.

## Try it yourself

```bash
python -m app.main
$ echo 'shell\nscript'
$ echo 'example\"test'
```

## Run the tests

```bash
python tester.py 16
```

## Common mistakes

- **Using `str.split()` instead of a stateful lexer** — whitespace inside quotes and backslash-escaped spaces must stay inside the same argument token.
- **Interpreting backslashes inside single quotes** — single quotes preserve every character literally until the closing `'`.
- **Dropping empty quoted strings** — arguments like `""` or `''` still produce an empty string token in `argv`.
