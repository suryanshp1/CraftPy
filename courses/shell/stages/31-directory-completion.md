---
order: 31
id: directory-completion
title: Directory completion
difficulty: easy
extension: filename-completion
estimate: 10
concepts:
  - filename-completion
  - directories
test: test_31_directory_completion.py
hints:
  - Omitting the trailing space lets the user press `TAB` again immediately to descend into the
    directory.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_31_directory_completion.py`.
ref_files:
  - app/main.py
---

When a filename completion matches a directory, appending a space would get in the way of typing the next path segment. Directories should end with `/` instead.

## Your task

If a unique match is a directory, complete it with a trailing `/` and NO trailing space.

## What you need to know

Test `os.path.isdir(os.path.join(search_dir, entry))`. For directories set `suffix = ""` and append `"/"` to the completion name; for files leave `suffix = " "`.

## Step by step

1. Check `os.path.isdir(full_path)` for each entry.
2. Return `(dir_prefix + entry + "/", entry + "/", "")` for directories.

## Try it yourself

```bash
python -m app.main
$ cd my_d<TAB>
```

## Run the tests

```bash
python tester.py 31
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
