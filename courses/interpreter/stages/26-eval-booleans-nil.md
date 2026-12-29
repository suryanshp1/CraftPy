---
order: 26
id: eval-booleans-nil
title: "Literals: Booleans & Nil"
difficulty: hard
extension: evaluating-expressions
estimate: 15
concepts:
  - tree-walk evaluation
  - evaluate command
test: test_26_eval_booleans_nil.py
hints:
  - In Python `isinstance(True, int)` is `True`! Always check `isinstance(v, bool)` before numeric
    checks.
  - Inspect `tests/test_26_eval_booleans_nil.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Add the `evaluate` CLI command and evaluate `true`, `false`, and `nil` literals.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Literals: Booleans & Nil**.

### What you need to know

This stage focuses on **tree-walk evaluation**, **evaluate command**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval booleans and nil`.

## Step by step

1. Support `command == "evaluate"` in `app/main.py`.
2. Parse a single expression; exit 65 on scan/parse errors.
3. Evaluate `Literal` nodes by returning their Python value (`True`, `False`, `None`).
4. Stringify results with `true`, `false`, and `nil`.

## Example

Input (`example.lox`):

```lox
true
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
true
```

## Run the tests

```bash
python tester.py --only 26
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 26
python tester.py 26
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
