---
order: 40
id: stmt-print-multiple
title: "Print: Multiple statements"
difficulty: medium
extension: statements-and-state
estimate: 10
concepts:
  - program loop
  - statement list
test: test_40_stmt_print_multiple.py
hints:
  - Parse the entire program before executing any statement, so a syntax error on line 5 prevents
    lines 1–4 from running.
  - Inspect `tests/test_40_stmt_print_multiple.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse and execute a sequence of statements until EOF.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Print: Multiple statements**.

### What you need to know

This stage focuses on **program loop**, **statement list**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `multiple print statements`.

## Step by step

1. In `Parser.parse()`, loop `while not self._is_at_end()` collecting statements.
2. In `Interpreter.interpret(statements)`, execute each statement in order.

## Example

Input (`example.lox`):

```lox
print "one";
print 2;
print nil;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
one
2
nil
```

## Run the tests

```bash
python tester.py --only 40
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 40
python tester.py 40
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
