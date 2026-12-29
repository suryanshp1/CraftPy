---
order: 72
id: storing-shell-variables
title: Storing shell variables
difficulty: medium
extension: parameter-expansion
estimate: 15
concepts:
  - declare
  - variables
  - key-value
test: test_72_storing_shell_variables.py
hints:
  - Use `split("=", 1)` so `declare OPT=a=b` stores `a=b` instead of raising an error.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_72_storing_shell_variables.py`.
ref_files:
  - app/main.py
---

Now make `declare name=value` actually store variables and `declare -p` display them.

## Your task

Support `declare name=value` to store a variable and `declare -p name` (or `declare` / `declare -p`) to print `declare -- name="value"`.

## What you need to know

Splitting on only the **first** `=` (`arg.split("=", 1)`) allows values themselves to contain `=` (like URLs or base64 strings!).

## Step by step

1. For each arg containing `=`, split with `arg.split("=", 1)` and store in `self.variables`.
2. For `declare -p name`, print `f'declare -- {name}="{val}"'`.
3. For bare `declare` or `declare -p`, print all stored variables sorted by name.

## Try it yourself

```bash
python -m app.main
$ declare GREETING="hello world"
$ declare -p GREETING
```

## Run the tests

```bash
python tester.py 72
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
