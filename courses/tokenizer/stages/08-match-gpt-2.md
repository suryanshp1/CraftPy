---
order: 8
id: match-gpt-2
title: Match GPT-2
difficulty: hard
extension: base
estimate: 35
concepts:
  - GPT-2 byte encoder
  - vocab.bpe
  - encoder.json
  - byte-level BPE
test: test_08_match_gpt2.py
hints:
  - Start by implementing GPT-2's `bytes_to_unicode()` function so every byte `0..255` maps to a
    unique printable, non-whitespace Unicode character (for example space `0x20` becomes `Ġ`,
    newline `0x0A` becomes `Ċ`).
  - When reading `merges.bpe`, skip the first line if it starts with `#version:`, ignore blank
    lines, and assign each `<first> <second>` line its priority rank (`0, 1, 2, ...`).
  - Split the text using Stage 7's `GPT2_SPLIT_RE`. Run BPE merges *inside each chunk independently*
    — never merge across chunk boundaries.
  - Map each final merged symbol string through `vocab[token]` from `vocab.json` to produce the
    integer token IDs.
ref_files:
  - app/main.py
check:
  question: Why does GPT-2 map raw bytes `0..255` through `bytes_to_unicode()` instead of storing raw
    control bytes in `vocab.json`?
  options:
    - To give every possible byte a unique, printable, whitespace-free Unicode symbol so JSON/text
      files remain clean and lossless
    - To halve vocabulary size
    - To translate text into English
  answer: 0
  explanation: Bijective byte mapping avoids invisible control characters and newlines breaking
    merge/vocab serialization while remaining 100% lossless.
---

Everything comes together in the final stage. You are about to implement the **exact
byte-level BPE algorithm** that powers GPT-2.

## Your task

Handle the `gpt2-encode` subcommand:

```bash
python -m app.main gpt2-encode <vocab.json> <merges.bpe> <text>
```

- `<vocab.json>` uses GPT-2's `encoder.json` format: a JSON object mapping each token string
  to its integer ID (`{"!": 0, ..., "Ġworld": 265}`).
- `<merges.bpe>` uses GPT-2's `vocab.bpe` format: an optional `#version: 0.2` header line
  followed by one space-separated merge pair per line, in priority order:
  ```text
  #version: 0.2
  H e
  l l
  He ll
  Hell o
  ```
- Print the resulting token IDs separated by single spaces.

## Why does GPT-2 use `bytes_to_unicode()`?

Remember how `vocab.bpe` separates the two parts of a merge pair with a **space** (`" "`)?
If a token *contained* a real space (`0x20`) or newline (`0x0A`), parsing `vocab.bpe` would
break!

GPT-2 solved this with an invertible 1-to-1 lookup table mapping all 256 byte values to
printable, whitespace-free Unicode characters:

- Printable ASCII (`!`..`~`) and printable Latin-1 (`¡`..`¬`, `®`..`ÿ`) map to themselves.
- Every other byte (control characters, space `0x20`, newline `0x0A`, soft hyphen, etc.)
  gets shifted up to Unicode code points starting at `256` (`Ā`, `ā`, ...):
  - space (`32`) → `Ġ` (`U+0120`)
  - newline (`10`) → `Ċ` (`U+010A`)

```python
def bytes_to_unicode() -> dict[int, str]:
    bs = (
        list(range(ord("!"), ord("~") + 1))
        + list(range(ord("¡"), ord("¬") + 1))
        + list(range(ord("®"), ord("ÿ") + 1))
    )
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, (chr(c) for c in cs)))
```

That's why GPT-2 vocabulary files are full of tokens like `Ġthe`, `Ġworld`, and `ĊĊ`!

## The full GPT-2 encoding pipeline

For an input string `text`:

1. **Pre-tokenize**: split `text` into chunks with `GPT2_SPLIT_RE` (Stage 7).
2. **Byte-encode each chunk**: convert `chunk.encode("utf-8")` bytes through
   `bytes_to_unicode()` into a list of single-character symbol strings.
3. **Apply BPE merges within the chunk**: repeatedly find the adjacent symbol pair
   `(sym[i], sym[i + 1])` with the **lowest rank** in `merges.bpe`. If no pair is present,
   stop. Merge every non-overlapping left-to-right occurrence by concatenating
   `first + second`.
4. **Look up IDs**: replace each remaining symbol string `token` with `vocab[token]`.
5. **Flatten**: collect all IDs across all chunks in order and print them space-separated.

## How this compares to real GPT-2

You just built the **exact same algorithm** shipped in OpenAI's GPT-2! The only two
differences between your program and `tiktoken.get_encoding("gpt2")` are:

1. **Regex engine**: real GPT-2 uses the third-party `regex` library for full Unicode
   property classes (`\p{L}`, `\p{N}`), whereas your program uses stdlib `re` so it runs with
   zero external dependencies.
2. **Model files**: real GPT-2 ships precomputed `encoder.json` (50,257 entries: 256 byte
   tokens + 50,000 merges + 1 `<|endoftext|>` special token) and `vocab.bpe` (50,000 merge
   rules), whereas our local test suite generates compact self-contained fixtures in the exact
   same format.

## Try it yourself

Run all 8 stages against your implementation:

```bash
python tester.py --all
```

Congratulations — you built a working BPE tokenizer from raw bytes all the way to GPT-2's
encoder using nothing but the Python standard library!

## Common mistakes

- **Splitting on characters instead of UTF-8 bytes** — always convert text via `text.encode("utf-8")` first so multi-byte characters work consistently.
- **Applying merges out of order** — during `encode()`, apply the lowest-index learned merge first, not the most frequent pair in the new input.
