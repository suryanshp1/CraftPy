---
order: 71
id: class-declarations
title: Class Declarations
difficulty: medium
extension: classes
estimate: 15
concepts:
- ClassStmt
- LoxClass
test: test_71_class_declarations.py
hints:
- Notice that in Lox, methods inside a class body do **not** use the `fun` keyword.
- Inspect `tests/test_71_class_declarations.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Parse `class Name { ... }` declarations and represent classes as first-class `LoxClass` objects.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Class Declarations**.

### What you need to know

This stage focuses on **ClassStmt**, **LoxClass**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `class declarations`.

## Step by step

1. Add `ClassStmt(name, superclass, methods)` AST node.
2. Parse `'class' IDENTIFIER '{' function* '}'` inside `declaration()`.
3. Define `LoxClass` whose `__str__()` returns its class name.

## Example

Input (`example.lox`):

```lox
class DevonshireCream {}
print DevonshireCream;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
DevonshireCream
```

## Run the tests

```bash
python tester.py --only 71
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 71
python tester.py 71
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
