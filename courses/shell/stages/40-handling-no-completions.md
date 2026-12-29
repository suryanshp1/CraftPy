---
order: 40
id: handling-no-completions
title: Handling no completions
difficulty: easy
extension: programmable-completion
estimate: 10
concepts:
  - complete
  - bell
test: test_40_handling_no_completions.py
hints:
  - Filter out blank lines with `if ln.strip()`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_40_handling_no_completions.py`.
ref_files:
  - app/main.py
---

When a custom completer prints nothing, the shell should fall back to ringing the terminal bell without modifying the input line.

## Your task

If a `-C` completer produces zero candidates, emit `\x07` and leave the input line unchanged.

## What you need to know

Returning `[]` from `_complete_programmable()` triggers the exact same bell handling as missing command or filename completions.

## Step by step

1. Ensure empty stdout from the completer yields `[]`, NOT `[""]`.
2. Verify it does NOT fall back to filename completion when a `-C` spec is registered.

## Try it yourself

```bash
python -m app.main
$ complete -C ./empty.sh mycmd
$ mycmd x<TAB>
```

## Run the tests

```bash
python tester.py 40
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
