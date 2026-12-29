---
order: 4
id: positive-character-groups
title: Positive Character Groups
difficulty: medium
extension: base
estimate: 15
concepts:
- character sets
- ranges
- bracket expressions
test: test_04_positive_groups.py
hints:
- Check `pattern.startswith('[') and pattern.endswith(']')`, then inspect the characters inside `pattern[1:-1]`.
- For character ranges like `a-z` or `0-9`, check `lo <= ch <= hi` instead of expanding everything manually.
ref_files:
- app/main.py
check:
  question: Why is checking only `pattern[i]` insufficient when implementing quantifiers like `+` or `?`?
  options:
  - Quantifiers change character encoding
  - They apply to the preceding atom and may require backtracking to satisfy the rest of the pattern
  - Python strings are immutable
  answer: 1
  explanation: Greedy quantifiers can consume characters needed later in the pattern; trying alternative
    lengths (backtracking) ensures a match isn't missed.
---

Built-in classes like `\d` and `\w` are convenient, but often you want to define your own
set of allowed characters. **Positive character groups** written `[abc]` match any single
character listed inside the brackets.

## Your task

Support positive character groups such as `[abc]` and ranges such as `[a-z]` or `[0-9]`:
match if the input contains at least one character belonging to the group.

## What you need to know

Inside `[...]`:

- Every plain character is added to the set (so `[abc]` matches `'a'`, `'b'`, or `'c'`).
- A hyphen between two characters like `a-z` defines an inclusive range (`lo <= ch <= hi`).
- A leading or trailing `-` (like `[-a]` or `[a-]`) is just a literal hyphen.

## Step by step

1. Parse the content between `[` and `]` into a list of rules (literals, ranges, and later
   escapes like `\d` or `\w`).
2. Write a helper `char_in_class(ch, items, negated)` that returns whether `ch` matches.
3. Use `any(char_in_class(ch, ...) for ch in input_line)` for standalone bracket patterns.

## Try it yourself

```bash
echo -n "apple" | python -m app.main -E '[abc]'
echo $?   # 0

echo -n "dog" | python -m app.main -E '[abc]'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Checking if the entire group string appears in input** — `[abc]` matches ANY single char
  from `{a, b, c}`, not the substring `"abc"`.
- **Forgetting ranges** — `[a-z]` should match `'m'`, not only `'a'`, `'-'`, and `'z'`.
