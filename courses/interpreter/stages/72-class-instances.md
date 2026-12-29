---
order: 72
id: class-instances
title: Class Instances
difficulty: medium
extension: classes
estimate: 15
concepts:
- LoxInstance
- callable class
test: test_72_class_instances.py
hints:
- You can also declare classes inside functions or pass them around as values.
- Inspect `tests/test_72_class_instances.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Make `LoxClass` implement `LoxCallable` so calling `ClassName()` creates a `LoxInstance`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Class Instances**.

### What you need to know

This stage focuses on **LoxInstance**, **callable class**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `class instances`.

## Step by step

1. Implement `LoxInstance(klass)` with a `fields: dict` and `__str__()` returning `f'{klass.name} instance'`.
2. Make `LoxClass` inherit from `LoxCallable` with `arity() -> 0` and `call() -> LoxInstance(self)`.

## Example

Input (`example.lox`):

```lox
class Bagel {}
var b = Bagel();
print b;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
Bagel instance
```

## Run the tests

```bash
python tester.py --only 72
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 72
python tester.py 72
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
