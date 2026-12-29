---
order: 16
id: parse-booleans-nil
title: Booleans & Nil
difficulty: hard
extension: parsing-expressions
estimate: 20
concepts:
  - AST
  - recursive descent
  - parse command
test: test_16_parse_booleans_nil.py
hints:
  - Start with a `Parser` class holding `tokens` and `current = 0`, plus helpers `match()`,
    `check()`, `advance()`, `peek()`, `previous()`, and `is_at_end()`.
  - A Python `Literal(value)` dataclass with `None`, `True`, `False` maps cleanly to `nil`, `true`,
    `false`.
ref_files:
  - app/parser.py
  - app/lox_ast.py
  - app/main.py
---

Add the `parse` CLI command, define expression AST nodes, and parse `true`, `false`, and `nil` literals.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Booleans & Nil**.

### What you need to know

This stage focuses on **AST**, **recursive descent**, **parse command**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parse booleans and nil`.

## Step by step

1. Support `command == "parse"` in `app/main.py`.
2. Scan the input file; if there are lexical errors, print them to `stderr` and exit 65.
3. Build a `Parser` whose `primary()` rule matches `TRUE`, `FALSE`, and `NIL` into `Literal` nodes.
4. Print the AST in prefix S-expression format (`true`, `false`, `nil`).

## Example

Input (`example.lox`):

```lox
true
```

Command:

```bash
python -m app.main parse example.lox
```

Expected output:

```text
true
```

## Run the tests

```bash
python tester.py --only 16
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 16
python tester.py 16
```

## Common mistakes

- **Wrong operator precedence or associativity** — ensure equality → comparison → term → factor → unary → primary match the Lox grammar so `1 + 2 * 3` parses as `(+ 1 (* 2 3))`.
- **Exit code mismatch on parse errors** — write syntax errors to `stderr` with line/token context and exit with status **`65`**.
- **Forgetting to match closing delimiters or parentheses** — report an error when `)` is missing after a grouped expression instead of looping or crashing.
