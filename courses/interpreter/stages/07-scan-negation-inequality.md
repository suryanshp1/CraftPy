---
order: 7
id: scan-negation-inequality
title: "Scanning: Negation & inequality operators"
difficulty: medium
extension: base
estimate: 10
concepts:
  - lookahead
  - BANG
  - BANG_EQUAL
test: test_07_scan_negation_inequality.py
hints:
  - Reuse the exact same `match('=')` helper you built for `=` and `==`.
  - Inspect `tests/test_07_scan_negation_inequality.py` and run `python -m app.main tokenize
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: If the source contains `!!x`, what token sequence should your scanner emit?
  options:
    - "`BANG_EQUAL x`"
    - "`BANG BANG IDENTIFIER(x)`"
    - A lexical error
  answer: 1
  explanation: Lookahead sees the next char after `!` is `!` (not `=`), so each `!` emits an
    independent `BANG` token.
---

Distinguish `!` (`BANG`) from `!=` (`BANG_EQUAL`).

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Negation & inequality operators**.

### What you need to know

This stage focuses on **lookahead**, **BANG**, **BANG_EQUAL**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `negation and inequality`.

## Step by step

1. When scanning `!`, call `match('=')`.
2. Emit `BANG_EQUAL != null` if matched, otherwise `BANG ! null`.

## Example

Input (`example.lox`):

```lox
!!===
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
BANG ! null
BANG_EQUAL != null
EQUAL_EQUAL == null
EOF  null
```

## Run the tests

```bash
python tester.py --only 7
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 7
python tester.py 7
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
