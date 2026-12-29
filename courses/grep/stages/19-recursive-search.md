---
order: 19
id: recursive-search
title: Recursive search
difficulty: hard
extension: file-search
estimate: 25
concepts:
- directory traversal
- os.walk
- flags
test: test_19_recursive_search.py
hints:
- Use `os.walk(path)` to visit every nested file under a directory when `-r` is passed.
- With `-r`, always prefix matching lines with `{filepath}:` even if only one file is found inside the
  directory.
ref_files:
- app/main.py
---

The `-r` flag tells grep to walk directories recursively and search every file inside them.

## Your task

Support `-r` (before or after `-E <pattern>`):

```bash
python -m app.main -r -E "apple" dir
```

Walk every subdirectory under `dir`, print matching lines prefixed with `{filepath}:`, and
exit `0` if at least one match was found or `1` otherwise.

## What you need to know

Python's `os.walk()` yields `(root, dirs, files)` for every directory in the tree. Sorting
`dirs` and `names` gives deterministic output order:

```python
for root, dirs, names in os.walk(p):
    dirs.sort()
    for name in sorted(names):
        files.append(os.path.join(root, name))
```

Also handle `-r` properly in your prefix rule: `show_prefix = recursive or len(files) > 1`.

## Step by step

1. Accept `-r` in your CLI flag parser (any position before the file list).
2. In `collect_files(paths, recursive)`, expand directories with `os.walk()` when
   `recursive` is `True`; raise an error (exit `2`) if a directory is passed without `-r`.
3. Prefix every matching line with `f"{filepath}:"` when `recursive` is `True`.

## Try it yourself

```bash
mkdir -p dir/nested
echo "apple pie" > dir/a.txt
echo "green apple" > dir/nested/c.txt
python -m app.main -r -E "apple" dir
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Only accepting `-E` as `sys.argv[1]`** — `-r` frequently comes before `-E`.
- **Omitting the path prefix when a directory contains only 1 file** — with `-r`, GNU grep
  still prints `dir/file.txt:line`.
