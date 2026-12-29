---
order: 73
id: validating-variable-names
title: Validating variable names
difficulty: easy
extension: parameter-expansion
estimate: 10
concepts:
  - declare
  - validation
  - regex
test: test_73_validating_variable_names.py
hints:
  - Check invalid names both with `=` (`declare 1a=x`) and without `=` (`declare 1a`).
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_73_validating_variable_names.py`.
ref_files:
  - app/main.py
---

POSIX shell identifiers can only contain letters, digits, and underscores, and cannot start with a digit.

## Your task

Validate variable names against `^[A-Za-z_][A-Za-z0-9_]*$`. Reject invalid names with `declare: '<arg>': not a valid identifier` on stderr.

## What you need to know

Names like `1bad`, `foo-bar`, or empty `=val` would be ambiguous during `$VAR` expansion, so validating them at declaration time catches bugs early.

## Step by step

1. Compile `VAR_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")`.
2. Reject any name failing `VAR_NAME_RE.match(name)` without modifying `self.variables`.

## Try it yourself

```bash
python -m app.main
$ declare 1invalid=foo
$ declare bad-name=bar
```

## Run the tests

```bash
python tester.py 73
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
