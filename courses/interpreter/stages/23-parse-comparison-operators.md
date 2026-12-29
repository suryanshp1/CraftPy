---
order: 23
id: parse-comparison-operators
title: Comparison operators
difficulty: medium
extension: parsing-expressions
estimate: 10
concepts:
  - comparison precedence
  - binary AST
test: test_23_parse_comparison_operators.py
hints:
  - Comparison has lower precedence than `+`/`-`, so `1 + 2 < 4` parses as `(< (+ 1.0 2.0) 4.0)`.
  - Inspect `tests/test_23_parse_comparison_operators.py` and run `python -m app.main run
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse relational comparison operators `>`, `>=`, `<`, and `<=`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Comparison operators**.

### What you need to know

This stage focuses on **comparison precedence**, **binary AST**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse comparison`.

## Step by step

1. Add `comparison -> term ( ( '>' | '>=' | '<' | '<=' ) term )*`.

## Example

Input (`example.lox`):

```lox
83 < 99 < 115
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
(< (< 83.0 99.0) 115.0)
```

## Run the tests

```bash
python tester.py --only 23
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 23
python tester.py 23
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
