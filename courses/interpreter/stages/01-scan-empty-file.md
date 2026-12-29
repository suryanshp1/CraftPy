---
order: 1
id: scan-empty-file
title: 'Scanning: Empty file'
difficulty: very_easy
extension: base
estimate: 10
concepts:
- lexical analysis
- EOF token
- CLI
test: test_01_scan_empty_file.py
hints:
- The token output format is `<TYPE> <LEXEME> <LITERAL>`. For `EOF`, the lexeme is `""` and the literal
  is `null`, producing `EOF  null`.
- Always emit `EOF  null` even when the input file is completely empty.
ref_files:
- app/scanner.py
- app/tokens.py
- app/main.py
check:
  question: Why does the Lox scanner always emit `EOF  null` at the end, even for an empty file?
  options:
  - To force an error on empty files
  - So the parser has an explicit sentinel token to stop safely without bounds checks everywhere
  - Because Python requires non-empty lists
  answer: 1
  explanation: An explicit `EOF` token simplifies parser loops (`while not is_at_end()`) and keeps error
    reporting uniform.
---

Implement the `tokenize` CLI subcommand and emit the end-of-file token `EOF  null` for an empty `.lox` file.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Empty file**.

### What you need to know

This stage focuses on **lexical analysis**, **EOF token**, **CLI**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `empty file`.

## Step by step

1. Read `command = sys.argv[1]` and `filename = sys.argv[2]`.
2. Support `command == "tokenize"` and read the file as UTF-8 text.
3. Always print `EOF  null` as the final line (notice the two spaces because `EOF` has an empty lexeme).

## Example

Input (`example.lox`):

```lox
(empty file)
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
EOF  null
```

## Run the tests

```bash
python tester.py --only 1
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 1
python tester.py 1
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
