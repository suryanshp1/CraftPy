---
order: 56
id: for-statements
title: For statements
difficulty: medium
extension: control-flow
estimate: 20
concepts:
  - desugaring
  - for loop
  - AST transformation
test: test_56_for_statements.py
hints:
  - Desugaring means your interpreter and resolver don't even need a `ForStmt` node!
  - Wrapping `initializer` in its own `Block` scopes `var i` to the loop.
ref_files:
  - app/interpreter.py
  - app/parser.py
  - app/main.py
---

Parse `for (init; cond; inc) body` by desugaring it into `WhileStmt` and `Block` nodes.

## Your task

Extend your **statement execution, scoping, and runtime semantics (`app/interpreter.py` / `app/resolver.py`)** so `python -m app.main run <file.lox>` passes **For statements**.

### What you need to know

This stage focuses on **desugaring**, **for loop**, **AST transformation**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `for loop`.

## Step by step

1. Parse the optional initializer (`;`, `varDecl`, or `exprStmt`).
2. Parse the optional condition followed by `;`.
3. Parse the optional increment followed by `)`.
4. Desugar from inside out: append `increment` to `body`, default missing `condition` to `Literal(True)`, wrap in `WhileStmt`, and prepend `initializer` inside a `Block`.

## Example

Input (`example.lox`):

```lox
for (var i = 0; i < 3; i = i + 1) print i;
```

Command:

```bash
python -m app.main run example.lox
```

Expected output:

```text
0
1
2
```

## Run the tests

```bash
python tester.py --only 56
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main run example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 56
python tester.py 56
```

## Common mistakes

- **Mutating an outer scope instead of shadowing** — blocks create a new child `Environment(enclosing=current)` and restore the previous environment in a `try ... finally`.
- **Exit code mismatch** — static/parse errors exit **`65`**; runtime errors (like undefined variables) exit **`70`**.
- **Forgetting `try ... finally` when restoring environments** — if a runtime error or return unwinds out of a block, the enclosing environment must stay intact.
