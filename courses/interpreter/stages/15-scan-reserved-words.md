---
order: 15
id: scan-reserved-words
title: 'Scanning: Reserved words'
difficulty: medium
extension: base
estimate: 15
concepts:
- keywords
- hash map lookup
test: test_15_scan_reserved_words.py
hints:
- Always scan the full identifier first so `orchard` becomes `IDENTIFIER orchard null`, NOT `OR` + `chard`.
- 'Keywords are case-sensitive in Lox: `AND` and `Class` are regular `IDENTIFIER` tokens.'
ref_files:
- app/scanner.py
- app/tokens.py
- app/main.py
check:
  question: In Lox, what exit code signals a compile-time (scan/parse) error vs a runtime error?
  options:
  - 65 for syntax/compile errors, 70 for runtime errors
  - 1 for syntax errors, 2 for runtime errors
  - 127 for syntax errors, 1 for runtime errors
  answer: 0
  explanation: 'Following *Crafting Interpreters* / `sysexits.h`: 65 (`EX_DATAERR`) for static/syntax
    errors and 70 (`EX_SOFTWARE`) for runtime errors.'
---

Classify the 16 Lox reserved words using a dictionary lookup after scanning the full identifier.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Reserved words**.

### What you need to know

This stage focuses on **keywords**, **hash map lookup**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `reserved words`.

## Step by step

1. Create a `KEYWORDS` dict mapping all 16 words (`and`, `class`, `else`, `false`, `for`, `fun`, `if`, `nil`, `or`, `print`, `return`, `super`, `this`, `true`, `var`, `while`) to their uppercase token types.
2. After consuming the full identifier lexeme, look it up in `KEYWORDS`; default to `IDENTIFIER`.

## Example

Input (`example.lox`):

```lox
and class if orchard
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
AND and null
CLASS class null
IF if null
IDENTIFIER orchard null
EOF  null
```

## Run the tests

```bash
python tester.py --only 15
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 15
python tester.py 15
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
