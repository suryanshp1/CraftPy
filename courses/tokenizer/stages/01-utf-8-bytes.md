---
order: 1
id: utf-8-bytes
title: UTF-8 bytes
difficulty: very_easy
extension: base
estimate: 15
concepts:
- UTF-8
- bytes vs str
- CLI subcommands
test: test_01_utf8_bytes.py
hints:
- In Python, `text.encode("utf-8")` returns a `bytes` object. Iterating over a `bytes` object yields integers
  from 0 to 255.
- 'Convert each integer to a string and join them with spaces: `" ".join(str(b) for b in text.encode("utf-8"))`.'
- "```python\nimport sys\n\nif len(sys.argv) >= 3 and sys.argv[1] == \"bytes\":\n    text = sys.argv[2]\n\
  \    print(\" \".join(str(b) for b in text.encode(\"utf-8\")))\n    return\n```"
ref_files:
- app/main.py
check:
  question: Why does GPT-style BPE start from raw UTF-8 bytes (0–255) instead of Unicode characters?
  options:
  - UTF-8 bytes are always shorter than characters
  - A fixed 256-byte base vocabulary guarantees zero unknown `<UNK>` tokens for any text
  - Python strings cannot be indexed
  answer: 1
  explanation: Any valid UTF-8 string (emojis, CJK, symbols) decomposes cleanly into bytes 0–255, eliminating
    out-of-vocabulary failures.
---

Language models don't see letters, words, or emojis — they see **numbers**. Before we can
group common patterns into tokens, we need a lossless way to turn *any* string of text into
a list of integers. **UTF-8 bytes** give us exactly that: a fixed starting alphabet of
256 integers (`0` through `255`).

## Your task

Handle the `bytes` subcommand:

```bash
python -m app.main bytes <text>
```

Encode `<text>` as UTF-8 and print its byte values separated by single spaces.

- `"hello"` → `104 101 108 108 111`
- `"café"` → `99 97 102 195 169`
- `"😀"` → `240 159 152 128`
- `""` → empty output (nothing or just a blank line)

## What you need to know

A Python `str` is a sequence of Unicode **code points**. When stored on disk or sent to a
byte-level tokenizer like GPT-2's, it is encoded into **UTF-8** bytes:

- Plain ASCII characters (`a`, `Z`, `0`, `!`, space) take **1 byte** (`0–127`).
- Accented Latin characters like `é` take **2 bytes** (`195 169`).
- CJK characters take **3 bytes**.
- Emojis like `😀` take **4 bytes** (`240 159 152 128`).

Because every string in existence can be encoded to UTF-8 bytes, a byte-level tokenizer
never hits an "unknown character" error (`<UNK>`).

## Step by step

1. Open `app/main.py` in your IDE.
2. Check `sys.argv[1] == "bytes"` and read the input text from `sys.argv[2]`.
3. Call `text.encode("utf-8")` to get the raw byte values.
4. Print them separated by spaces (`" ".join(str(b) for b in ...)`).

## Try it yourself

```bash
python -m app.main bytes "hello"
python -m app.main bytes "café"
python -m app.main bytes "😀"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Printing `list(text.encode("utf-8"))`** — that prints `[104, 101, ...]` with brackets and
  commas. Print space-separated integers: `104 101 108 108 111`.
- **Printing debug text to `stdout`** — the tester parses `stdout`. Send any debug logs to
  `stderr` instead: `print("debug", file=sys.stderr)`.
- **Using `ord(ch)` instead of UTF-8** — `ord("😀")` is `128512`, not the 4 UTF-8 bytes
  `240 159 152 128`. Always use `.encode("utf-8")`.
