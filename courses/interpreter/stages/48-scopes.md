---
order: 48
id: scopes
title: Scopes
difficulty: medium
extension: statements-and-state
estimate: 20
concepts:
  - lexical scoping
  - shadowing
  - environment chain
test: test_48_scopes.py
hints:
  - A new `var a = ...;` inside a block creates a binding in the inner scope; `a = ...;` without
    `var` updates the nearest enclosing binding.
  - Inspect `tests/test_48_scopes.py` and run `python -m app.main run example.lox` on the smallest
    failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/resolver.py
  - app/interpreter.py
---

Support lexical variable shadowing and enclosing scope lookup/mutation across nested blocks.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Scopes**.

### What you need to know

This stage focuses on **lexical scoping**, **shadowing**, **environment chain**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `scopes and shadowing`.

## Step by step

1. Chain each block's `Environment` to its `enclosing` parent.
2. In `get()` and `assign()`, walk `self.enclosing` if the name is not in the current scope.
3. Verify shadowing leaves the outer variable untouched, while assigning an outer variable mutates it.

## Example

Input (`example.lox`):

```lox
var a = "global";
{ var a = "local"; print a; }
print a;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
local
global
```

## Run the tests

```bash
python tester.py --only 48
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 48
python tester.py 48
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
