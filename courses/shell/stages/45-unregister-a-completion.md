---
order: 45
id: unregister-a-completion
title: Unregister a completion
difficulty: easy
extension: programmable-completion
estimate: 10
concepts:
  - complete
  - unregister
test: test_45_unregister_a_completion.py
hints:
  - "After `complete -r myctl`, `complete -p myctl` should print `complete: myctl: no completion
    specification`."
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_45_unregister_a_completion.py`.
ref_files:
  - app/main.py
---

Users should also be able to remove a completion specification when they no longer want it.

## Your task

Implement `complete -r <name>` to unregister the spec for `<name>`. Report `complete: <name>: no completion specification` if it was not registered.

## What you need to know

Removing the entry from `self.completions` causes subsequent `TAB` presses for `<name>` to fall back to default filename completion.

## Step by step

1. Handle `args[0] == "-r"` in `_builtin_complete`.
2. Delete each name from `self.completions` if present; otherwise print the missing-spec error to stderr.

## Try it yourself

```bash
python -m app.main
$ complete -r myctl
$ complete -p myctl
```

## Run the tests

```bash
python tester.py 45
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
