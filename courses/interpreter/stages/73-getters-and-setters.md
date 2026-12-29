---
order: 73
id: getters-and-setters
title: Getters & Setters
difficulty: medium
extension: classes
estimate: 20
concepts:
- Get
- SetExpr
- instance fields
test: test_73_getters_and_setters.py
hints:
- Setting a property returns the assigned value, so `print b.x = 5;` prints `5`.
- Inspect `tests/test_73_getters_and_setters.py` and run `python -m app.main run example.lox` on the smallest
  failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Implement dynamic instance property reads (`obj.name`) and writes (`obj.name = value`).

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Getters & Setters**.

### What you need to know

This stage focuses on **Get**, **SetExpr**, **instance fields**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `getters and setters`.

## Step by step

1. Add `Get(obj, name)` and `SetExpr(obj, name, value)` AST nodes.
2. In `call()`, match `.` followed by `IDENTIFIER` to build `Get`.
3. In `assignment()`, convert a `Get` left-hand side into `SetExpr`.
4. Error with exit 70 if reading/writing a property on a non-instance or reading an undefined property.

## Example

Input (`example.lox`):

```lox
class Box {}
var b = Box();
b.val = 42;
print b.val;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
42
```

## Run the tests

```bash
python tester.py --only 73
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 73
python tester.py 73
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
