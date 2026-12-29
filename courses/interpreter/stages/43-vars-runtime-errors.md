---
order: 43
id: vars-runtime-errors
title: "Variables: Runtime Errors"
difficulty: easy
extension: statements-and-state
estimate: 10
concepts:
  - undefined variable
  - exit code 70
test: test_43_vars_runtime_errors.py
hints:
  - Raise `LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")` when both `self.values`
    and `self.enclosing` miss.
  - Make sure the error message includes the variable name and exits with code 70.
  - Inspect `tests/test_43_vars_runtime_errors.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Raise a runtime error (exit 70) when reading an undeclared variable.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Variables: Runtime Errors**.

### What you need to know

This stage focuses on **undefined variable**, **exit code 70**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `undefined variable error`.

## Step by step

1. In `Environment.get(name)`, walk `self.values` and then recurse into `self.enclosing` if present.
2. If no enclosing scope defines the name, raise a runtime error matching the exact stderr format and exit code `70` shown below (check Hint 1 if you want the exact exception message).

## Example

Input (`example.lox`):

```lox
print missing;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
Undefined variable 'missing'.
[line 1]
```

## Run the tests

```bash
python tester.py --only 43
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 43
python tester.py 43
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
