---
order: 30
id: highlight-multiple-matches
title: Highlight multiple matches
difficulty: easy
extension: highlighting
estimate: 10
concepts:
- span reconstruction
- ANSI escape codes
test: test_30_highlight_multiple.py
hints:
- Track a `cursor = 0` index while walking `spans = find_all_matches(ast, line)`.
- Append `line[cursor:start]`, then `HIGHLIGHT_START + line[start:end] + HIGHLIGHT_END`, then set `cursor
  = end`; finish with `line[cursor:]`.
ref_files:
- app/main.py
---

When a line contains multiple matches, **every** non-overlapping match must be highlighted —
without shifting indexes by mistake after inserting escape codes!

## Your task

Highlight all non-overlapping matches on a line when `--color=always` is set:

```text
cat and cat and cat
-> \x1b[01;31mcat\x1b[m and \x1b[01;31mcat\x1b[m and \x1b[01;31mcat\x1b[m
```

## What you need to know

Building the output string from a list of parts using original `spans` avoids index-drift
bugs entirely:

```python
def highlight_line(line: str, spans: list[tuple[int, int]]) -> str:
    parts = []
    cursor = 0
    for start, end in spans:
        if end == start:
            continue
        parts.append(line[cursor:start])
        parts.append("\x1b[01;31m" + line[start:end] + "\x1b[m")
        cursor = end
    parts.append(line[cursor:])
    return "".join(parts)
```

## Step by step

1. Implement `highlight_line(line, spans)`.
2. Pass the spans returned by `find_all_matches(ast, line)`.
3. Skip zero-length spans (`end == start`) so you don't emit empty escape sequences.

## Try it yourself

```bash
echo "cat and cat and cat" | python -m app.main --color=always -E "cat"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `line.replace()`** — that breaks regexes like `\d+` where different substrings match
  on the same line!
- **Inserting escape codes directly into `line` in a loop** — later span offsets become stale.
