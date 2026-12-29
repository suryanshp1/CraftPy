---
order: 44
id: vars-initialize
title: "Variables: Initialize variables"
difficulty: easy
extension: statements-and-state
estimate: 10
concepts:
  - default nil
  - initialization
test: test_44_vars_initialize.py
hints:
  - Always evaluate `var x = expr;` *before* defining `x` in the environment.
  - Inspect `tests/test_44_vars_initialize.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Verify variables declared without an initializer default to `nil` and initializers can reference earlier variables.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Variables: Initialize variables**.

### What you need to know

This stage focuses on **default nil**, **initialization**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `initialize variables`.

## Step by step

1. In `VarStmt` execution, evaluate `initializer` if not `None`, otherwise store `None`.

## Example

Input (`example.lox`):

```lox
var a;
print a;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
nil
```

## Run the tests

```bash
python tester.py --only 44
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 44
python tester.py 44
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
