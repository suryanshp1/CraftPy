---
order: 13
id: scan-number-literals
title: "Scanning: Number literals"
difficulty: hard
extension: base
estimate: 20
concepts:
  - numbers
  - floating-point formatting
  - two-char lookahead
test: test_13_scan_number_literals.py
hints:
  - Using `peek_next()` ensures `123.` scans as `NUMBER 123 123.0` followed by `DOT . null`.
  - In Python, `float('12.3400')` becomes `12.34` and `float('42')` becomes `42.0` — matching Lox's
    `Double.toString()`.
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: How should the scanner handle `123.` when the character after `.` is NOT a digit (e.g.,
    `123.foo`)?
  options:
    - Consume the dot as part of the number anyway
    - Do not consume the dot; emit `NUMBER 123 123.0` followed by `DOT`
    - Raise a syntax error immediately
  answer: 1
  explanation: Two-character lookahead (`peekNext`) prevents stealing the method-call dot from
    trailing identifiers.
---

Scan integer and decimal number literals and format their literal value as a floating-point string.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Number literals**.

### What you need to know

This stage focuses on **numbers**, **floating-point formatting**, **two-char lookahead**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `number literals`.

## Step by step

1. While the next character is an ASCII digit (`0`-`9`), advance.
2. If the next character is `.` AND the character after it (`peek_next()`) is a digit, consume `.` and all following digits.
3. Emit `NUMBER <lexeme> <float_literal>` where integers include `.0` (e.g., `42` -> `42.0`, `12.00` -> `12.0`).

## Example

Input (`example.lox`):

```lox
42 1234.1234
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
NUMBER 42 42.0
NUMBER 1234.1234 1234.1234
EOF  null
```

## Run the tests

```bash
python tester.py --only 13
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 13
python tester.py 13
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
