---
order: 29
id: file-completion
title: File completion
difficulty: medium
extension: filename-completion
estimate: 20
concepts:
  - filename-completion
  - os.listdir
test: test_29_file_completion.py
hints:
  - A line ending in a space (like `cat `) is in argument position with empty `word = ""`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_29_file_completion.py`.
ref_files:
  - app/main.py
---

Command completion handles the first word on the line. Every word after that defaults to **filename completion** in the current directory.

## Your task

After a command and space (e.g. `cat foo<TAB>`), complete matching filenames in the current working directory with a trailing space.

## What you need to know

Determine whether the cursor is on the first word (command position) or an argument position. When in argument position (and no programmable completion is registered), list `os.listdir(".")`, filter by `entry.startswith(prefix)`, and skip hidden dotfiles unless `prefix` starts with `"."`.

## Step by step

1. Add `_split_completion_context(line)` to distinguish command position from argument position.
2. Add `_complete_filenames(word)` that lists the directory and filters entries matching `base_prefix`.
3. Append a trailing space on a unique file match.

## Try it yourself

```bash
python -m app.main
$ cat read<TAB>
```

## Run the tests

```bash
python tester.py 29
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
