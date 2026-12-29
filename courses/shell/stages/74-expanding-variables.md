---
order: 74
id: expanding-variables
title: Expanding variables
difficulty: hard
extension: parameter-expansion
estimate: 30
concepts:
  - parameter-expansion
  - tokenizer
  - quoting
test: test_74_expanding_variables.py
hints:
  - Inside single quotes `'...'`, `$NAME` must stay literal `$NAME`.
  - Checking `self.variables` before `os.environ` lets shell variables shadow environment variables.
ref_files:
  - app/main.py
---

The payoff for storing variables is **parameter expansion**: whenever `$VAR` appears outside single quotes, replace it with the variable's value!

## Your task

Expand `$VAR` outside quotes and inside double quotes `"..."` (checking `self.variables` first, then `os.environ`). Do NOT expand inside single quotes `'...'`, and honor `\$` escaping.

## What you need to know

Doing expansion inside the tokenizer handles quoting rules naturally: `in_single` skips `$`, `in_double` checks `\$` first and otherwise expands `$`, and unquoted mode expands `$` (after checking `\$`). Match `[A-Za-z_][A-Za-z0-9_]*` after `$`; leave standalone `$` (like `echo $`) literal.

## Step by step

1. Write `get_var(name)` returning `self.variables[name]` or `os.environ.get(name, "")`.
2. Write `_expand_dollar(line, i)` to parse `$VAR`.
3. Call `_expand_dollar` in unquoted and `in_double` branches, NOT in `in_single`.

## Try it yourself

```bash
python -m app.main
$ declare NAME=Alice
$ echo "Hi $NAME" '$NAME' \$NAME
```

## Run the tests

```bash
python tester.py 74
```

## Common mistakes

- **Expanding variables inside single quotes** — expand `$VAR` and `${VAR}` unquoted and inside double quotes, never inside single quotes.
- **Accepting invalid variable names in `declare`** — identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$`; reject invalid names cleanly.
- **Crashing on unset variables** — missing variables expand to the empty string `""` rather than raising `KeyError`.
