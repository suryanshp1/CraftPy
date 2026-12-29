---
order: 69
id: variable-redeclaration
title: Variable Redeclaration
difficulty: medium
extension: resolving-binding
estimate: 10
concepts:
- duplicate local variable
- static error
test: test_69_variable_redeclaration.py
hints:
- Global top-level redeclaration (`var a = 1; var a = 2;`) stays allowed because `self.scopes` is empty
  at top level.
- Inspect `tests/test_69_variable_redeclaration.py` and run `python -m app.main run example.lox` on the
  smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/resolver.py
- app/interpreter.py
---

Disallow declaring two variables with the same name in the same local scope (exit 65).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Variable Redeclaration**.

### What you need to know

This stage focuses on **duplicate local variable**, **static error**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `local redeclaration error`.

## Step by step

1. In `Resolver._declare(name)`, if `name.lexeme in self.scopes[-1]`, report `Already a variable with this name in this scope.`.

## Example

Input (`example.lox`):

```lox
{ var a = "first"; var a = "second"; }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'a': Already a variable with this name in this scope.
```

## Run the tests

```bash
python tester.py --only 69
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 69
python tester.py 69
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
