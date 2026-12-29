---
order: 12
id: alternation
title: Alternation
difficulty: hard
extension: base
estimate: 30
concepts:
  - alternation
  - grouping
  - recursive descent
test: test_12_alternation.py
hints:
  - "Parse alternation above sequence in your grammar: `alt := seq ('|' seq)*`."
  - In the matcher, try each branch with the **same continuation `cont`** so `(a|ab)c` backtracks to
    the second branch when `c` fails after `a`.
ref_files:
  - app/main.py
check:
  question: In `(cat|dog)s`, why must matching continue with the remaining tokens (`s`) after picking
    either branch?
  options:
    - Alternation always matches the entire line
    - So both branches verify the shared suffix following the closing parenthesis
    - Branches are evaluated right-to-left only
  answer: 1
  explanation: Splicing each branch ahead of the remaining pattern lets backtracking succeed when
    branch 1 fails on the suffix.
---

**Alternation** (`|`) lets a pattern match one of several choices, usually grouped inside
parentheses: `(cat|dog)` matches either `"cat"` or `"dog"`.

## Your task

Support parentheses `(...)` and alternation `|` — including nested expressions, quantifiers
after groups like `(cat|dog)s?`, and backtracking across branches like `(a|ab)c` against
`"abc"`.

## What you need to know

Your recursive-descent grammar now has three clean levels:

```text
alt   := seq ('|' seq)*
seq   := (atom quantifier?)*
atom  := '^' | '$' | '.' | '[' class ']' | '(' alt ')' | '\\' escape | literal
```

Assign each `(` a sequential 1-based `group_id` right now — that makes the Backreferences
extension effortless.

When matching `Alt(branches)`:

```python
for branch in node.branches:
    res = match_node(branch, text, pos, caps, cont)
    if res is not None:
        return res
return None
```

Notice we pass `cont` into each branch! If branch 1 matches `"a"` in `(a|ab)c` but `cont`
(`c`) fails at `'b'`, `res` is `None`, so the loop tries branch 2 (`"ab"`), where `c`
succeeds.

## Step by step

1. Add `Alt(branches)` and `Group(group_id, body)` AST nodes.
2. Add `parse_alt()` calling `parse_seq()`, separated by `|`.
3. In `parse_atom()`, handle `(` by incrementing `self.group_count`, calling `parse_alt()`,
   and requiring a closing `)`.
4. Match `Alt` by trying each branch with the same continuation `cont`.

## Try it yourself

```bash
echo -n "I see 42 dogs" | python -m app.main -E '^I see \d+ (cat|dog)s?$'
echo $?   # 0

echo -n "abc" | python -m app.main -E '(a|ab)c'
echo $?   # 0
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Giving `|` higher precedence than concatenation** — `cat|dog` means `(cat)|(dog)`, not
  `ca(t|d)og`.
- **Not backtracking out of the first branch** — `(a|ab)c` fails on `"abc"` if you commit to
  `"a"` before checking `"c"`.
