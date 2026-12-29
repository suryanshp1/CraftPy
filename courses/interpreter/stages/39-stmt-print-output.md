---
order: 39
id: stmt-print-output
title: "Print: Generate output"
difficulty: medium
extension: statements-and-state
estimate: 15
concepts:
  - run command
  - statements
  - print
test: test_39_stmt_print_output.py
hints:
  - A missing semicolon after a `print` statement is a syntax error (exit 65).
  - Inspect `tests/test_39_stmt_print_output.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Add the `run` CLI command and parse/execute `print <expr>;` statements.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Print: Generate output**.

### What you need to know

This stage focuses on **run command**, **statements**, **print**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `print statement`.

## Step by step

1. Support `command == "run"` in `app/main.py`.
2. Add `PrintStmt(expression)` AST node and `printStmt -> 'print' expression ';'` in your parser.
3. Execute `PrintStmt` by evaluating the expression and printing `stringify(value)`.

## Example

Input (`example.lox`):

```lox
print "Hello, World!";
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
Hello, World!
```

## Run the tests

```bash
python tester.py --only 39
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 39
python tester.py 39
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
