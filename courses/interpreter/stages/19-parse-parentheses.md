---
order: 19
id: parse-parentheses
title: Parentheses
difficulty: medium
extension: parsing-expressions
estimate: 15
concepts:
  - Grouping node
  - recursive grammar
test: test_19_parse_parentheses.py
hints:
  - Nested parentheses like `(("foo"))` work automatically because `primary()` calls `expression()`.
  - Inspect `tests/test_19_parse_parentheses.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse parenthesized expressions into `Grouping` AST nodes printed as `(group <expr>)`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Parentheses**.

### What you need to know

This stage focuses on **Grouping node**, **recursive grammar**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse parentheses`.

## Step by step

1. In `primary()`, when matching `LEFT_PAREN`, recursively parse `expression()`.
2. Consume `RIGHT_PAREN` (reporting a parse error if missing) and return `Grouping(expr)`.
3. Print `Grouping(expr)` as `f"(group {ast_to_string(expr)})"`.

## Example

Input (`example.lox`):

```lox
("foo")
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
(group foo)
```

## Run the tests

```bash
python tester.py --only 19
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 19
python tester.py 19
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
