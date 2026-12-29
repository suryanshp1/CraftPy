---
order: 63
id: higher-order-functions
title: Higher order functions
difficulty: hard
extension: functions
estimate: 15
concepts:
  - first-class functions
  - callbacks
test: test_63_higher_order_functions.py
hints:
  - Test `makeAdder(x)` returning an inner function — it bridges directly into closures.
  - Inspect `tests/test_63_higher_order_functions.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Pass functions as arguments, return them from functions, and invoke chained calls like `getFn()(arg)`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Higher order functions**.

### What you need to know

This stage focuses on **first-class functions**, **callbacks**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `higher order functions`.

## Step by step

1. Verify your parser loops `while True` in `call()` so `f()(x)(y)` parses as nested `Call` nodes.
2. Since `LoxFunction` is already a regular runtime value, passing and returning functions works naturally.

## Example

Input (`example.lox`):

```lox
fun apply(f, x) { return f(x); }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
10
```

## Run the tests

```bash
python tester.py --only 63
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 63
python tester.py 63
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
