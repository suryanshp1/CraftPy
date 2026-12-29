---
order: 31
id: eval-arithmetic-2
title: Arithmetic Operators (2/2)
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - addition
  - subtraction
  - precedence
test: test_31_eval_arithmetic_2.py
hints:
  - Make sure `isinstance(left, float)` is used (remember `bool` is a subclass of `int` in Python).
  - Inspect `tests/test_31_eval_arithmetic_2.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Evaluate binary `+` and `-` on numbers.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Arithmetic Operators (2/2)**.

### What you need to know

This stage focuses on **addition**, **subtraction**, **precedence**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval arithmetic add sub`.

## Step by step

1. Compute `left - right` for `MINUS`.
2. Compute `left + right` for `PLUS` when both operands are numbers.

## Example

Input (`example.lox`):

```lox
1 + 2 * 3 - 4
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
3
```

## Run the tests

```bash
python tester.py --only 31
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 31
python tester.py 31
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
