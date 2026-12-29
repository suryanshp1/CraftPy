---
order: 24
id: parse-equality-operators
title: Equality operators
difficulty: medium
extension: parsing-expressions
estimate: 10
concepts:
  - equality precedence
  - full expression grammar
test: test_24_parse_equality_operators.py
hints:
  - Check that `1 < 2 == true` parses as `(== (< 1.0 2.0) true)`.
  - Inspect `tests/test_24_parse_equality_operators.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse `==` and `!=` operators at the lowest binary expression precedence.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Equality operators**.

### What you need to know

This stage focuses on **equality precedence**, **full expression grammar**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse equality`.

## Step by step

1. Add `equality -> comparison ( ( '!=' | '==' ) comparison )*`.
2. Have `expression()` call `equality()`.

## Example

Input (`example.lox`):

```lox
"baz" == "baz"
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
(== baz baz)
```

## Run the tests

```bash
python tester.py --only 24
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 24
python tester.py 24
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
