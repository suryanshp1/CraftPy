---
order: 18
id: search-multiple-files
title: Search multiple files
difficulty: medium
extension: file-search
estimate: 15
concepts:
- multi-file CLI
- output formatting
test: test_18_multiple_files.py
hints:
- Prefix each printed line with `f"{filepath}:"` when searching more than one file.
- When searching only **one** file (without `-r`), omit the filename prefix.
ref_files:
- app/main.py
---

When you pass two or more files to `grep`, it prefixes every matching line with the file
path and a colon (`filename:line`) so you know which file each match came from.

## Your task

Support multiple file paths on the command line:

```bash
python -m app.main -E "apple" fruits.txt veggies.txt
```

Output:

```text
fruits.txt:apple
veggies.txt:pineapple
```

Exit `0` if at least one file had a match, `1` if none did.

## What you need to know

Rule of thumb for filename prefixes:

- 0 files (stdin) -> no prefix
- 1 file (without `-r`) -> no prefix
- 2+ files -> `{filepath}:`

## Step by step

1. Compute `show_prefix = len(files) > 1`.
2. For each file, pass `prefix = f"{filepath}:" if show_prefix else ""`.
3. Keep `any_match` accumulating across **all** files (do not overwrite it with the last
   file's result!).

## Try it yourself

```bash
echo "apple" > fruits.txt
echo "pineapple" > veggies.txt
python -m app.main -E "apple" fruits.txt veggies.txt
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Overwriting `any_match = process_file(...)` instead of `if process_file(...): any_match = True`** —
  if file 1 matched and file 2 did not, you'd wrongly exit `1`!
- **Adding a filename prefix when only 1 file is given** — stage 16 expects plain lines.
