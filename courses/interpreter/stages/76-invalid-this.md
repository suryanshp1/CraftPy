---
order: 76
id: invalid-this
title: Invalid usages of 'this'
difficulty: medium
extension: classes
estimate: 10
concepts:
- ClassType tracking
- static error
test: test_76_invalid_this.py
hints:
- Functions defined *inside* a method DO have access to the enclosing class's `this`, so only error when
  `current_class == NONE`.
- Inspect `tests/test_76_invalid_this.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Reject `this` outside a class body (at top level or inside a standalone function) with exit code 65.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Invalid usages of 'this'**.

### What you need to know

This stage focuses on **ClassType tracking**, **static error**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `invalid this`.

## Step by step

1. Track `self.current_class` (`NONE`, `CLASS`, `SUBCLASS`) in `Resolver`.
2. When visiting `ThisExpr`, if `self.current_class == ClassType.NONE`, report `Can't use 'this' outside of a class.`.

## Example

Input (`example.lox`):

```lox
print this;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 1] Error at 'this': Can't use 'this' outside of a class.
```

## Run the tests

```bash
python tester.py --only 76
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 76
python tester.py 76
```

## Common mistakes

- **Binding `this` at call time instead of lookup time** — methods must bind `this` to the receiver instance when accessed (`instance.method`).
- **Mixing up `super` environment depth** — `super` must resolve in the superclass's enclosing scope, not the dynamic subclass instance's chain.
- **Forgetting `init` returns `this`** — calling a class's `init()` (even with bare `return;`) must return the newly created instance.
