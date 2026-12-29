---
order: 65
id: function-scope
title: Function scope
difficulty: medium
extension: functions
estimate: 15
concepts:
  - local scope
  - parameter shadowing
test: test_65_function_scope.py
hints:
  - Recursive functions rely on each activation frame having its own distinct `Environment`.
  - Inspect `tests/test_65_function_scope.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Ensure function parameters and local variables do not leak into or overwrite outer scopes.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Function scope**.

### What you need to know

This stage focuses on **local scope**, **parameter shadowing**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `function scope`.

## Step by step

1. Verify every function call allocates a new `Environment(self.closure)` for its parameters and locals.

## Example

Input (`example.lox`):

```lox
var a = 1;
fun f(a) { print a; }
f(2);
print a;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
2
1
```

## Run the tests

```bash
python tester.py --only 65
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 65
python tester.py 65
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
