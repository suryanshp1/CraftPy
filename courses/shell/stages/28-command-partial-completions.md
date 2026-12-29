---
order: 28
id: command-partial-completions
title: Partial completions
difficulty: hard
extension: completions
estimate: 25
concepts:
  - LCP
  - partial-completion
  - tab-completion
test: test_28_partial_completions.py
hints:
  - Do NOT append a trailing space after an LCP partial completion — more characters are still
    coming.
  - Do NOT ring the bell when you successfully extended the line to the LCP.
ref_files:
  - app/main.py
---

If all matching commands start with a longer shared prefix than what the user typed (e.g. `xyz_foo` and `xyz_foobar`), the shell should fill in that shared part immediately.

## Your task

When multiple matches share a **longest common prefix (LCP)** longer than the current word, complete up to the LCP with no trailing space and no bell.

## What you need to know

Computing the LCP is straightforward: start with `prefix = items[0]`, and for each remaining item shrink `prefix = prefix[:-1]` while `not item.startswith(prefix)`. Once `len(lcp) > len(word)`, append `lcp[len(word):]` and reset `last_tab_line` so pressing `TAB` again follows normal double-TAB behavior.

## Step by step

1. Add a `longest_common_prefix(items)` helper.
2. In the `len(matches) > 1` branch, check `if len(lcp) > len(word):` first.
3. Write `lcp[len(word):]`, append to `buf`, and reset `last_tab_line = None`.

## Try it yourself

```bash
python -m app.main
$ xyz_<TAB>
```

## Run the tests

```bash
python tester.py 28
```

## Common mistakes

- **Forgetting to flush after writing completion text** — raw terminal output and bell bytes (`\x07`) stall unless flushed immediately.
- **Completing builtins and forgetting `PATH` executables (or vice versa)** — deduplicate matches across builtins and executable files in `PATH`.
- **Crashing on unreadable directories in `PATH`** — skip missing or permission-denied entries when scanning executables.
