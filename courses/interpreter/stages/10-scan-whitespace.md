---
order: 10
id: scan-whitespace
title: "Scanning: Whitespace"
difficulty: medium
extension: base
estimate: 10
concepts:
  - whitespace
  - newlines
  - line counting
test: test_10_scan_whitespace.py
hints:
  - Even though whitespace produces no tokens, accurate `line` tracking is essential for error
    messages in the next stage.
  - Inspect `tests/test_10_scan_whitespace.py` and run `python -m app.main tokenize example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: Which characters are ignored as whitespace while still tracking line numbers accurately?
  options:
    - Space, `\r`, `\t` are skipped; `\n` is skipped AND increments `line`
    - All whitespace increments `line`
    - Tabs throw lexical errors
  answer: 0
  explanation: Only `\n` advances the line number; skipping spaces, tabs, and carriage returns keeps
    column parsing clean.
---

Ignore spaces, tabs, and carriage returns, and increment `line` on every newline `\n`.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Whitespace**.

### What you need to know

This stage focuses on **whitespace**, **newlines**, **line counting**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `whitespace`.

## Step by step

1. Do nothing for `' '`, `'\r'`, and `'\t'`.
2. On `'\n'`, increment `self.line += 1`.

## Example

Input (`example.lox`):

```lox
(	
 )
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
LEFT_PAREN ( null
RIGHT_PAREN ) null
EOF  null
```

## Run the tests

```bash
python tester.py --only 10
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 10
python tester.py 10
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
