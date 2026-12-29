---
order: 10
id: match-zero-or-one-times
title: Match zero or one times
difficulty: hard
extension: base
estimate: 15
concepts:
  - quantifiers
  - optional matching
  - backtracking
test: test_10_question_quantifier.py
hints:
  - With `Repeat(node, min_count, max_count)` already built, `?` is literally `Repeat(atom, 0, 1)`.
  - It tries matching 1 time first; if the continuation fails, it backtracks and matches 0 times.
ref_files:
  - app/main.py
check:
  question: For pattern `colou?r`, which two strings both match?
  options:
    - '"color" and "colour"'
    - '"colr" and "colour"'
    - '"color" and "colouur"'
  answer: 0
  explanation: "`?` makes only the single preceding token (`u`) optional — matching either 0 or 1 occurrence."
---

The `?` quantifier makes the preceding element **optional** — it matches **zero or one
times**. For example, `colou?r` matches both `"color"` and `"colour"`.

## Your task

Support `?` after any atom so patterns like `dogs?`, `colou?r`, and `^ca?t$` work properly
(including rejecting `"caat"` and `"dogss"`).

## What you need to know

Because you designed `Repeat(node, min_count, max_count)` in stage 9, adding `?` takes only
three lines in the parser:

```python
if ch == "?":
    self.advance()
    return (0, 1)
```

No matcher changes are needed!

## Step by step

1. Update `parse_quantifier()` to recognize `?` and return `(0, 1)`.
2. Test both present (`"dogs"`), absent (`"dog"`), and too-many (`"dogss"` with `^dogs?$`).

## Try it yourself

```bash
echo -n "color" | python -m app.main -E 'colou?r'
echo $?   # 0

echo -n "colour" | python -m app.main -E 'colou?r'
echo $?   # 0

echo -n "colouur" | python -m app.main -E 'colou?r'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping the optional branch without backtracking** — if the atom matches once and the
  rest of the pattern fails, `?` must backtrack to zero occurrences.
