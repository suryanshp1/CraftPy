---
order: 32
id: filename-missing-completions
title: Missing completions
difficulty: easy
extension: filename-completion
estimate: 10
concepts:
  - filename-completion
  - bell
test: test_32_missing_completions.py
hints:
  - Make sure `os.listdir` errors (`OSError`) return `[]` rather than printing a traceback.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_32_missing_completions.py`.
ref_files:
  - app/main.py
---

Just like command completion, a missing filename match should leave the input unchanged and ring the terminal bell (`\x07`).

## Your task

Ring `\x07` when filename completion finds zero matching files or directories.

## What you need to know

Because your `read_line()` already rings `\x07` when `get_completions()` returns `[]`, this works automatically as long as `_complete_filenames()` returns `[]` on missing directories or non-matching prefixes.

## Step by step

1. Verify `_complete_filenames()` returns `[]` for missing prefixes and non-existent parent dirs.

## Try it yourself

```bash
python -m app.main
$ cat missing_xyz<TAB>
```

## Run the tests

```bash
python tester.py 32
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
