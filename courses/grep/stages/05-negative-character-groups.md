---
order: 5
id: negative-character-groups
title: Negative Character Groups
difficulty: medium
extension: base
estimate: 15
concepts:
  - negation
  - character sets
test: test_05_negative_groups.py
hints:
  - If the character immediately after `[` is `^`, set `negated = True` and parse the remaining
    characters as usual.
  - "Negation applies per character: `[^anb]` matches `'apple'` because `'p'` is not in `{a, n, b}`."
ref_files:
  - app/main.py
check:
  question: Does the pattern `[^abc]` match the single character `"d"` and also require at least one
    character to exist?
  options:
    - Yes — it matches any single character that is not a, b, or c
    - No — it also matches an empty string at EOF
    - No — it only matches uppercase letters
  answer: 0
  explanation: A negated character class still consumes exactly one character; it only inverts
    membership inside the brackets.
---

A caret `^` right after the opening bracket turns a character group into a **negative
character group**. `[^abc]` matches any single character that is **not** `'a'`, `'b'`, or
`'c'`.

## Your task

Support negative character groups such as `[^abc]`, `[^anb]`, and `[^0-9]`.

## What you need to know

Be careful with the meaning of negation:

- `[^anb]` on `"banana"` -> **no match** (every character in `"banana"` is in `{a, n, b}`).
- `[^anb]` on `"apple"` -> **match** (characters `'p'`, `'l'`, `'e'` are not in `{a, n, b}`).

It does **not** mean "the input contains none of `a`, `n`, `b`"; it means "there exists a
character in the input that is not in `{a, n, b}`".

## Step by step

1. In your bracket parser, check if the first character after `[` is `^`.
2. If so, consume it and set `negated = True`.
3. In `char_in_class()`, return `not matched` when `negated` is `True`.

## Try it yourself

```bash
echo -n "cat" | python -m app.main -E '[^abc]'
echo $?   # 0

echo -n "banana" | python -m app.main -E '[^anb]'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Inverting the whole pattern match instead of each character** — `[^abc]` matches `"cat"`
  because `'t'` is not in `{a, b, c}`.
- **Treating `^` inside `[a^b]` as negation** — `^` only negates when it is the very first
  character inside `[...]`.
