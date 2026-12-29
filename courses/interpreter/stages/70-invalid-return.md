---
order: 70
id: invalid-return
title: Invalid Return
difficulty: easy
extension: resolving-binding
estimate: 10
concepts:
- FunctionType tracking
- top-level return
test: test_70_invalid_return.py
hints:
- Save and restore `current_function` around `_resolve_function()` so nested functions work properly.
- Inspect `tests/test_70_invalid_return.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Reject `return` statements at top-level code (exit 65).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Invalid Return**.

### What you need to know

This stage focuses on **FunctionType tracking**, **top-level return**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `invalid top level return`.

## Step by step

1. Track `self.current_function` (`NONE`, `FUNCTION`, `METHOD`, `INITIALIZER`) in `Resolver`.
2. When visiting `ReturnStmt`, if `self.current_function == FunctionType.NONE`, report `Can't return from top-level code.`.

## Example

Input (`example.lox`):

```lox
return 42;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'return': Can't return from top-level code.
```

## Run the tests

```bash
python tester.py --only 70
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 70
python tester.py 70
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
