---
order: 12
id: scan-string-literals
title: "Scanning: String literals"
difficulty: hard
extension: base
estimate: 20
concepts:
  - strings
  - multi-line literals
  - unterminated string
test: test_12_scan_string_literals.py
hints:
  - Lox does **not** support backslash escape sequences like `\"` or `\n` inside strings.
  - The lexeme includes the surrounding quotes, while the literal value strips them.
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: For the Lox string literal `"hello"`, what are the token’s `lexeme` and `literal`?
  options:
    - 'lexeme: `"hello"` (with quotes), literal: `hello` (unquoted)'
    - 'lexeme: `hello`, literal: `"hello"`'
    - Both include quotes
  answer: 0
  explanation: Lexeme preserves the exact source slice while literal stores the decoded runtime string value.
---

Scan double-quoted string literals (including multi-line strings) and report unterminated strings with exit code 65.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: String literals**.

### What you need to know

This stage focuses on **strings**, **multi-line literals**, **unterminated string**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `string literals`.

## Step by step

1. When encountering `"`, advance until the closing `"` or EOF, incrementing `line` on any `\n` inside.
2. If EOF is reached before a closing `"`, report `[line {line}] Error: Unterminated string.` to `stderr`.
3. Otherwise consume the closing `"` and emit `STRING "{value}" {value}`.

## Example

Input (`example.lox`):

```lox
"foo baz"
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
STRING "foo baz" foo baz
EOF  null
```

## Run the tests

```bash
python tester.py --only 12
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 12
python tester.py 12
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
