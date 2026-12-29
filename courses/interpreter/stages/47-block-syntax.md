---
order: 47
id: block-syntax
title: Block syntax
difficulty: medium
extension: statements-and-state
estimate: 15
concepts:
  - Block stmt
  - nested blocks
  - parse errors
test: test_47_block_syntax.py
hints:
  - Always restore `self.environment = previous` in a `finally` clause so exceptions (errors or
    `return`) never corrupt the active scope.
  - Inspect `tests/test_47_block_syntax.py` and run `python -m app.main run example.lox` on the
    smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse and execute brace-delimited blocks `{ ... }` containing zero or more declarations.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Block syntax**.

### What you need to know

This stage focuses on **Block stmt**, **nested blocks**, **parse errors**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `block syntax`.

## Step by step

1. Add `Block(statements)` AST node.
2. Parse `block -> '{' declaration* '}'` and ensure `RIGHT_BRACE` is consumed (else exit 65).
3. Execute a block inside a fresh `Environment(enclosing=self.environment)` and restore `self.environment` in a `finally` block.

## Example

Input (`example.lox`):

```lox
{ print "inside"; }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
inside
```

## Run the tests

```bash
python tester.py --only 47
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 47
python tester.py 47
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
