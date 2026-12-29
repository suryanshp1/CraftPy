---
order: 13
id: single-quotes
title: Single quotes
difficulty: medium
extension: quoting
estimate: 25
concepts:
  - lexer
  - single-quotes
  - tokenization
test: test_13_single_quotes.py
hints:
  - Use a `has_token` boolean so `echo ''` still emits an empty argument rather than vanishing.
  - Do NOT flush the token when closing `'`; only flush on unquoted whitespace or end of line.
  - |-
    ```python
    if in_single:
        if ch == "'": in_single = False
        else: buf.append(ch)
    ```
ref_files:
  - app/main.py
---

Naive `.split()` breaks as soon as an argument contains spaces. Time to write a real character-by-character **tokenizer** starting with single quotes.

## Your task

Support single-quoted strings `'...'`: preserve all spaces and special characters inside them literally, and concatenate adjacent quoted/unquoted parts (e.g. `'he''llo'` -> `hello`).

## What you need to know

Track an `in_single` boolean while scanning character by character. Inside single quotes, spaces do NOT split tokens and quotes themselves are stripped from the resulting argument text. Two adjacent quoted strings with no space between them merge into a single token.

## Step by step

1. Replace `.split()` with a `tokenize(line)` function.
2. Track `in_single`, a character buffer `buf`, and a `has_token` flag (so empty quotes `''` stay valid).
3. When `in_single` is True, append every character until the closing `'`.

## Try it yourself

```bash
python -m app.main
$ echo 'hello    world'
$ echo 'shell''test'
```

## Run the tests

```bash
python tester.py 13
```

## Common mistakes

- **Using `str.split()` instead of a stateful lexer** — whitespace inside quotes and backslash-escaped spaces must stay inside the same argument token.
- **Interpreting backslashes inside single quotes** — single quotes preserve every character literally until the closing `'`.
- **Dropping empty quoted strings** — arguments like `""` or `''` still produce an empty string token in `argv`.
