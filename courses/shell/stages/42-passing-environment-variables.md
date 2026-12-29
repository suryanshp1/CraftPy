---
order: 42
id: passing-environment-variables
title: Passing environment variables
difficulty: easy
extension: programmable-completion
estimate: 15
concepts:
  - complete
  - COMP_LINE
  - COMP_POINT
test: test_42_passing_environment_variables.py
hints:
  - Never mutate `os.environ` globally — always copy it with `env = dict(os.environ)`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_42_passing_environment_variables.py`.
ref_files:
  - app/main.py
---

Complex completers sometimes need the entire input line and cursor position, not just the last two words.

## Your task

Pass `COMP_LINE` (the full input line) and `COMP_POINT` (cursor offset as a decimal string) in the environment of every `-C` completer.

## What you need to know

Copy `os.environ` into a dict, set `env["COMP_LINE"] = line` and `env["COMP_POINT"] = str(len(line))`, and pass `env=env` to `subprocess.run()`.

## Step by step

1. Set `COMP_LINE` and `COMP_POINT` in a copy of `os.environ`.
2. Pass `env=env` when invoking the completer.

## Try it yourself

```bash
python -m app.main
$ complete -C ./env_comp.sh myctl
$ myctl one tw<TAB>
```

## Run the tests

```bash
python tester.py 42
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
