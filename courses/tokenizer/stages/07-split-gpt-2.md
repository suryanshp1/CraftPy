---
order: 7
id: split-gpt-2
title: Split like GPT-2
difficulty: medium
extension: base
estimate: 25
concepts:
  - pre-tokenization
  - regular expressions
  - stdlib re vs regex
test: test_07_split_gpt2.py
hints:
  - Real GPT-2 uses the third-party `regex` package for Unicode properties `\p{L}` and `\p{N}`.
  - In Python's stdlib `re`, `[^\W\d_]` matches Unicode letters, `\d` matches digits, and
    `(?:[^\s\w]|_)` matches punctuation/symbols including `_`.
  - |
    ```python
    GPT2_SPLIT_RE = re.compile(
        r"'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"
    )
    ```
  - "Print the chunks as a JSON array: `json.dumps(GPT2_SPLIT_RE.findall(text),
    ensure_ascii=False)`."
ref_files:
  - app/main.py
check:
  question: Why does GPT-2 pre-tokenize text with a regex before running BPE merges?
  options:
    - To stop merges from gluing punctuation or different categories together (like `"dog."`,
      `"dog!"`, `"dog?"` becoming separate tokens)
    - To delete all whitespace
    - To sort words alphabetically
  answer: 0
  explanation: Regex pre-tokenization prevents wasting vocabulary slots on redundant word+punctuation
    combinations.
---

If you run raw BPE directly over an entire book, it happily merges across punctuation and
spaces — creating separate tokens like `"dog."`, `"dog!"`, `"dog?"`, and `"dog,"`. That
wastes precious vocabulary slots.

GPT-2 solved this with **pre-tokenization**: split the text into chunks with a regular
expression *first*, and only allow BPE merges *inside* each chunk.

## Your task

Handle the `split` subcommand:

```bash
python -m app.main split <text>
```

Split `<text>` using GPT-2's pre-tokenization pattern (implemented with Python's standard
library `re` module) and print the result as a JSON array of strings.

For example:

```text
"Hello, world!"  ->  ["Hello", ",", " world", "!"]
"I'm don't"      ->  ["I", "'m", " don", "'t"]
"foo_bar 123"    ->  ["foo", "_", "bar", " 123"]
"hello   world"  ->  ["hello", "  ", " world"]
```

Notice the invariant: `"".join(chunks) == text` is **always** true — splitting never drops a
single character.

## GPT-2's regex vs Python stdlib `re`

The official GPT-2 pattern (from OpenAI's `encoder.py` / `tiktoken`) uses the third-party
`regex` package because it relies on Unicode property escapes `\p{L}` (any letter) and
`\p{N}` (any number):

```text
'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+
```

Python's built-in `re` module does **not** support `\p{L}` or `\p{N}`, so we use a clean
stdlib equivalent with zero external dependencies:

```python
GPT2_SPLIT_RE = re.compile(
    r"'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"
)
```

How each branch works:

| Branch | What it matches | Example |
| --- | --- | --- |
| `'(?:[sdmt]\|ll\|ve\|re)` | English contractions (case-sensitive, just like GPT-2) | `'s`, `'t`, `'re`, `'ve`, `'m`, `'ll`, `'d` |
| ` ?[^\W\d_]+` | Optional leading space + Unicode letters (`\w` minus digits and `_`) | `"Hello"`, `" world"`, `"café"` |
| ` ?\d+` | Optional leading space + Unicode digits | `"123"`, `" 2026"` |
| ` ?(?:[^\s\w]\|_)+` | Optional leading space + punctuation/symbols (including `_`) | `","`, `"!"`, `"_"` |
| `\s+(?!\S)` | Whitespace runs *except* the final whitespace char before a non-space char | `"  "` in `"hello   world"`, `"\n"` in `"a\n\nb"`, `"\n\n"` in `"a\n\n b"` |
| `\s+` | Any remaining whitespace (e.g. trailing spaces or newlines) | `"   "` at end of string |

Notice a famous GPT-2 quirk: `"a\n\nb"` splits into `["a", "\n", "\n", "b"]` because
`\s+(?!\S)` backtracks before `"b"`, whereas `"a\n\n b"` splits into `["a", "\n\n", " b"]`
because the first space absorbs the `(?!\S)` boundary. Matching this quirk means Stage 8
matches GPT-2's exact behavior!

## Note on production tokenizers

Real GPT-2 (`tiktoken` / `transformers`) uses the `regex` package so `\p{L}` and `\p{N}`
cover every Unicode script and numeric category (such as Roman numerals or fractions). Our
stdlib pattern behaves identically on English text, numbers, punctuation, underscores,
whitespace runs, and accented Unicode letters — with zero pip installs!

## Step by step

1. Import `re` and compile `GPT2_SPLIT_RE`.
2. Write `split_gpt2(text: str) -> list[str]` returning `GPT2_SPLIT_RE.findall(text)`.
3. In `main()`, handle `cmd == "split"` and write `json.dumps(chunks, ensure_ascii=False) + "\n"`
   as UTF-8 to `sys.stdout.buffer`.

## Try it yourself

```bash
python -m app.main split "Hello, world!"
python -m app.main split "I'm don't it'll you've we're he'd cat's"
python -m app.main split "café 2026!"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `[a-zA-Z]+` instead of `[^\W\d_]+`** — that breaks Unicode words like `"café"` into
  `["caf", "é"]` or treats accented letters as punctuation.
- **Forgetting `|_` in the punctuation class** — Python's `\w` includes `_`, so without `|_`
  the underscore won't match punctuation and `"foo_bar"` will drop or split wrong.
- **Accidentally putting a space inside a raw string branch** — keep the pattern exact so
  `"".join(chunks) == text` holds for every input.
