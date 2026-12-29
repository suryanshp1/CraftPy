---
order: 27
id: multiple-completions
title: Multiple completions
difficulty: hard
extension: completions
estimate: 30
concepts:
  - double-tab
  - tab-completion
  - sorting
test: test_27_multiple_completions.py
hints:
  - Separate multiple candidates with **two spaces** (`"  ".join(...)`).
  - Sort candidates alphabetically and deduplicate them.
ref_files:
  - app/main.py
---

When several commands share the same prefix and cannot be narrowed down automatically, POSIX shells follow the **double-TAB** convention: bell first, list second.

## Your task

When multiple commands match (with no longer common prefix): on the first `TAB`, ring `\x07`; on the second consecutive `TAB`, print sorted matches separated by two spaces (`  `), then reprint `$ <current_line>`.

## What you need to know

Track `last_tab_line` in your line editor. Any other keypress resets `last_tab_line = None`. When `TAB` is pressed twice on the same line, display `"  ".join(sorted_matches)` on a fresh line and redraw the prompt and current buffer underneath so the user can keep typing.

## Step by step

1. Store `last_tab_line: Optional[str] = None` in `read_line()`.
2. When `len(matches) > 1` and LCP does not extend the word: if `last_tab_line == current`, print `\n{displays}\n$ {current}` and reset `last_tab_line`; else emit `\x07` and set `last_tab_line = current`.
3. Reset `last_tab_line = None` on any non-TAB key.

## Try it yourself

```bash
python -m app.main
$ xyz_<TAB><TAB>
```

## Run the tests

```bash
python tester.py 27
```

## Common mistakes

- **Forgetting to flush after writing completion text** — raw terminal output and bell bytes (`\x07`) stall unless flushed immediately.
- **Completing builtins and forgetting `PATH` executables (or vice versa)** — deduplicate matches across builtins and executable files in `PATH`.
- **Crashing on unreadable directories in `PATH`** — skip missing or permission-denied entries when scanning executables.
