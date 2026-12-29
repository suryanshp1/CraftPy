---
order: 41
id: stmt-expression
title: Expression statements
difficulty: easy
extension: statements-and-state
estimate: 10
concepts:
  - expression statements
  - side effects
test: test_41_stmt_expression.py
hints:
  - Expression statements are still evaluated, so `1 + "a";` must still raise a runtime error (exit
    70).
  - Inspect `tests/test_41_stmt_expression.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Support standalone expression statements (`<expr>;`) that evaluate an expression and discard its result.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Expression statements**.

### What you need to know

This stage focuses on **expression statements**, **side effects**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `expression statements`.

## Step by step

1. Add `ExpressionStmt(expression)` AST node.
2. Parse `<expr>;` as the fallback statement rule.
3. Execute it by calling `self._evaluate(stmt.expression)` without printing.

## Example

Input (`example.lox`):

```lox
1 + 2;
print "ok";
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
ok
```

## Run the tests

```bash
python tester.py --only 41
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 41
python tester.py 41
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
