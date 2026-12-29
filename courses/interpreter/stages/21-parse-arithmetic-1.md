---
order: 21
id: parse-arithmetic-1
title: Arithmetic operators (1/2)
difficulty: medium
extension: parsing-expressions
estimate: 15
concepts:
  - factor precedence
  - left associativity
test: test_21_parse_arithmetic_1.py
hints:
  - "Using a `while` loop instead of recursion guarantees left associativity: `a / b / c` becomes
    `(/ (/ a b) c)`."
  - Inspect `tests/test_21_parse_arithmetic_1.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse multiplicative operators `*` and `/` as left-associative binary expressions.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Arithmetic operators (1/2)**.

### What you need to know

This stage focuses on **factor precedence**, **left associativity**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse factors`.

## Step by step

1. Add `factor -> unary ( ( '/' | '*' ) unary )*`.
2. Build `Binary(left, operator, right)` in a `while` loop so operators associate left-to-right.
3. Format `Binary` as `f"({op.lexeme} {left} {right})"`.

## Example

Input (`example.lox`):

```lox
16 * 38 / 58
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
(/ (* 16.0 38.0) 58.0)
```

## Run the tests

```bash
python tester.py --only 21
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 21
python tester.py 21
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
