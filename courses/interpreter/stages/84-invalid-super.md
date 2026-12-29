---
order: 84
id: invalid-super
title: Invalid Usages of the super Keyword
difficulty: medium
extension: inheritance
estimate: 15
concepts:
- super validation
- static error
- undefined super method
test: test_84_invalid_super.py
hints:
- Also ensure syntax errors like `super;` (missing `.method`) fail with exit 65.
- Inspect `tests/test_84_invalid_super.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Reject `super` outside a class or in a class without a superclass (exit 65), and reject missing superclass methods at runtime (exit 70).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Invalid Usages of the super Keyword**.

### What you need to know

This stage focuses on **super validation**, **static error**, **undefined super method**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `invalid super`.

## Step by step

1. In `Resolver`, when visiting `SuperExpr`:
2. If `current_class == ClassType.NONE`, report `Can't use 'super' outside of a class.` (exit 65).
3. Else if `current_class != ClassType.SUBCLASS`, report `Can't use 'super' in a class with no superclass.` (exit 65).
4. In `Interpreter`, if `superclass.find_method(name)` is `None`, raise `LoxRuntimeError` (`Undefined property`, exit 70).

## Example

Input (`example.lox`):

```lox
super.foo();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'super': Can't use 'super' outside of a class.
```

## Run the tests

```bash
python tester.py --only 84
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 84
python tester.py 84
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
