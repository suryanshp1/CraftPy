---
order: 49
id: if-statements
title: If statements
difficulty: medium
extension: control-flow
estimate: 15
concepts:
  - IfStmt
  - branching
  - truthiness
test: test_49_if_statements.py
hints:
  - Remember `0` and `""` are truthy in Lox; only `false` and `nil` are falsey.
  - Inspect `tests/test_49_if_statements.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse and execute `if (condition) statement` branches using Lox truthiness.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **If statements**.

### What you need to know

This stage focuses on **IfStmt**, **branching**, **truthiness**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `if statements`.

## Step by step

1. Add `IfStmt(condition, then_branch, else_branch)` AST node.
2. Parse `'if' '(' expression ')' statement`.
3. Evaluate `condition`; execute `then_branch` only if `_is_truthy(result)` is true.

## Example

Input (`example.lox`):

```lox
if (true) print "yes";
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
yes
```

## Run the tests

```bash
python tester.py --only 49
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 49
python tester.py 49
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
