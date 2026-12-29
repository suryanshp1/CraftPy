---
order: 7
id: start-of-string-anchor
title: Start of string anchor
difficulty: medium
extension: base
estimate: 15
concepts:
  - anchors
  - zero-width assertions
test: test_07_start_anchor.py
hints:
  - Represent `^` as an AST node (`AnchorStart`) that consumes 0 characters and succeeds only when
    `pos == 0`.
  - If you handle `^` as a node inside `match_here`, it works automatically both at the start of the
    pattern and inside groups or alternations.
ref_files:
  - app/main.py
check:
  question: How does `^dog` change the search loop compared to unanchored `dog`?
  options:
    - It only attempts matching at index `0` instead of trying every starting offset
    - It reverses the input string first
    - It matches only if the line ends with `dog`
  answer: 0
  explanation: The `^` anchor pins the match start to offset 0, removing the outer scan across later positions.
---

Anchors match a **position**, not a character. The start-of-line anchor `^` matches only at
index `0` (the very beginning of the line).

## Your task

Support `^` so patterns like `^log` match `"log"` and `"logs"` but do **not** match `"slog"`
or `"catalog"`.

## What you need to know

A **zero-width assertion** checks a condition without advancing `pos`:

- `AnchorStart`: succeeds if `pos == 0`, leaves `pos` unchanged, and continues matching the
  rest of the pattern.
- If `pos > 0`, it fails immediately.

## Step by step

1. Parse `^` (outside `[...]`) into an `AnchorStart()` node.
2. In your matcher, handle `AnchorStart` by checking `pos == 0` and calling the continuation
   with the same `pos`.

## Try it yourself

```bash
echo -n "logs" | python -m app.main -E '^log'
echo $?   # 0

echo -n "slog" | python -m app.main -E '^log'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Confusing `^` at the start of a pattern with `[^...]`** — inside brackets `^` means
  negation; outside brackets it means start of line.
- **Advancing `pos` by 1 when matching `^`** — anchors consume zero characters.
