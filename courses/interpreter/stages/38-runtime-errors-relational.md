---
order: 38
id: runtime-errors-relational
title: "Runtime Errors: Relational Operators"
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - runtime type checks
  - relational operators
test: test_38_runtime_errors_relational.py
hints:
  - Unlike Python, Lox does NOT allow comparing strings with `<` or `>`.
  - Inspect `tests/test_38_runtime_errors_relational.py` and run `python -m app.main run
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Report runtime errors (exit 70) when `<`, `<=`, `>`, or `>=` receives non-number operands.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Runtime Errors: Relational Operators**.

### What you need to know

This stage focuses on **runtime type checks**, **relational operators**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `runtime error relational`.

## Step by step

1. Call `_check_number_operands()` for `LESS`, `LESS_EQUAL`, `GREATER`, and `GREATER_EQUAL`.

## Example

Input (`example.lox`):

```lox
"a" < "b"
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
python tester.py --only 38
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 38
python tester.py 38
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
