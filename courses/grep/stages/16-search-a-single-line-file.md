---
order: 16
id: search-a-single-line-file
title: Search a single-line file
difficulty: medium
extension: file-search
estimate: 15
concepts:
- CLI arguments
- file I/O
- stdout
test: test_16_single_line_file.py
hints:
- After `-E <pattern>`, any remaining positional arguments are file paths.
- Read the file line by line and write each matching line followed by `\n` to `sys.stdout`.
ref_files:
- app/main.py
---

So far your grep has only read from `stdin`. Real grep usually searches files passed on the
command line and prints matching lines to `stdout`.

## Your task

When a file path is provided after `-E <pattern>`:

```bash
python -m app.main -E "ban" fruits.txt
```

Read that file, print every matching line to `stdout`, and exit `0` if at least one line
matched or `1` otherwise. Keep reading from `stdin` when no file paths are given.

## What you need to know

Parse CLI options cleanly in a loop over `sys.argv[1:]` (instead of assuming `sys.argv[1]`
is always `-E`). That prepares you for `-r`, `-o`, and `--color=...` arriving in any order.

Strip the line terminator with `f.read().splitlines()` so anchors like `$` work cleanly, and
re-emit `\n` when printing matches.

## Step by step

1. Parse `-E <pattern>` and collect remaining positional arguments into `paths`.
2. If `paths` is empty, read `sys.stdin.read().splitlines()`.
3. Otherwise open each file with `encoding="utf-8"` and search its lines.
4. Print matching lines to `sys.stdout`.

## Try it yourself

```bash
echo "banana" > fruits.txt
python -m app.main -E "ban" fruits.txt
# prints: banana
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to print the matching line** — exiting `0` is no longer enough when searching
  files.
- **Crashing on missing files** — catch `OSError`, print a message to `sys.stderr`, and exit
  with code `2`.
