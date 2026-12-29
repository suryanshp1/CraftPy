---
order: 61
id: function-syntax-errors
title: Syntax errors
difficulty: medium
extension: functions
estimate: 10
concepts:
  - syntax validation
  - max 255 args
test: test_61_function_syntax_errors.py
hints:
  - Missing `)` in a call or missing `{` before a function body both exit 65.
  - Inspect `tests/test_61_function_syntax_errors.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Report syntax errors (exit 65) for malformed function declarations and calls.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Syntax errors**.

### What you need to know

This stage focuses on **syntax validation**, **max 255 args**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `function syntax errors`.

## Step by step

1. Require function name, `(`, parameter identifiers separated by commas, `)`, and `{ ... }`.
2. Report a parse error if a function declares more than 255 parameters or a call passes more than 255 arguments.

## Example

Input (`example.lox`):

```lox
fun () {}
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at '(': Expect function name.
```

## Run the tests

```bash
python tester.py --only 61
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 61
python tester.py 61
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
