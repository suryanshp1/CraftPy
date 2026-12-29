---
order: 30
id: nested-file-completion
title: Nested file completion
difficulty: medium
extension: filename-completion
estimate: 20
concepts:
  - filename-completion
  - paths
test: test_30_nested_file_completion.py
hints:
  - Check `os.path.isdir(search_dir)` first so invalid paths return `[]` instead of crashing.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_30_nested_file_completion.py`.
ref_files:
  - app/main.py
---

Files often live inside subdirectories. Filename completion should split on the last `/` so nested paths like `sub/deep/fi<TAB>` complete seamlessly.

## Your task

Support completing files inside nested relative or absolute directories (e.g. `dir/sub/fi<TAB>` -> `dir/sub/file.txt `).

## What you need to know

When `"/" in word`, use `dir_part, base_prefix = word.rsplit("/", 1)`. Search `dir_part or "/"`, filter entries by `base_prefix`, and prepend `dir_part + "/"` to the completed text.

## Step by step

1. Split `word` on the rightmost `/`.
2. List `search_dir = dir_part if dir_part else "/"`.
3. Return `full = dir_prefix + entry` so the suffix appended to the line matches `base_prefix`.

## Try it yourself

```bash
python -m app.main
$ cat a/b/fi<TAB>
```

## Run the tests

```bash
python tester.py 30
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
