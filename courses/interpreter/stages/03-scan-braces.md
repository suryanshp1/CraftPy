---
order: 3
id: scan-braces
title: "Scanning: Braces"
difficulty: easy
extension: base
estimate: 10
concepts:
  - braces
  - single-char tokens
test: test_03_scan_braces.py
hints:
  - 'You can store single-character token mappings in a Python dict like `{"{ ": "LEFT_BRACE", ...}`
    to keep the scanner concise.'
  - Inspect `tests/test_03_scan_braces.py` and run `python -m app.main tokenize example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: Why does a scanner emit `LEFT_BRACE` and `RIGHT_BRACE` separately instead of matching
    blocks right away?
  options:
    - "Separation of concerns: the scanner produces flat tokens, and the parser handles nested
      grammar rules"
    - Lox forbids nested braces
    - Flat tokens compress better on disk
  answer: 0
  explanation: Keeping lexical scanning flat and stateless makes recursive-descent parsing dramatically simpler.
---

Recognize `{` and `}` tokens as `LEFT_BRACE` and `RIGHT_BRACE`.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Braces**.

### What you need to know

This stage focuses on **braces**, **single-char tokens**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `braces`.

## Step by step

1. Extend your character dispatch to handle `{` and `}`.
2. Emit `LEFT_BRACE { null` and `RIGHT_BRACE } null` respectively.

## Example

Input (`example.lox`):

```lox
{{}}
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
LEFT_BRACE { null
LEFT_BRACE { null
RIGHT_BRACE } null
RIGHT_BRACE } null
EOF  null
```

## Run the tests

```bash
python tester.py --only 3
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 3
python tester.py 3
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
