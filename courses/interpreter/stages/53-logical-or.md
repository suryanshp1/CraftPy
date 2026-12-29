---
order: 53
id: logical-or
title: Logical OR operator
difficulty: medium
extension: control-flow
estimate: 15
concepts:
  - Logical AST
  - short-circuit evaluation
test: test_53_logical_or.py
hints:
  - "Lox's `or` behaves like Python's `or`: `\"hi\" or 2` evaluates to `hi`, and `nil or \"yes\"`
    evaluates to `yes`."
  - Inspect `tests/test_53_logical_or.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Implement the short-circuiting `or` operator returning the actual operand value (not just a boolean).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Logical OR operator**.

### What you need to know

This stage focuses on **Logical AST**, **short-circuit evaluation**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `logical or`.

## Step by step

1. Add `Logical(left, operator, right)` AST node.
2. Parse `logic_or -> logic_and ( 'or' logic_and )*`.
3. Evaluate `left`; if truthy, return `left` immediately **without** evaluating `right`. Otherwise return `evaluate(right)`.

## Example

Input (`example.lox`):

```lox
print nil or "fallback";
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
fallback
```

## Run the tests

```bash
python tester.py --only 53
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 53
python tester.py 53
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
