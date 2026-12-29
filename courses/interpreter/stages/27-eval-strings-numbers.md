---
order: 27
id: eval-strings-numbers
title: "Literals: Strings & Numbers"
difficulty: medium
extension: evaluating-expressions
estimate: 10
concepts:
  - stringify
  - number formatting
test: test_27_eval_strings_numbers.py
hints:
  - "That difference trips up a lot of learners: `parse` outputs `42.0`, while `evaluate` and `run`
    output `42`."
  - Inspect `tests/test_27_eval_strings_numbers.py` and run `python -m app.main run example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Evaluate string and number literals. Unlike `parse`, `evaluate` prints integer-valued numbers **without** `.0`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Literals: Strings & Numbers**.

### What you need to know

This stage focuses on **stringify**, **number formatting**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `eval strings and numbers`.

## Step by step

1. In `stringify(value)`, strip a trailing `.0` from floats (e.g., `42.0` -> `42`, `12.34` -> `12.34`).
2. Return strings as-is without surrounding quotes.

## Example

Input (`example.lox`):

```lox
42
```

Command:

```bash
python -m app.main evaluate example.lox
```

Expected output:

```text
42
```

## Run the tests

```bash
python tester.py --only 27
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 27
python tester.py 27
```

## Common mistakes

- **Python truthiness vs Lox truthiness** — in Lox, only `false` and `nil` are falsy; `0`, `""`, and empty strings are truthy.
- **Formatting numbers incorrectly** — print whole-number floats like `4.0` as `4` in `evaluate`/`run` output (unlike `tokenize`/`parse`).
- **Wrong exit code on runtime errors** — type errors and division/operand errors go to `stderr` and exit with status **`70`**.
