---
order: 43
id: multiple-completer-candidates
title: Multiple completer candidates
difficulty: easy
extension: programmable-completion
estimate: 15
concepts:
  - complete
  - double-tab
  - sorting
test: test_43_multiple_completer_candidates.py
hints:
  - Use `sorted({ln.strip("\r") for ln in cp.stdout.splitlines() if ln.strip()})`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_43_multiple_completer_candidates.py`.
ref_files:
  - app/main.py
---

When a completer returns several candidates with no longer common prefix, use the familiar double-TAB listing.

## Your task

Handle multiple `-C` completer candidates: deduplicate and sort; ring `\x07` on the first `TAB`, print sorted candidates separated by two spaces and redraw `$ <line>` on the second `TAB`.

## What you need to know

Because your line editor already handles `len(matches) > 1` generically, `_complete_programmable()` just needs to return `sorted(set(candidates))`.

## Step by step

1. Sort and deduplicate lines emitted by the completer.
2. Verify double-TAB lists them separated by two spaces and reprints `$ <line>`.

## Try it yourself

```bash
python -m app.main
$ complete -C ./multi.sh myctl
$ myctl <TAB><TAB>
```

## Run the tests

```bash
python tester.py 43
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
