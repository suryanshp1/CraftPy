---
order: 36
id: runtime-errors-binary-1
title: "Runtime Errors: Binary Operators (1/2)"
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - runtime type checks
  - mul/div
test: test_36_runtime_errors_binary_1.py
hints:
  - In Python, `"foo" * 3` succeeds! Your explicit type check catches it and matches Lox semantics.
  - Inspect `tests/test_36_runtime_errors_binary_1.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Report runtime errors (exit 70) when `*` or `/` receives non-number operands.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Runtime Errors: Binary Operators (1/2)**.

### What you need to know

This stage focuses on **runtime type checks**, **mul/div**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `runtime error mul div`.

## Step by step

1. Add `_check_number_operands(operator, left, right)` raising `LoxRuntimeError(operator, 'Operands must be numbers.')`.
2. Call it for `STAR` and `SLASH`.

## Example

Input (`example.lox`):

```lox
"foo" * 3
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
Operands must be numbers.
[line 1]
```

## Run the tests

```bash
python tester.py --only 36
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 36
python tester.py 36
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
