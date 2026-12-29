---
order: 81
id: overriding-methods
title: Overriding Methods
difficulty: medium
extension: inheritance
estimate: 10
concepts:
- method overriding
- polymorphism
test: test_81_overriding_methods.py
hints:
- Calling `A().m()` must still invoke `A`'s original method.
- Inspect `tests/test_81_overriding_methods.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Verify subclass methods override superclass methods with the same name without modifying the superclass.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Overriding Methods**.

### What you need to know

This stage focuses on **method overriding**, **polymorphism**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `overriding methods`.

## Step by step

1. Because `find_method()` checks `self.methods` before `self.superclass`, subclass overrides take precedence automatically.

## Example

Input (`example.lox`):

```lox
class A { m() { print "A"; } }
class B < A { m() { print "B"; } }
B().m();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
B
```

## Run the tests

```bash
python tester.py --only 81
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 81
python tester.py 81
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
