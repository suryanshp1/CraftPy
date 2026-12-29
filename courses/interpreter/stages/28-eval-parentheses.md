---
order: 28
id: eval-parentheses
title: Parentheses
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - Grouping evaluation
test: test_28_eval_parentheses.py
hints:
  - Nested groupings like `(((42)))` unwind cleanly via recursion.
  - Inspect `tests/test_28_eval_parentheses.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Evaluate `Grouping` AST nodes by recursively evaluating their inner expression.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Parentheses**.

### What you need to know

This stage focuses on **Grouping evaluation**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval parentheses`.

## Step by step

1. Handle `Grouping` by returning `self._evaluate(expr.expression)`.

## Example

Input (`example.lox`):

```lox
("hello")
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
hello
```

## Run the tests

```bash
python tester.py --only 28
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 28
python tester.py 28
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
