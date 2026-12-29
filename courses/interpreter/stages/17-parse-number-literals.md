---
order: 17
id: parse-number-literals
title: Number literals
difficulty: medium
extension: parsing-expressions
estimate: 10
concepts:
  - primary expressions
  - number formatting
test: test_17_parse_number_literals.py
hints:
  - Reuse the exact same number formatter you wrote for `tokenize`.
  - Inspect `tests/test_17_parse_number_literals.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse `NUMBER` tokens into `Literal` AST nodes and print them using Lox float formatting.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Number literals**.

### What you need to know

This stage focuses on **primary expressions**, **number formatting**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse numbers`.

## Step by step

1. Match `NUMBER` in `primary()` and return `Literal(previous().literal)`.
2. In your AST printer, format integer-valued floats with `.0` (e.g., `42` -> `42.0`, `12.34` -> `12.34`).

## Example

Input (`example.lox`):

```lox
42
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
42.0
```

## Run the tests

```bash
python tester.py --only 17
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 17
python tester.py 17
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
