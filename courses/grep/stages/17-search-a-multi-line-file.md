---
order: 17
id: search-a-multi-line-file
title: Search a multi-line file
difficulty: medium
extension: file-search
estimate: 15
concepts:
- line iteration
- anchors
- stdout
test: test_17_multi_line_file.py
hints:
- Iterate through every line with `for line in f.read().splitlines():` and do **not** stop after the first
  match.
- Track a boolean `any_match = False` across the whole file so you exit `0` if at least one line matched.
ref_files:
- app/main.py
---

A file can contain thousands of lines. Grep tests your regex against **each line
individually**, printing every line that matches in the order it appears.

## Your task

Search all lines of a multi-line file, print every matching line (and skip non-matching
lines), and exit `0` if at least one line matched or `1` if none did.

## What you need to know

Anchors `^` and `$` apply **per line**, not to the whole file buffer. Splitting with
`.splitlines()` ensures every line is tested cleanly with no trailing `\n`.

## Step by step

1. Loop over all lines in the file.
2. Print every line where your matcher finds a match.
3. Set `any_match = True` whenever a line matches, and exit `0 if any_match else 1` at the
   end.

## Try it yourself

```bash
printf "banana\napple\nblueberry\napricot\n" > items.txt
python -m app.main -E '^ap' items.txt
# apple
# apricot
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Returning immediately after the first match** — you must inspect every line and print all
  matches.
- **Matching across the entire file string** — `^ap` would miss `"apricot"` on line 4!
