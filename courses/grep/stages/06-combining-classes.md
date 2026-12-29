---
order: 6
id: combining-classes
title: Combining Character Classes
difficulty: medium
extension: base
estimate: 25
concepts:
  - tokenization
  - sequential matching
test: test_06_combining_classes.py
hints:
  - Convert the pattern into a list of tokens/AST nodes (literal, digit, word, char class) instead
    of `if/elif` on the whole pattern.
  - Write `match_here(tokens, text, pos)` to check whether `tokens` match starting exactly at `pos`,
    then try every starting `pos` from `0` to `len(text)`.
ref_files:
  - app/main.py
check:
  question: When matching a sequence of tokens starting at index `i`, why is tokenizing the pattern
    first better than raw string slicing?
  options:
    - Raw slicing crashes on ASCII letters
    - Tokens like `\d` (2 chars) and `[abc]` (5 chars) represent one pattern unit that matches 1
      input char
    - Python regexes cannot use loops
  answer: 1
  explanation: Separating pattern parsing from matching keeps quantifiers, anchors, and character
    classes clean and composable.
---

Up to now each pattern was a single matcher. Real patterns combine them in sequence, like
`\d apple` or `\d \w\w\ws`.

## Your task

Support arbitrary sequences combining literals, `\d`, `\w`, `[...]`, and `[^...]`.

## What you need to know

This is the moment to refactor from ad-hoc `if/elif` checks into a real two-step pipeline:

1. **Parse** the pattern string into a sequence of AST nodes (`Literal`, `Digit`, `Word`,
   `CharClass`).
2. **Match** that sequence against `text` starting at position `0`, then `1`, then `2`, and
   so on until a match succeeds or you run out of positions.

This exact structure will let you drop in anchors, quantifiers, wildcards, alternation, and
backreferences cleanly over the next stages.

## Step by step

1. Write a `Parser` class with `pos`, `peek()`, and `advance()`.
2. Parse `\d`, `\w`, `[...]`, `[^...]`, and literals into AST nodes.
3. Write `match_here(nodes, text, pos)` recursively and call it for each starting index in
   `range(len(text) + 1)`.

## Try it yourself

```bash
echo -n "sally has 3 apples" | python -m app.main -E '\d apple'
echo $?   # 0

echo -n "1 dog" | python -m app.main -E '\d \w\w\ws'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping ahead blindly when a partial match fails** — if matching fails at index `pos`,
  retry from `pos + 1`, not where the partial match stopped.
- **Advancing past `len(text)`** — always check `pos < len(text)` before reading `text[pos]`.
