---
order: 67
id: identifier-resolution
title: Identifier Resolution
difficulty: hard
extension: resolving-binding
estimate: 25
concepts:
- static resolver
- lexical depth
- closure bug fix
test: test_67_identifier_resolution.py
hints:
- Use `@dataclass(eq=False)` on AST nodes so every expression node has unique identity when used as a
  dictionary key in `locals`.
- Without static resolution, declaring `var a = 'block';` after `fun show()` wrongly changes what `show()`
  prints on the second call.
ref_files:
- app/interpreter.py
- app/parser.py
- app/main.py
---

Add a static `Resolver` pass between parsing and interpreting that computes each local variable's exact lexical scope depth.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **Identifier Resolution**.

### What you need to know

This stage focuses on **static resolver**, **lexical depth**, **closure bug fix**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `static identifier resolution`.

## Step by step

1. Implement `Resolver` with a stack of scope dicts (`list[dict[str, bool]]`).
2. Record `locals[expr] = distance` (number of hops up the environment chain) for every local `Variable` and `Assign` node.
3. In `Interpreter`, look up/assign via `environment.get_at(distance, name)` / `assign_at()` when resolved, else use `self.globals`.

## Example

Input (`example.lox`):

```lox
var a = "global";
{ fun show() { print a; } show(); var a = "block"; show(); }
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
global
global
```

## Run the tests

```bash
python tester.py --only 67
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 67
python tester.py 67
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks and functions create a new `Environment(enclosing=current)`; only reassignment updates an existing binding.
- **Exit code mismatch** — static/parse/resolver errors exit **`65`**; runtime errors exit **`70`**.
- **Skipping resolver depth lookup** — closures capture lexical environments, so reading a variable via a dynamic chain breaks nested recursion/shadowing.
