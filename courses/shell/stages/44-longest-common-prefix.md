---
order: 44
id: longest-common-prefix
title: Longest common prefix
difficulty: medium
extension: programmable-completion
estimate: 15
concepts:
  - complete
  - LCP
test: test_44_longest_common_prefix.py
hints:
  - No trailing space after partial LCP completion.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_44_longest_common_prefix.py`.
ref_files:
  - app/main.py
---

Multiple candidates from a custom completer should also complete up to their longest common prefix on the first `TAB`.

## Your task

When a completer returns multiple candidates sharing an LCP longer than the current word, complete to the LCP with no trailing space.

## What you need to know

Reusing `longest_common_prefix()` in the shared `TAB` handler handles this automatically for `-C` and `-W` specs.

## Step by step

1. Verify `myctl d<TAB>` completes `myctl dep` when candidates are `deploy-dev` and `deploy-prod`.

## Try it yourself

```bash
python -m app.main
$ complete -C ./lcp.sh myctl
$ myctl d<TAB>
```

## Run the tests

```bash
python tester.py 44
```

## Common mistakes

- **Mutating global completions across commands** — store `complete` specs keyed by exact command name and look up the active command (first token).
- **Skipping fallback order** — run matching `-F`/`-W`/action specs first and respect deduplication/sorting before displaying candidates.
- **Leaking stderr or hanging when running completion helpers** — bound helper output and preserve the original prompt buffer if no candidates match.
