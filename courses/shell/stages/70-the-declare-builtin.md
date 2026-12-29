---
order: 70
id: the-declare-builtin
title: The declare builtin
difficulty: easy
extension: parameter-expansion
estimate: 10
concepts:
  - declare
  - builtins
  - variables
test: test_70_the_declare_builtin.py
hints:
  - Start with `declare` as a no-op when called without arguments; you'll populate it in the next
    stages.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_70_the_declare_builtin.py`.
ref_files:
  - app/main.py
---

Shells let you store values in named **shell variables** and substitute them later. The `declare` builtin manages those variables.

## Your task

Add `declare` to `BUILTINS` and initialize a `self.variables: dict[str, str]` dictionary on your shell.

## What you need to know

Adding `declare` to `BUILTINS` ensures `type declare` prints `declare is a shell builtin`. Unlike `os.environ`, shell variables live inside your shell process unless explicitly exported.

## Step by step

1. Add `"declare"` to `BUILTINS`.
2. Initialize `self.variables = {}` in `Shell.__init__()`.

## Try it yourself

```bash
python -m app.main
$ type declare
```

## Run the tests

```bash
python tester.py 70
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
