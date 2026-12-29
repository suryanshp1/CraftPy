---
order: 33
id: multiple-matches
title: Multiple matches
difficulty: hard
extension: filename-completion
estimate: 25
concepts:
  - filename-completion
  - double-tab
test: test_33_multiple_matches.py
hints:
  - When completing `sub/f`, the listing shows `foo.txt  fun/` (basenames), not `sub/foo.txt`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_33_multiple_matches.py`.
ref_files:
  - app/main.py
---

When multiple files or directories match, use the same double-TAB behavior: bell first, then list sorted basenames (with `/` on directories) separated by two spaces.

## Your task

Display multiple matching filenames on double-TAB, appending `/` to directories and reprinting `$ <current_line>`.

## What you need to know

Keep each match as a tuple `(full_text, display_text, suffix)`. For nested paths like `sub/a.txt` and `sub/b/`, `full_text` is `sub/a.txt` while `display_text` is `a.txt` and `b/` — exactly like Bash!

## Step by step

1. Display `m[1]` (the basename, with trailing `/` for directories) on double-TAB.
2. Keep entries sorted alphabetically and separated by two spaces.

## Try it yourself

```bash
python -m app.main
$ ls item_<TAB><TAB>
```

## Run the tests

```bash
python tester.py 33
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
