---
order: 74
id: instance-methods
title: Instance Methods
difficulty: medium
extension: classes
estimate: 20
concepts:
- methods
- method dispatch
test: test_74_instance_methods.py
hints:
- Fields shadow methods if both share the same name because `self.fields` is checked first.
- Inspect `tests/test_74_instance_methods.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Attach methods declared inside a class body to `LoxClass` and look them up on instances.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Instance Methods**.

### What you need to know

This stage focuses on **methods**, **method dispatch**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `instance methods`.

## Step by step

1. In `ClassStmt` execution, wrap each method AST node in a `LoxFunction` and store it in `klass.methods`.
2. In `LoxInstance.get(name)`, check `self.fields` first, then `self.klass.find_method(name.lexeme)`.

## Example

Input (`example.lox`):

```lox
class Bacon { eat() { print "Crunch!"; } }
Bacon().eat();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
Crunch!
```

## Run the tests

```bash
python tester.py --only 74
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 74
python tester.py 74
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
