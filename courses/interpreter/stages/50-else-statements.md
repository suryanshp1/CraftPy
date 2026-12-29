---
order: 50
id: else-statements
title: Else statements
difficulty: medium
extension: control-flow
estimate: 10
concepts:
  - else branch
  - dangling else
test: test_50_else_statements.py
hints:
  - Recursive descent eagerly matching `ELSE` naturally binds `else` to the nearest enclosing `if`
    (solving the dangling-else problem).
  - Inspect `tests/test_50_else_statements.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Extend `if` statements with an optional `else` branch.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Else statements**.

### What you need to know

This stage focuses on **else branch**, **dangling else**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `else statements`.

## Step by step

1. After parsing `then_branch`, if `self._match(TokenType.ELSE)`, parse `else_branch = self._statement()`.
2. Execute `else_branch` when the condition is falsey and `else_branch` is not `None`.

## Example

Input (`example.lox`):

```lox
if (false) print "a"; else print "b";
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
b
```

## Run the tests

```bash
python tester.py --only 50
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 50
python tester.py 50
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
