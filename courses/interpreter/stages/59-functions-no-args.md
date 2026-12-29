---
order: 59
id: functions-no-args
title: Functions without arguments
difficulty: medium
extension: functions
estimate: 15
concepts:
  - FunctionStmt
  - LoxFunction
test: test_59_functions_no_args.py
hints:
  - Calling a function with no `return` statement evaluates to `nil`.
  - Inspect `tests/test_59_functions_no_args.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse and execute user-defined `fun` declarations with zero parameters.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Functions without arguments**.

### What you need to know

This stage focuses on **FunctionStmt**, **LoxFunction**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `functions no args`.

## Step by step

1. Add `FunctionStmt(name, params, body)` AST node and `LoxFunction` implementing `LoxCallable`.
2. Parse `'fun' IDENTIFIER '(' params? ')' '{' block` inside `declaration()`.
3. Format `LoxFunction.__str__()` as `f'<fn {name}>'`.

## Example

Input (`example.lox`):

```lox
fun greet() { print "hi"; }
greet();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
hi
```

## Run the tests

```bash
python tester.py --only 59
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 59
python tester.py 59
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
