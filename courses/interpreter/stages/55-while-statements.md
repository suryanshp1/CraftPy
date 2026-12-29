---
order: 55
id: while-statements
title: While statements
difficulty: medium
extension: control-flow
estimate: 15
concepts:
  - WhileStmt
  - loops
test: test_55_while_statements.py
hints:
  - A `while` condition that starts falsey must execute its body zero times.
  - Inspect `tests/test_55_while_statements.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse and execute `while (condition) body` loops.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **While statements**.

### What you need to know

This stage focuses on **WhileStmt**, **loops**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `while loop`.

## Step by step

1. Add `WhileStmt(condition, body)` AST node.
2. Parse `'while' '(' expression ')' statement`.
3. Execute with `while self._is_truthy(self._evaluate(stmt.condition)): self._execute(stmt.body)`.

## Example

Input (`example.lox`):

```lox
var i = 0;
while (i < 3) { print i; i = i + 1; }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
0
1
2
```

## Run the tests

```bash
python tester.py --only 55
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 55
python tester.py 55
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
