---
order: 25
id: parse-syntactic-errors
title: Syntactic errors
difficulty: medium
extension: parsing-expressions
estimate: 15
concepts:
  - syntax errors
  - exit code 65
test: test_25_parse_syntactic_errors.py
hints:
  - Do not print partial AST output to `stdout` when parsing fails.
  - Inspect `tests/test_25_parse_syntactic_errors.py` and run `python -m app.main run example.lox`
    on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Report syntax errors for invalid expressions (missing `)`, dangling operators, trailing tokens) to `stderr` and exit 65.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Syntactic errors**.

### What you need to know

This stage focuses on **syntax errors**, **exit code 65**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse syntax errors`.

## Step by step

1. Raise a `ParseError` in `consume()` when an expected token is missing.
2. Raise a `ParseError` in `primary()` if no valid expression starts at the current token.
3. In `parse_expression()`, ensure all tokens were consumed (reject trailing tokens like `1 2`).
4. Print `[line N] Error at '<lexeme>': <msg>` (or `at end`) to `stderr` and exit 65.

## Example

Input (`example.lox`):

```lox
(1 + 2
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
[line 1] Error at end: Expect ')' after expression.
```

## Run the tests

```bash
python tester.py --only 25
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 25
python tester.py 25
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
