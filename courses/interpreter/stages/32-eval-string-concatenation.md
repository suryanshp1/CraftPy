---
order: 32
id: eval-string-concatenation
title: String Concatenation
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - overloaded + operator
  - strings
test: test_32_eval_string_concatenation.py
hints:
  - Lox does **not** coerce numbers to strings on `+`. `"a" + 1` must be a runtime error (covered in
    stage 36).
  - Inspect `tests/test_32_eval_string_concatenation.py` and run `python -m app.main run
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Support `+` on two strings to concatenate them.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **String Concatenation**.

### What you need to know

This stage focuses on **overloaded + operator**, **strings**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval string concat`.

## Step by step

1. In your `PLUS` handler, check if both `left` and `right` are `str`, and if so return `left + right`.

## Example

Input (`example.lox`):

```lox
"hello" + " " + "world!"
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
hello world!
```

## Run the tests

```bash
python tester.py --only 32
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 32
python tester.py 32
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
