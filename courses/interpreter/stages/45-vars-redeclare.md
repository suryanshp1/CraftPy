---
order: 45
id: vars-redeclare
title: "Variables: Redeclare variables"
difficulty: easy
extension: statements-and-state
estimate: 10
concepts:
  - redeclaration
  - global scope
test: test_45_vars_redeclare.py
hints:
  - Because Lox's top-level environment acts like a REPL, redefining a global variable replaces its
    value.
  - Inspect `tests/test_45_vars_redeclare.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Allow redeclaring variables at global (top-level) scope, overwriting their previous value.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Variables: Redeclare variables**.

### What you need to know

This stage focuses on **redeclaration**, **global scope**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `redeclare global variable`.

## Step by step

1. In `Environment.define(name, value)`, simply assign `self.values[name] = value` without erroring.
2. Later, your static resolver will disallow redeclaring local variables inside blocks while continuing to allow top-level redeclaration.

## Example

Input (`example.lox`):

```lox
var a = "first";
var a = "second";
print a;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
second
```

## Run the tests

```bash
python tester.py --only 45
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 45
python tester.py 45
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
