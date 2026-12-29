---
order: 76
id: expanding-empty-variables
title: Expanding empty variables
difficulty: easy
extension: parameter-expansion
estimate: 10
concepts:
  - parameter-expansion
  - empty
test: test_76_expanding_empty_variables.py
hints:
  - Make sure `has_token = True` is set when encountering `$` so `echo "${UNSET}"` and `echo
    a${UNSET}b` behave cleanly.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_76_expanding_empty_variables.py`.
ref_files:
  - app/main.py
---

By default in POSIX shells, referencing an unset variable expands to the empty string `""` instead of crashing or keeping `$MISSING` literal.

## Your task

Ensure unset `$MISSING` and `${MISSING}` expand cleanly to an empty string.

## What you need to know

Your `get_var()` already returns `os.environ.get(name, "")`, which defaults to `""`. Double-check that `echo a${MISSING}b` outputs `ab` and `echo $MISSING` prints an empty line without errors.

## Step by step

1. Verify `echo a${NO_SUCH_VAR}b` prints `ab`.
2. Verify `echo $NO_SUCH_VAR` prints a blank line and returns to `$ `.

## Try it yourself

```bash
python -m app.main
$ echo a${UNSET}b
$ echo $UNSET
```

## Run the tests

```bash
python tester.py 76
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
