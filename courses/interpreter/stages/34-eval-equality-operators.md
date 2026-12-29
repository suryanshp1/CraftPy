---
order: 34
id: eval-equality-operators
title: Equality Operators
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - Lox equality
  - type-strict comparison
test: test_34_eval_equality_operators.py
hints:
  - In Python, `False == 0` and `True == 1` evaluate to `True`. Checking `type(a) is type(b)`
    prevents that mismatch.
  - Inspect `tests/test_34_eval_equality_operators.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Evaluate `==` and `!=` using Lox's strict equality rules (no implicit type coercion).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Equality Operators**.

### What you need to know

This stage focuses on **Lox equality**, **type-strict comparison**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval equality`.

## Step by step

1. Write `is_equal(a, b)`: return `True` if both are `None`, `False` if only one is `None`.
2. Return `False` if `type(a) is not type(b)` (prevents Python's `True == 1` bug!).
3. Otherwise return `a == b`.

## Example

Input (`example.lox`):

```lox
"1" == 1
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
false
```

## Run the tests

```bash
python tester.py --only 34
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 34
python tester.py 34
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
