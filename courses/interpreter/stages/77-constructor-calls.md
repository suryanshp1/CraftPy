---
order: 77
id: constructor-calls
title: Constructor calls
difficulty: medium
extension: classes
estimate: 15
concepts:
- init method
- constructor arity
test: test_77_constructor_calls.py
hints:
- Even if someone explicitly writes `var res = f.init(99);`, `init` must return `f` (`this`).
- Inspect `tests/test_77_constructor_calls.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Automatically invoke `init(...)` when instantiating a class, and make `LoxClass.arity()` match `init`'s arity.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Constructor calls**.

### What you need to know

This stage focuses on **init method**, **constructor arity**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `constructors`.

## Step by step

1. Mark methods named `"init"` with `is_initializer=True`.
2. In `LoxClass.arity()`, return `init.arity()` if `init` exists, else 0.
3. In `LoxClass.call()`, construct `instance`, call `init.bind(instance).call(interpreter, arguments)` if present, and return `instance`.
4. Ensure calling `obj.init()` directly also returns `this`.

## Example

Input (`example.lox`):

```lox
class Foo { init(x) { this.x = x; } }
print Foo(7).x;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
7
```

## Run the tests

```bash
python tester.py --only 77
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 77
python tester.py 77
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
