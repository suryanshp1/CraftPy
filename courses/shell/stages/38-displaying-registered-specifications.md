---
order: 38
id: displaying-registered-specifications
title: Displaying registered specifications
difficulty: medium
extension: programmable-completion
estimate: 15
concepts:
  - complete
  - display
test: test_38_displaying_registered_specifications.py
hints:
  - Sort command names with `sorted(self.completions)` for deterministic output.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_38_displaying_registered_specifications.py`.
ref_files:
  - app/main.py
---

Users need a way to inspect which completion specs are currently registered.

## Your task

Make `complete` (no args), `complete -p`, and `complete -p <name>` display registered specs sorted by command name.

## What you need to know

Bash formats `-C` specs as `complete -C <completer> <name>` and `-W` specs as `complete -W '<words>' <name>` — which means the output can even be copy-pasted back into a shell!

## Step by step

1. Write a helper `_format_completion_spec(name, spec)`.
2. Print sorted specs for `complete` / `complete -p` with no names.
3. Print the requested spec(s) for `complete -p <name>`.

## Try it yourself

```bash
python -m app.main
$ complete -C mycomp git
$ complete -p git
```

## Run the tests

```bash
python tester.py 38
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
