---
order: 1
id: sliding-chunker
title: Sliding-window chunker
difficulty: very_easy
extension: base
estimate: 15
concepts:
  - Document chunking
  - Sliding windows and overlap
  - CLI argument parsing with argparse
test: test_01_sliding_chunker.py
hints:
  - Use `argparse` subparsers to accept `chunk <file> --doc-id <id> --size <N> --overlap <O>`, and
    read the file with `encoding="utf-8"`.
  - Validate `size > 0` and `0 <= overlap < size` before looping. The window step is `step = size -
    overlap`, and each slice ends at `end = min(start + size, len(text))`.
  - >-
    Break as soon as `end == len(text)` so you do not emit a redundant trailing slice completely
    contained in the previous chunk:

    ```python

    start, idx = 0, 0

    while start < len(text):
        end = min(start + size, len(text))
        chunks.append({"chunk_id": f"{doc_id}#{idx}", "doc_id": doc_id, "start": start, "end": end, "text": text[start:end]})
        if end == len(text):
            break
        start += size - overlap
        idx += 1
    ```
ref_files:
  - app/main.py
check:
  question: Why does a sliding-window chunker validate `overlap < size`?
  options:
    - Python string slicing raises a ValueError when overlap equals size
    - When `overlap >= size`, the step `size - overlap` is zero or negative, so the loop never
      advances to the end of the document
    - Overlapping characters break UTF-8 decoding
  answer: 1
  explanation: The window advances by `step = size - overlap`. If `overlap >= size`, `step <= 0`,
    causing an infinite loop or backward movement.
---

Large documents rarely fit cleanly into a retrieval index or an LLM context window. Splitting
them into fixed-size **chunks** with a small **overlap** ensures sentences that straddle a
boundary still stay intact in at least one chunk.

## Your task

Implement the `chunk` subcommand in `app/main.py`:

```bash
python -m app.main chunk <file> --doc-id <id> --size <N> --overlap <O>
```

Read `<file>` as UTF-8 text and print a JSON array of chunk objects to `stdout`:

```json
[
  {"chunk_id": "d1#0", "doc_id": "d1", "start": 0, "end": 4, "text": "abcd"},
  {"chunk_id": "d1#1", "doc_id": "d1", "start": 3, "end": 7, "text": "defg"},
  {"chunk_id": "d1#2", "doc_id": "d1", "start": 6, "end": 10, "text": "ghij"}
]
```

- `chunk_id` is `<doc_id>#<index>` starting from `0`.
- `start` is inclusive and `end` is exclusive (`text[start:end]`).
- Exit non-zero (with an error message on `stderr`) if `size <= 0`, `overlap < 0`, or `overlap >= size`.
- Return `[]` if the input file is empty.

## What you need to know

A sliding window advances by `step = size - overlap`. When `size = 4` and `overlap = 1`, `step = 3`,
producing offsets `[0:4]`, `[3:7]`, and `[6:10]` for a 10-character string.

Stop as soon as `end == len(text)`. For a 5-character string `"abcde"` with `size = 4` and
`overlap = 2`, chunk 0 covers `[0:4]` (`"abcd"`) and chunk 1 covers `[2:5]` (`"cde"`). Advancing
again to `start = 4` would emit `"e"`, which is already completely inside chunk 1.

Keep all structured output as valid JSON on `stdout` and send any diagnostic text to `stderr`
so downstream tools and tests can pipe output safely.


## Chunk overlap flow

```text
Document: [---- sentence A ----|---- sentence B ----|---- sentence C ----]
Chunk 0:  [======== size=10 ========]
Chunk 1:                     [======== size=10 ========]  (overlap=3 keeps B intact)
Chunk 2:                                          [======== size=10 ========]
```

## Step by step

1. Build an `argparse.ArgumentParser` with a `chunk` subparser accepting positional `file` and flags `--doc-id`, `--size` (`int`), and `--overlap` (`int`).
2. Read the file contents using `open(path, "r", encoding="utf-8").read()`.
3. Validate `size > 0` and `0 <= overlap < size`; on failure, print an error to `stderr` and `sys.exit(2)`.
4. If the text is empty, print `[]` and return.
5. Loop from `start = 0`, slicing `text[start:end]` where `end = min(start + size, len(text))`, appending each chunk dictionary, breaking when `end == len(text)`, and incrementing `start` by `size - overlap`.
6. Print `json.dumps(chunks)`.

## Try it yourself

```bash
printf "abcdefghij" > /tmp/sample.txt
python -m app.main chunk /tmp/sample.txt --doc-id d1 --size 4 --overlap 1
python -m app.main chunk /tmp/sample.txt --doc-id d1 --size 4 --overlap 0
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Emitting a redundant tail chunk** — forgetting `if end == len(text): break` creates extra trailing chunks whose characters already appeared inside the previous slice.
- **Returning `0` on invalid arguments** — when `--overlap >= --size` or `--size <= 0`, you must exit with a non-zero status code rather than returning an empty list.
- **Printing debug text to `stdout`** — stray `print()` calls break JSON parsing in the tester. Always use `file=sys.stderr` for diagnostics.
