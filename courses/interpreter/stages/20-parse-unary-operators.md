---
order: 20
id: parse-unary-operators
title: Unary Operators
difficulty: medium
extension: parsing-expressions
estimate: 15
concepts:
  - unary precedence
  - right recursion
test: test_20_parse_unary_operators.py
hints:
  - Because `unary` calls `unary` recursively, chained operators like `!!true` parse naturally as
    `(! (! true))`.
  - Inspect `tests/test_20_parse_unary_operators.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Parse prefix unary operators `!` and `-` using right-recursive grammar rules.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Unary Operators**.

### What you need to know

This stage focuses on **unary precedence**, **right recursion**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse unary`.

## Step by step

1. Add `unary -> ( '!' | '-' ) unary | primary`.
2. Create a `Unary(operator, right)` AST node.
3. Print it as `f"({op.lexeme} {ast_to_string(right)})"`.

## Example

Input (`example.lox`):

```lox
!-42
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
(! (- 42.0))
```

## Run the tests

```bash
python tester.py --only 20
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 20
python tester.py 20
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
