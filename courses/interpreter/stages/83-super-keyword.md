---
order: 83
id: super-keyword
title: The super keyword
difficulty: medium
extension: inheritance
estimate: 25
concepts:
- SuperExpr
- super environment
- static dispatch
test: test_83_super_keyword.py
hints:
- Using the class's *static* `super` scope (instead of `this.klass.superclass`) prevents infinite recursion
  in 3-level hierarchies like `C < B < A`!
- Inspect `tests/test_83_super_keyword.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Implement `super.method` using a dedicated environment holding `super`, binding the superclass method to the current `this` instance.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **The super keyword**.

### What you need to know

This stage focuses on **SuperExpr**, **super environment**, **static dispatch**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `super keyword`.

## Step by step

1. Add `SuperExpr(keyword, method)` AST node and match `'super' '.' IDENTIFIER` in `primary()`.
2. In `Resolver`, for a subclass, push a scope with `'super': True` **outside** the `'this'` scope.
3. In `Interpreter`, create the matching `super` environment around the subclass's methods.
4. Evaluate `SuperExpr` by fetching `super` at `distance`, `this` at `distance - 1`, finding the method on `super`, and binding it to `this`.

## Example

Input (`example.lox`):

```lox
class A { m() { print "A"; } }
class B < A { m() { super.m(); print "B"; } }
B().m();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
A
B
```

## Run the tests

```bash
python tester.py --only 83
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 83
python tester.py 83
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
