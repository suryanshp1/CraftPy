---
order: 37
id: printing-missing-specifications
title: Printing missing specifications
difficulty: easy
extension: programmable-completion
estimate: 10
concepts:
  - complete
  - error-handling
test: test_37_printing_missing_specifications.py
hints:
  - "Match the exact message format: `complete: <name>: no completion specification`."
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_37_printing_missing_specifications.py`.
ref_files:
  - app/main.py
---

When querying a command that has no completion specification registered, `complete -p <cmd>` should report a clear error message.

## Your task

If `complete -p <name>` is run for an unregistered command, print `complete: <name>: no completion specification` to stderr.

## What you need to know

Explicit errors make debugging completion scripts much easier than silently printing nothing.

## Step by step

1. In `_builtin_complete`, handle `args[0] == "-p"`.
2. If `name not in self.completions`, write `f"complete: {name}: no completion specification\n"` to `err`.

## Try it yourself

```bash
python -m app.main
$ complete -p unknown_cmd
```

## Run the tests

```bash
python tester.py 37
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
