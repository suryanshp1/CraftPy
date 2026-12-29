---
order: 51
id: else-if-statements
title: Else-if statements
difficulty: medium
extension: control-flow
estimate: 10
concepts:
  - chained conditionals
test: test_51_else_if_statements.py
hints:
  - Verify that only the *first* matching branch executes and subsequent conditions are not run.
  - Inspect `tests/test_51_else_if_statements.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Support chained `if ... else if ... else ...` ladders.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Else-if statements**.

### What you need to know

This stage focuses on **chained conditionals**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `else if chain`.

## Step by step

1. Because `else_branch` parses any `statement()` (including another `IfStmt`), `else if` works automatically!

## Example

Input (`example.lox`):

```lox
if (false) print 1; else if (true) print 2; else print 3;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
2
```

## Run the tests

```bash
python tester.py --only 51
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 51
python tester.py 51
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
