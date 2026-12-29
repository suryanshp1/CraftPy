---
order: 75
id: this-keyword
title: The 'this' keyword
difficulty: medium
extension: classes
estimate: 20
concepts:
- ThisExpr
- method binding
test: test_75_this_keyword.py
hints:
- Because `bind()` happens on property lookup (`c.taste`), saving `var fn = c.taste; fn();` still remembers
  `c` as `this`!
- Inspect `tests/test_75_this_keyword.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Bind `this` to the receiver instance whenever a method is accessed, even when stored in a callback variable.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **The 'this' keyword**.

### What you need to know

This stage focuses on **ThisExpr**, **method binding**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `this keyword`.

## Step by step

1. Add `ThisExpr(keyword)` AST node and match `TokenType.THIS` in `primary()`.
2. In `Resolver`, push a scope defining `'this': True` around every class's methods.
3. Add `LoxFunction.bind(instance)` which returns a new `LoxFunction` wrapping a closure with `'this': instance`.
4. Call `method.bind(self)` in `LoxInstance.get()`.

## Example

Input (`example.lox`):

```lox
class Cake { taste() { print this.flavor; } }
var c = Cake(); c.flavor = "chocolate"; c.taste();
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
chocolate
```

## Run the tests

```bash
python tester.py --only 75
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 75
python tester.py 75
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
