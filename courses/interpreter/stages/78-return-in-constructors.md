---
order: 78
id: return-in-constructors
title: Return within constructors
difficulty: medium
extension: classes
estimate: 15
concepts:
- initializer return rules
- static error
test: test_78_return_in_constructors.py
hints:
- Returning even `return nil;` counts as returning a value in Lox and must exit 65!
- Inspect `tests/test_78_return_in_constructors.py` and run `python -m app.main run example.lox` on the
  smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Disallow returning a value from `init` (exit 65), while allowing empty `return;` which still yields `this`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Return within constructors**.

### What you need to know

This stage focuses on **initializer return rules**, **static error**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `return in constructors`.

## Step by step

1. In `Resolver`, pass `FunctionType.INITIALIZER` when resolving a method named `init`.
2. In `ReturnStmt`, if `stmt.value is not None` and `self.current_function == FunctionType.INITIALIZER`, report `Can't return a value from an initializer.`.
3. In `LoxFunction.call()`, when catching `ReturnSignal`, if `self.is_initializer`, return `self.closure.get_at(0, 'this')`.

## Example

Input (`example.lox`):

```lox
class Foo { init() { return 1; } }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'return': Can't return a value from an initializer.
```

## Run the tests

```bash
python tester.py --only 78
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 78
python tester.py 78
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
