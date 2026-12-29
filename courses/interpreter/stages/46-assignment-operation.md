---
order: 46
id: assignment-operation
title: Assignment operation
difficulty: medium
extension: statements-and-state
estimate: 15
concepts:
  - Assign expr
  - right associativity
  - l-values
test: test_46_assignment_operation.py
hints:
  - Invalid assignment targets like `a + b = c;` must emit a syntax error (exit 65).
  - Chained assignment `a = b = 3` works because `assignment()` calls itself recursively on the
    right-hand side.
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse and evaluate variable assignment expressions (`name = expr`), returning the assigned value.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Assignment operation**.

### What you need to know

This stage focuses on **Assign expr**, **right associativity**, **l-values**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `assignment`.

## Step by step

1. Add `Assign(name, value)` AST node.
2. Parse `assignment -> IDENTIFIER '=' assignment | equality` (right-associative).
3. In `Environment.assign(name, value)`, update the variable if defined (or walk enclosing scopes); else raise `LoxRuntimeError`.
4. Return the assigned value from evaluating `Assign`.

## Example

Input (`example.lox`):

```lox
var a = 1;
var b = 2;
print a = b = 3;
print a;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
3
3
```

## Run the tests

```bash
python tester.py --only 46
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 46
python tester.py 46
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
