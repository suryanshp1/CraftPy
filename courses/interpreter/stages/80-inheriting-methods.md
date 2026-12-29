---
order: 80
id: inheriting-methods
title: Inheriting Methods
difficulty: medium
extension: inheritance
estimate: 15
concepts:
- method lookup chain
- inheritance
test: test_80_inheriting_methods.py
hints:
- Multi-level inheritance (`C < B < A`) and inherited `init` constructors work automatically with recursion!
- Inspect `tests/test_80_inheriting_methods.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Walk the superclass chain in `LoxClass.find_method()` so subclasses inherit methods (and constructors).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Inheriting Methods**.

### What you need to know

This stage focuses on **method lookup chain**, **inheritance**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `inheriting methods`.

## Step by step

1. In `LoxClass.find_method(name)`, return `self.methods[name]` if present, otherwise recurse into `self.superclass.find_method(name)`.

## Example

Input (`example.lox`):

```lox
class A { hi() { print "hi"; } }
class B < A {}
B().hi();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
hi
```

## Run the tests

```bash
python tester.py --only 80
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 80
python tester.py 80
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
