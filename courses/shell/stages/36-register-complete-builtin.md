---
order: 36
id: register-complete-builtin
title: Register complete builtin
difficulty: easy
extension: programmable-completion
estimate: 20
concepts:
  - complete
  - builtins
  - programmable-completion
test: test_36_register_complete_builtin.py
hints:
  - A single `complete -C tool cmd1 cmd2` can register the spec for multiple command names.
  - Remember to support `-W "word1 word2"` as well.
ref_files:
  - app/main.py
---

Tools like `git` and `docker` have custom subcommands that filenames cannot guess. The `complete` builtin lets users register custom completion specs per command.

## Your task

Add `complete` to `BUILTINS` and store specs registered with `complete -C <completer> <cmd>` or `complete -W "<words>" <cmd>`.

## What you need to know

Store specifications in a dictionary `self.completions: dict[str, dict[str, str]]` keyed by command name. Adding `complete` to `BUILTINS` ensures `type complete` reports `complete is a shell builtin`.

## Step by step

1. Add `"complete"` to `BUILTINS`.
2. Parse `-C <completer>` and `-W <words>` flags followed by one or more command names.
3. Save the spec in `self.completions[name]`.

## Try it yourself

```bash
python -m app.main
$ type complete
$ complete -C /path/to/comp mycmd
```

## Run the tests

```bash
python tester.py 36
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
