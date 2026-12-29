---
order: 29
id: eval-unary-operators
title: "Unary Operators: Negation & Not"
difficulty: medium
extension: evaluating-expressions
estimate: 15
concepts:
  - truthiness
  - unary evaluation
test: test_29_eval_unary_operators.py
hints:
  - In Python `bool(0)` is `False`, whereas in Lox `!0` is `false` and `!""` is `false`!
  - Inspect `tests/test_29_eval_unary_operators.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Evaluate unary `-` (numeric negation) and `!` (logical negation following Lox truthiness).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Unary Operators: Negation & Not**.

### What you need to know

This stage focuses on **truthiness**, **unary evaluation**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval unary`.

## Step by step

1. Implement `is_truthy(v)`: only `None` (`nil`) and `False` are falsey; **everything else** (including `0` and `""`) is truthy.
2. For `!`, return `not is_truthy(right)`.
3. For `-`, negate `right` (`-right`).

## Example

Input (`example.lox`):

```lox
!0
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
python tester.py --only 29
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 29
python tester.py 29
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
