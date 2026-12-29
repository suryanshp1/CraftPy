---
order: 82
id: inheritance-errors
title: Inheritance errors
difficulty: medium
extension: inheritance
estimate: 10
concepts:
- self-inheritance
- non-class superclass
test: test_82_inheritance_errors.py
hints:
- Make sure you distinguish exit 65 (static self-inheritance) from exit 70 (`var x = 1; class B < x {}`).
- Inspect `tests/test_82_inheritance_errors.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Reject self-inheritance at resolve time (exit 65) and non-class superclasses at runtime (exit 70).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Inheritance errors**.

### What you need to know

This stage focuses on **self-inheritance**, **non-class superclass**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `inheritance errors`.

## Step by step

1. In `Resolver`, if `stmt.superclass` has the same name as `stmt.name`, report `A class can't inherit from itself.` (exit 65).
2. In `Interpreter`, if the evaluated superclass is not a `LoxClass`, raise `LoxRuntimeError(..., 'Superclass must be a class.')` (exit 70).

## Example

Input (`example.lox`):

```lox
class Oops < Oops {}
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'Oops': A class can't inherit from itself.
```

## Run the tests

```bash
python tester.py --only 82
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 82
python tester.py 82
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
