---
order: 18
id: parse-string-literals
title: String literals
difficulty: medium
extension: parsing-expressions
estimate: 10
concepts:
  - primary expressions
  - string literals
test: test_18_parse_string_literals.py
hints:
  - The scanner already stripped quotes and stored the content in `token.literal`.
  - Inspect `tests/test_18_parse_string_literals.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse `STRING` tokens into `Literal` AST nodes and print their unquoted string value.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **String literals**.

### What you need to know

This stage focuses on **primary expressions**, **string literals**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse strings`.

## Step by step

1. Match `STRING` alongside `NUMBER` in `primary()`.
2. Return the raw string value (without surrounding quotes) in your AST printer.

## Example

Input (`example.lox`):

```lox
"hello"
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
hello
```

## Run the tests

```bash
python tester.py --only 18
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 18
python tester.py 18
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
