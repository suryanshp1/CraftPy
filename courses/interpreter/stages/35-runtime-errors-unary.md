---
order: 35
id: runtime-errors-unary
title: "Runtime Errors: Unary Operators"
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - runtime errors
  - exit code 70
test: test_35_runtime_errors_unary.py
hints:
  - "Remember: unary `!` accepts ANY value (it uses truthiness), so only `-` errors on non-numbers."
  - Inspect `tests/test_35_runtime_errors_unary.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Raise a runtime error (exit code **70**) when unary `-` is applied to a non-number.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Runtime Errors: Unary Operators**.

### What you need to know

This stage focuses on **runtime errors**, **exit code 70**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `runtime error unary`.

## Step by step

1. Create a `LoxRuntimeError(token, message)` exception.
2. Before negating in unary `-`, check that the operand is a `float` (number); if not, raise `LoxRuntimeError(op, 'Operand must be a number.')`.
3. Catch `LoxRuntimeError` in `main()`, print `f'{err.message}\n[line {err.token.line}]'` to `stderr`, and exit 70.

## Example

Input (`example.lox`):

```lox
-"hello"
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
Operand must be a number.
[line 1]
```

## Run the tests

```bash
python tester.py --only 35
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 35
python tester.py 35
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
