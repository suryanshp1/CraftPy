---
order: 37
id: runtime-errors-binary-2
title: "Runtime Errors: Binary Operators (2/2)"
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - runtime type checks
  - add/sub
test: test_37_runtime_errors_binary_2.py
hints:
  - Watch out for `true + 1` — `bool` must NOT be treated as a number.
  - Inspect `tests/test_37_runtime_errors_binary_2.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Report runtime errors (exit 70) for invalid operand types in `+` and `-`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Runtime Errors: Binary Operators (2/2)**.

### What you need to know

This stage focuses on **runtime type checks**, **add/sub**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `runtime error add sub`.

## Step by step

1. Check both operands are numbers for `MINUS` (`Operands must be numbers.`).
2. For `PLUS`, allow either two numbers or two strings; otherwise raise `Operands must be two numbers or two strings.`.

## Example

Input (`example.lox`):

```lox
"foo" + 1
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
Operands must be two numbers or two strings.
[line 1]
```

## Run the tests

```bash
python tester.py --only 37
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 37
python tester.py 37
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
