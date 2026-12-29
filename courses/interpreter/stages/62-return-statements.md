---
order: 62
id: return-statements
title: Return statements
difficulty: medium
extension: functions
estimate: 15
concepts:
  - ReturnStmt
  - exception unwinding
  - recursion
test: test_62_return_statements.py
hints:
  - Using an exception cleanly unwinds arbitrarily nested loops and `if` blocks inside a function!
  - Bare `return;` returns `nil`.
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Implement `return [expr];` using a dedicated exception to unwind directly back to the caller.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Return statements**.

### What you need to know

This stage focuses on **ReturnStmt**, **exception unwinding**, **recursion**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `return and recursion`.

## Step by step

1. Add `ReturnStmt(keyword, value)` and a `ReturnSignal(value)` exception class.
2. Parse `'return' expression? ';'`.
3. On executing `ReturnStmt`, evaluate `value` (default `None`) and `raise ReturnSignal(value)`.
4. Catch `ReturnSignal` in `LoxFunction.call()` and return `ret.value`.

## Example

Input (`example.lox`):

```lox
fun sq(n) { return n * n; }
print sq(6);
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
36
```

## Run the tests

```bash
python tester.py --only 62
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 62
python tester.py 62
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
