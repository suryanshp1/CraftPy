---
order: 15
id: backslash-outside-quotes
title: Backslash outside quotes
difficulty: medium
extension: quoting
estimate: 20
concepts:
  - escaping
  - backslash
test: test_15_backslash_outside_quotes.py
hints:
  - Consume both the backslash and the following character (`i += 2`).
  - "`echo world\\ \\ \\ \\ \\ \\ script` should preserve all six spaces."
  - |-
    ```python
    elif ch == "\\":
        has_token = True
        if i + 1 < n:
            buf.append(line[i + 1]); i += 2
        else:
            i += 1
    ```
ref_files:
  - app/main.py
---

Outside quotes, a backslash (`\`) removes the special meaning of the very next character — turning spaces, quotes, and backslashes into literal characters.

## Your task

Handle backslash escaping outside quotes: `\x` appends literal `x` and advances by 2.

## What you need to know

Unlike Python string literals, `echo hello\nworld` prints `hellonworld`, NOT a newline! The shell strips the backslash and keeps the literal next character (`n`, space, `'`, `"`, `\`).

## Step by step

1. In unquoted mode, when `ch == "\\"` and `i + 1 < len(line)`, append `line[i + 1]` and set `i += 2`.
2. Set `has_token = True` so even `\ ` creates a token.

## Try it yourself

```bash
python -m app.main
$ echo three\ \ \ spaces
$ echo before\   after
```

## Run the tests

```bash
python tester.py 15
```

## Common mistakes

- **Using `str.split()` instead of a stateful lexer** — whitespace inside quotes and backslash-escaped spaces must stay inside the same argument token.
- **Interpreting backslashes inside single quotes** — single quotes preserve every character literally until the closing `'`.
- **Dropping empty quoted strings** — arguments like `""` or `''` still produce an empty string token in `argv`.
