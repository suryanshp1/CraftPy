---
order: 58
id: native-functions
title: Native functions
difficulty: medium
extension: functions
estimate: 20
concepts:
  - LoxCallable
  - Call AST
  - clock()
test: test_58_native_functions.py
hints:
  - Keep the closing `paren` token on `Call` so runtime errors report the right line number.
  - Remember `print clock;` prints `<native fn>`.
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Add function call syntax (`callee(args...)`), a `LoxCallable` interface, and the built-in `clock()` native function.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Native functions**.

### What you need to know

This stage focuses on **LoxCallable**, **Call AST**, **clock()**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `native clock`.

## Step by step

1. Add `Call(callee, paren, arguments)` AST node.
2. Add `call -> primary ( '(' arguments? ')' )*` to your parser.
3. Define `LoxCallable` with `arity()` and `call(interpreter, arguments)`.
4. Pre-define `clock` in `self.globals` returning `time.time()` with arity 0.

## Example

Input (`example.lox`):

```lox
print clock() > 0;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
true
```

## Run the tests

```bash
python tester.py --only 58
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 58
python tester.py 58
```

## Common mistakes

- **Not validating arity before calling** — calling a function with the wrong number of arguments must raise a runtime error (exit **`70`**).
- **Mutating global state during closure capture** — capture the defining environment when the function is declared, not when it is called.
- **Leaking internal return exceptions** — catch the return unwind signal at the function boundary so `return` exits only the current call frame.
