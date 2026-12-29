---
order: 39
id: single-completion
title: Single completion
difficulty: medium
extension: programmable-completion
estimate: 25
concepts:
  - complete
  - subprocess
  - tab-completion
test: test_39_single_completion.py
hints:
  - Resolve relative/PATH completers using `find_executable(completer)`.
  - Remember to strip trailing `\r` and skip empty lines.
ref_files:
  - app/main.py
---

Now wire registered `-C <completer>` programs into your TAB completion engine so a single returned candidate completes automatically.

## Your task

When pressing `TAB` on an argument to a command with a `-C` spec, execute the completer and read candidates one per line from its stdout. If there is one candidate, complete the current word with a trailing space.

## What you need to know

In `get_completions()`, check `self.completions.get(cmd_name)` BEFORE falling back to filename completion. Execute the completer with `subprocess.run(..., capture_output=True, text=True)` and collect non-empty stripped lines.

## Step by step

1. Look up `spec = self.completions.get(cmd_name)` when not in command position.
2. Run the completer executable and split `cp.stdout.splitlines()`.
3. Return `[(c, c, " ") for c in candidates]`.

## Try it yourself

```bash
python -m app.main
$ complete -C ./comp.sh mycmd
$ mycmd <TAB>
```

## Run the tests

```bash
python tester.py 39
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
