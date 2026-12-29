---
order: 60
id: functions-with-args
title: Functions with arguments
difficulty: medium
extension: functions
estimate: 15
concepts:
  - parameters
  - arguments
  - local environment
test: test_60_functions_with_args.py
hints:
  - Arguments are evaluated left to right before calling the function.
  - Inspect `tests/test_60_functions_with_args.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Pass arguments into a fresh function call environment bound to the declared parameter names.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Functions with arguments**.

### What you need to know

This stage focuses on **parameters**, **arguments**, **local environment**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `functions with args`.

## Step by step

1. In `LoxFunction.call()`, create a new `Environment(self.closure)`.
2. Bind each `param.lexeme` to its corresponding argument value.
3. Execute the function body inside that environment.

## Example

Input (`example.lox`):

```lox
fun add(a, b) { print a + b; }
add(2, 3);
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
5
```

## Run the tests

```bash
python tester.py --only 60
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 60
python tester.py 60
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
