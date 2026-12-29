---
order: 33
id: eval-relational-operators
title: Relational Operators
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - relational evaluation
  - booleans
test: test_33_eval_relational_operators.py
hints:
  - Each operator returns `True` or `False`, stringified as `true` or `false`.
  - Inspect `tests/test_33_eval_relational_operators.py` and run `python -m app.main run
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Evaluate `<`, `<=`, `>`, and `>=` on numbers, returning a boolean.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Relational Operators**.

### What you need to know

This stage focuses on **relational evaluation**, **booleans**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval relational`.

## Step by step

1. Compare `left` and `right` for `LESS`, `LESS_EQUAL`, `GREATER`, and `GREATER_EQUAL`.

## Example

Input (`example.lox`):

```lox
10 < 20
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
true
```

## Run the tests

```bash
python tester.py --only 33
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 33
python tester.py 33
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
