---
order: 52
id: nested-if-statements
title: Nested if statements
difficulty: medium
extension: control-flow
estimate: 10
concepts:
  - nested control flow
  - dangling else
test: test_52_nested_if_statements.py
hints:
  - "`if (true) if (false) print 'a'; else print 'b';` MUST print `b`, while `if (false) if (true)
    print 'a'; else print 'b';` prints nothing!"
  - Inspect `tests/test_52_nested_if_statements.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Verify nested `if` statements and dangling `else` binding behave strictly according to Lox grammar.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Nested if statements**.

### What you need to know

This stage focuses on **nested control flow**, **dangling else**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `nested if and dangling else`.

## Step by step

1. Ensure an `else` attaches to the innermost unmatched `if`.

## Example

Input (`example.lox`):

```lox
if (true) if (false) print "a"; else print "b";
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
python tester.py --only 52
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 52
python tester.py 52
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
