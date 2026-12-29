---
order: 6
id: decode
title: Decode
difficulty: medium
extension: base
estimate: 20
concepts:
  - vocabulary table
  - UTF-8 decoding
  - lossless round-trip
  - errors="replace"
test: test_06_decode.py
hints:
  - "Start with the base byte vocabulary: `vocab = {i: bytes([i]) for i in range(256)}`."
  - "Replay the merges in order to fill in the merged tokens: `vocab[new_id] = vocab[a] + vocab[b]`."
  - Concatenate `b"".join(vocab[i] for i in ids)` and decode with `.decode("utf-8",
    errors="replace")`.
  - 'Write the exact UTF-8 bytes without adding a trailing newline:
    `sys.stdout.buffer.write(decoded.encode("utf-8"))`.'
ref_files:
  - app/main.py
check:
  question: Why does `decode()` pass `errors="replace"` when decoding concatenated UTF-8 bytes?
  options:
    - A single arbitrary token ID might contain only a partial multi-byte UTF-8 sequence (like half
      an emoji)
    - ASCII cannot be decoded in strict mode
    - Python 3 dropped UTF-8 support
  answer: 0
  explanation: Byte-level BPE can emit incomplete UTF-8 slices mid-generation; `errors="replace"`
    emits `` instead of crashing.
---

A tokenizer is only useful if you can turn a model's output token IDs back into readable
text. In this stage you build the decoder and verify full **lossless round-tripping**:
`decode(encode(text)) == text`.

## Your task

Handle the `decode` subcommand:

```bash
python -m app.main decode <merges.json> <ids...>
```

Load `"merges"` from `<merges.json>`, convert each integer token ID back to its byte
sequence, concatenate all bytes, decode as UTF-8, and write the **exact** string to `stdout`
with **no extra trailing newline**.

If no IDs are passed, output nothing (0 bytes).

## Handling invalid UTF-8 safely

Because a single emoji like `😀` spans 4 bytes (`240 159 152 128`), a language model can
occasionally emit an invalid or truncated byte sequence — for example, a lone `255`.

In Python, calling `b"\xff".decode("utf-8")` raises `UnicodeDecodeError` and crashes your
program. Passing `errors="replace"` substitutes the Unicode replacement character (`�`, `U+FFFD`) instead — matching production tokenizers like `tiktoken` and Hugging Face
`tokenizers`.

## Why no trailing newline?

If you used `print(decoded)`:

- decoding `"hi"` would output `"hi\n"` (3 bytes instead of 2),
- round-tripping text that ends with `\n` would turn it into `\n\n`.

Writing directly with:

```python
sys.stdout.buffer.write(decoded.encode("utf-8"))
sys.stdout.buffer.flush()
```

preserves the exact characters (and handles Unicode safely on every platform).

## Step by step

1. Build `vocab = {i: bytes([i]) for i in range(256)}`.
2. For each `[a, b, new_id]` in `merges`, set `vocab[new_id] = vocab[a] + vocab[b]`.
3. Join `raw = b"".join(vocab[i] for i in ids)`.
4. Decode `decoded = raw.decode("utf-8", errors="replace")`.
5. Write `decoded.encode("utf-8")` to `sys.stdout.buffer`.

## Try it yourself

```bash
python -m app.main decode /tmp/merges.json 258 100 258 97 99
# aaabdaaabac

python -m app.main decode /tmp/merges.json 255
# �
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `print(decoded)`** — adds an unwanted `\n` at the end. Use `print(decoded, end="")`
  or `sys.stdout.buffer.write(...)`.
- **Decoding each token separately** — **never** do `"".join(vocab[i].decode("utf-8") for i in ids)`.
  A multi-byte UTF-8 character like `😀` can be split across two token IDs! Always concatenate
  the raw `bytes` first, and call `.decode("utf-8", errors="replace")` **once** at the end.
- **Rebuilding `vocab` in reverse order** — replay merges in forward order so `vocab[a]` and
  `vocab[b]` are always defined before `vocab[new_id]`.
