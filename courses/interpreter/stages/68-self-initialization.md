---
order: 68
id: self-initialization
title: Self Initialization
difficulty: medium
extension: resolving-binding
estimate: 15
concepts:
- two-phase binding
- declared vs defined
test: test_68_self_initialization.py
hints:
- Top-level global variables are not pushed to `scopes`, so `var a = a;` inside a block errors while global
  lookup remains dynamic.
- Inspect `tests/test_68_self_initialization.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Reject local variables that reference themselves inside their own initializer (exit 65).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Self Initialization**.

### What you need to know

This stage focuses on **two-phase binding**, **declared vs defined**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `self initialization error`.

## Step by step

1. In `Resolver`, split variable binding into `_declare(name)` (`scope[name] = False`) and `_define(name)` (`scope[name] = True`).
2. Resolve the initializer between `_declare` and `_define`.
3. When resolving a `Variable`, if `self.scopes[-1].get(name.lexeme) is False`, report a compile error (exit 65).

## Example

Input (`example.lox`):

```lox
var a = "outer";
{ var a = a; }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
[line 2] Error at 'a': Can't read local variable in its own initializer.
```

## Run the tests

```bash
python tester.py --only 68
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 68
python tester.py 68
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
