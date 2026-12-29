---
order: 79
id: class-hierarchy
title: Class Hierarchy
difficulty: medium
extension: inheritance
estimate: 15
concepts:
- subclass syntax
- superclass link
test: test_79_class_hierarchy.py
hints:
- The superclass is parsed as a `Variable` node so the resolver resolves it just like any identifier.
- Inspect `tests/test_79_class_hierarchy.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Parse `class Sub < Super { ... }` inheritance syntax and store the superclass reference on `LoxClass`.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Class Hierarchy**.

### What you need to know

This stage focuses on **subclass syntax**, **superclass link**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `class hierarchy`.

## Step by step

1. In `_class_declaration()`, check `if self._match(TokenType.LESS)` and parse a superclass `Variable`.
2. Evaluate the superclass expression at runtime and pass it into `LoxClass(name, superclass, methods)`.

## Example

Input (`example.lox`):

```lox
class A {}
class B < A {}
print B;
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
python tester.py --only 79
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 79
python tester.py 79
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
