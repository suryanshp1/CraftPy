---
order: 64
id: function-runtime-errors
title: Runtime errors
difficulty: medium
extension: functions
estimate: 10
concepts:
  - arity check
  - callable check
  - exit code 70
test: test_64_function_runtime_errors.py
hints:
  - Both checks apply to native functions like `clock(1)` as well as user-defined functions!
  - Inspect `tests/test_64_function_runtime_errors.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Raise runtime errors (exit 70) when calling a non-callable value or passing the wrong number of arguments.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Runtime errors**.

### What you need to know

This stage focuses on **arity check**, **callable check**, **exit code 70**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `function runtime errors`.

## Step by step

1. In `Call` evaluation, check `isinstance(callee, LoxCallable)`; else raise `Can only call functions and classes.`.
2. Check `len(arguments) == callee.arity()`; else raise `Expected {arity} arguments but got {len(arguments)}.`.

## Example

Input (`example.lox`):

```lox
"not a fn"();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
Can only call functions and classes.
[line 1]
```

## Run the tests

```bash
python tester.py --only 64
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 64
python tester.py 64
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
