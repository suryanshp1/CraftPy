---
order: 66
id: closures
title: Closures
difficulty: hard
extension: functions
estimate: 25
concepts:
  - lexical closure
  - captured environment
test: test_66_closures.py
hints:
  - Each call to `makeCounter()` creates a brand-new `Environment` holding its own `i`, so two
    counters stay completely independent.
  - Inspect `tests/test_66_closures.py` and run `python -m app.main run example.lox` on the smallest
    failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Capture the defining `Environment` inside `LoxFunction` so returned inner functions retain mutable access to outer locals.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Closures**.

### What you need to know

This stage focuses on **lexical closure**, **captured environment**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `closures`.

## Step by step

1. When executing `FunctionStmt`, pass `self.environment` as `closure` to `LoxFunction(stmt, self.environment)`.
2. When invoking `LoxFunction.call()`, set the new call environment's parent to `self.closure` (NOT `interpreter.environment`!).

## Example

Input (`example.lox`):

```lox
fun makeCounter() { var i = 0; fun count() { i = i + 1; return i; } return count; }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
1
2
```

## Run the tests

```bash
python tester.py --only 66
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 66
python tester.py 66
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
