---
order: 8
id: scan-relational-operators
title: "Scanning: Relational operators"
difficulty: medium
extension: base
estimate: 10
concepts:
  - lookahead
  - relational operators
test: test_08_scan_relational_operators.py
hints:
  - All four tokens have literal value `null`.
  - Inspect `tests/test_08_scan_relational_operators.py` and run `python -m app.main tokenize
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: What exit code does Lox expect when scanning encounters an error (vs. a runtime error)?
  options:
    - "`65` for static/lexical/parse errors, `70` for runtime errors"
    - "`1` for everything"
    - "`70` for lexical, `65` for runtime"
  answer: 0
  explanation: Following BSD `sysexits.h`, `EX_DATAERR` (65) marks syntax/scan mistakes while
    `EX_SOFTWARE` (70) marks runtime errors.
---

Scan `<`, `<=`, `>`, and `>=` tokens.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Relational operators**.

### What you need to know

This stage focuses on **lookahead**, **relational operators**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `relational operators`.

## Step by step

1. Handle `<` with `match('=')` -> `LESS_EQUAL` or `LESS`.
2. Handle `>` with `match('=')` -> `GREATER_EQUAL` or `GREATER`.

## Example

Input (`example.lox`):

```lox
<<=>>=
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
LESS < null
LESS_EQUAL <= null
GREATER > null
GREATER_EQUAL >= null
EOF  null
```

## Run the tests

```bash
python tester.py --only 8
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 8
python tester.py 8
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
