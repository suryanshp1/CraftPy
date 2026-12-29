---
order: 75
id: expansion-with-braces
title: Expansion with braces
difficulty: medium
extension: parameter-expansion
estimate: 15
concepts:
  - parameter-expansion
  - braces
test: test_75_expansion_with_braces.py
hints:
  - Remember to handle both unquoted `${VAR}` and double-quoted `"${VAR}"` — and leave `'${VAR}'`
    literal!
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_75_expansion_with_braces.py`.
ref_files:
  - app/main.py
---

What if you want to immediately follow a variable's value with letters, like `${GREETING}s`? Without braces, `$GREETINGs` looks for the wrong variable name!

## Your task

Support braced parameter expansion `${VAR}` everywhere `$VAR` is expanded.

## What you need to know

Inside `_expand_dollar(line, i)`, if `line[i + 1] == "{"`, find the matching `"}"` and look up the substring between them with `self.get_var(name)`.

## Step by step

1. In `_expand_dollar()`, add a branch for `nxt == "{"`.
2. Find `end = line.find("}", i + 2)` and return `(self.get_var(line[i + 2:end]), end + 1)`.

## Try it yourself

```bash
python -m app.main
$ declare FRUIT=apple
$ echo ${FRUIT}pie
```

## Run the tests

```bash
python tester.py 75
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
