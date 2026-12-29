---
order: 42
id: vars-declare
title: "Variables: Declare variables"
difficulty: easy
extension: statements-and-state
estimate: 15
concepts:
  - Environment
  - VarStmt
  - Variable expr
test: test_42_vars_declare.py
hints:
  - In `primary()`, match `TokenType.IDENTIFIER` and return `Variable(previous())`.
  - Inspect `tests/test_42_vars_declare.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Add an `Environment` map and support declaring (`var x = ...;`) and reading variables.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Variables: Declare variables**.

### What you need to know

This stage focuses on **Environment**, **VarStmt**, **Variable expr**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `declare variables`.

## Step by step

1. Create `Environment` with a `values: dict` and `define(name, value)` / `get(token)` methods.
2. Add `VarStmt(name, initializer)` and `Variable(name)` AST nodes.
3. Parse `varDecl -> 'var' IDENTIFIER ( '=' expression )? ';'` in `declaration()`.
4. When `initializer` is omitted (`var x;`), bind `x` to `None` (`nil`).

## Example

Input (`example.lox`):

```lox
var a = 10;
print a;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
10
```

## Run the tests

```bash
python tester.py --only 42
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 42
python tester.py 42
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
