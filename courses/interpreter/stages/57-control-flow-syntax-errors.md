---
order: 57
id: control-flow-syntax-errors
title: Syntactic errors
difficulty: medium
extension: control-flow
estimate: 10
concepts:
  - syntax errors
  - control flow validation
test: test_57_control_flow_syntax_errors.py
hints:
  - Also reject variable declarations directly inside a bare `if` or `while` body (`if (true) var x
    = 1;`) because `statement()` does not accept `varDecl`.
  - Inspect `tests/test_57_control_flow_syntax_errors.py` and run `python -m app.main run
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Reject malformed `if`, `while`, and `for` statements with syntax errors (exit 65).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Syntactic errors**.

### What you need to know

This stage focuses on **syntax errors**, **control flow validation**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `control flow syntax errors`.

## Step by step

1. Ensure `if`, `while`, and `for` all call `consume(LEFT_PAREN, ...)` and `consume(RIGHT_PAREN, ...)`.
2. Ensure `for` requires both semicolons separating its three clauses.

## Example

Input (`example.lox`):

```lox
if true print "bad";
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'true': Expect '(' after 'if'.
```

## Run the tests

```bash
python tester.py --only 57
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 57
python tester.py 57
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
