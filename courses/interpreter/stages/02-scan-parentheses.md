---
order: 2
id: scan-parentheses
title: "Scanning: Parentheses"
difficulty: medium
extension: base
estimate: 15
concepts:
  - scanner loop
  - single-char tokens
  - parentheses
test: test_02_scan_parentheses.py
hints:
  - Keep a `Scanner` class or helper function with `start`, `current`, and `line` fields — you will
    extend it over the next 13 stages.
  - Each line of output must be printed in the exact order tokens appear in the file.
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: For a single-character token like `(`, what is the literal value printed in Lox token output?
  options:
    - "`(`"
    - "`null`"
    - "`0`"
  answer: 1
  explanation: Only strings and numbers carry runtime literal values; punctuation tokens emit `null`
    as their literal column.
---

Walk through the source string character by character and emit `LEFT_PAREN` and `RIGHT_PAREN` tokens.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Parentheses**.

### What you need to know

This stage focuses on **scanner loop**, **single-char tokens**, **parentheses**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `parentheses`.

## Step by step

1. Track a cursor index `current` starting at 0.
2. For `(`, emit `LEFT_PAREN ( null`; for `)`, emit `RIGHT_PAREN ) null`.
3. After the loop finishes, emit `EOF  null`.

## Example

Input (`example.lox`):

```lox
(()
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
LEFT_PAREN ( null
LEFT_PAREN ( null
RIGHT_PAREN ) null
EOF  null
```

## Run the tests

```bash
python tester.py --only 2
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 2
python tester.py 2
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
