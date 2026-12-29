---
order: 22
id: parse-arithmetic-2
title: Arithmetic operators (2/2)
difficulty: medium
extension: parsing-expressions
estimate: 15
concepts:
  - term precedence
  - operator precedence
test: test_22_parse_arithmetic_2.py
hints:
  - Because `term` calls `factor`, `1 + 2 * 3` automatically parses as `(+ 1.0 (* 2.0 3.0))`.
  - Inspect `tests/test_22_parse_arithmetic_2.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse additive operators `+` and `-` at lower precedence than `*` and `/`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Arithmetic operators (2/2)**.

### What you need to know

This stage focuses on **term precedence**, **operator precedence**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse terms`.

## Step by step

1. Add `term -> factor ( ( '-' | '+' ) factor )*`.
2. Make `expression()` call `term()` (until you add comparison and equality next).

## Example

Input (`example.lox`):

```lox
52 + 80 - 94
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
(- (+ 52.0 80.0) 94.0)
```

## Run the tests

```bash
python tester.py --only 22
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 22
python tester.py 22
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
