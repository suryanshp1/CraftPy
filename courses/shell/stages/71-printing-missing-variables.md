---
order: 71
id: printing-missing-variables
title: Printing missing variables
difficulty: easy
extension: parameter-expansion
estimate: 10
concepts:
  - declare
  - error-handling
test: test_71_printing_missing_variables.py
hints:
  - "Match the exact message format: `declare: <name>: not found`."
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_71_printing_missing_variables.py`.
ref_files:
  - app/main.py
---

Querying an unset variable with `declare -p <name>` should tell the user it was not found.

## Your task

If `declare -p <name>` refers to a variable not stored in `self.variables`, print `declare: <name>: not found` to stderr.

## What you need to know

Clear diagnostics mirror Bash's behavior and match what you already built for `complete -p`.

## Step by step

1. Handle `args[0] == "-p"` inside `_builtin_declare`.
2. Write `f"declare: {name}: not found\n"` to `err` when `name not in self.variables`.

## Try it yourself

```bash
python -m app.main
$ declare -p missing_var
```

## Run the tests

```bash
python tester.py 71
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
