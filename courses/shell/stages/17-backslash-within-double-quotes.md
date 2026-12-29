---
order: 17
id: backslash-within-double-quotes
title: Backslash within double quotes
difficulty: medium
extension: quoting
estimate: 20
concepts:
  - escaping
  - double-quotes
test: test_17_backslash_within_double_quotes.py
hints:
  - Do NOT strip `\` before letters like `n`, `t`, or `x` inside double quotes.
  - Test `"hello\\world"` -> `hello\world` and `"hello\nworld"` -> `hello\nworld`.
  - |-
    ```python
    elif ch == "\\":
        if i + 1 < n and line[i + 1] in {'"', '\\', '$', '`'}: buf.append(line[i + 1]); i += 2
        else: buf.append('\\'); i += 1
    ```
ref_files:
  - app/main.py
---

Inside double quotes, backslash ONLY escapes a small set of characters: `"`, `\`, `$`, and `` ` `` (plus line continuations).

## Your task

Implement POSIX backslash rules inside double quotes: preserve `\` literally unless followed by `"`, `\`, `$`, or `` ` ``.

## What you need to know

For example, `echo "a\nb"` prints `a\nb` (backslash preserved), while `echo "a\"b"` prints `a"b` and `echo "a\\b"` prints `a\b`.

## Step by step

1. Define `DOUBLE_QUOTE_ESCAPES = {'"', '\\', '$', '`'}`.
2. Inside `in_double`, if `ch == '\\'` and `line[i + 1]` is in `DOUBLE_QUOTE_ESCAPES`, append `line[i + 1]` and advance `i += 2`.
3. Otherwise append literal `'\\'` and advance `i += 1`.

## Try it yourself

```bash
python -m app.main
$ echo "hello\"world"
$ echo "a\nb"
```

## Run the tests

```bash
python tester.py 17
```

## Common mistakes

- **Using `str.split()` instead of a stateful lexer** — whitespace inside quotes and backslash-escaped spaces must stay inside the same argument token.
- **Interpreting backslashes inside single quotes** — single quotes preserve every character literally until the closing `'`.
- **Dropping empty quoted strings** — arguments like `""` or `''` still produce an empty string token in `argv`.
