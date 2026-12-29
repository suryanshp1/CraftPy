---
order: 11
id: wildcard
title: Wildcard
difficulty: medium
extension: base
estimate: 10
concepts:
  - wildcard
  - metacharacters
test: test_11_wildcard.py
hints:
  - Represent `.` (outside `[...]`) as a `Wildcard()` node that matches any single character except
    `\n`.
  - Combined with `+`, `.+` matches any non-empty run of characters and backtracks naturally.
ref_files:
  - app/main.py
check:
  question: What does a wildcard `.` match in standard single-line grep mode?
  options:
    - Only literal period characters
    - Any single character (on that line)
    - Zero or more characters
  answer: 1
  explanation: Unescaped `.` consumes exactly one character; matching a literal dot requires escaping
    it as `\.` .
---

The dot `.` is the **wildcard** metacharacter: it matches any single character except a
newline `\n`.

## Your task

Support `.` so `d.g` matches `"dog"`, `"d9g"`, and `"d_g"`, and `g.+gol` matches `"goøö0Ogol"`.

## What you need to know

Inside a character class `[.]`, a dot is just a literal period — your bracket parser already
handles that! Outside brackets, `.` becomes `Wildcard()` and matches when
`pos < len(text) and text[pos] != "\n"`.

## Step by step

1. In `parse_atom()`, return `Wildcard()` when `ch == "."`.
2. In `match_node()`, consume one character if `pos < len(text) and text[pos] != "\n"`.

## Try it yourself

```bash
echo -n "dog" | python -m app.main -E 'd.g'
echo $?   # 0

echo -n "dg" | python -m app.main -E 'd.g'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Matching past end-of-string** — `.` requires a character to exist (`pos < len(text)`).
- **Allowing `.` to match `\n`** — reject newlines explicitly.
