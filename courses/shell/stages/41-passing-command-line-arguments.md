---
order: 41
id: passing-command-line-arguments
title: Passing command-line arguments
difficulty: easy
extension: programmable-completion
estimate: 15
concepts:
  - complete
  - argv
  - context
test: test_41_passing_command_line_arguments.py
hints:
  - For `myctl ` (trailing space), `$1=myctl`, `$2=""`, `$3=myctl`.
  - For `myctl foo b`, `$1=myctl`, `$2=b`, `$3=foo`.
ref_files:
  - app/main.py
---

A completer script needs to know *what* command is being completed, *what* prefix the user typed, and *what* word came right before it.

## Your task

Invoke `-C` completers with 3 positional arguments: `<command_name> <current_word> <previous_word>`.

## What you need to know

This matches Bash's exact `-C` convention (`$1` = command name, `$2` = word being completed, `$3` = preceding word). When completing the very first argument after `cmd`, `prev_word` is `cmd` itself.

## Step by step

1. Return `cmd_name`, `word`, and `prev_word` from `_split_completion_context(line)`.
2. Pass `[completer, cmd_name, word, prev_word]` to `subprocess.run()`.

## Try it yourself

```bash
python -m app.main
$ complete -C ./show_args.sh myctl
$ myctl prev cur<TAB>
```

## Run the tests

```bash
python tester.py 41
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
