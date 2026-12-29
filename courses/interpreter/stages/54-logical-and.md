---
order: 54
id: logical-and
title: Logical AND operator
difficulty: medium
extension: control-flow
estimate: 15
concepts:
  - short-circuit evaluation
  - precedence
test: test_54_logical_and.py
hints:
  - "Check precedence: `true or false and false` parses as `true or (false and false)` -> `true`."
  - Inspect `tests/test_54_logical_and.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Implement the short-circuiting `and` operator at higher precedence than `or`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Logical AND operator**.

### What you need to know

This stage focuses on **short-circuit evaluation**, **precedence**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `logical and`.

## Step by step

1. Parse `logic_and -> equality ( 'and' equality )*`.
2. Evaluate `left`; if falsey, return `left` immediately without evaluating `right`. Otherwise return `evaluate(right)`.

## Example

Input (`example.lox`):

```lox
print "a" and "b";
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
python tester.py --only 54
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 54
python tester.py 54
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
