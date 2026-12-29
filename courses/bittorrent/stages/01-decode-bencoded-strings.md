---
order: 1
id: decode-bencoded-strings
title: Decode bencoded strings
difficulty: very_easy
extension: base
estimate: 15
concepts:
- bencode
- byte strings
- JSON
test: test_01_decode_strings.py
hints:
- Find the first `:` byte with `data.index(b':')`. Everything before it is the decimal length; the next
  `length` bytes are the string itself.
- Do not split on `:` — strings like `12:hello:world!` contain colons inside the payload.
- '```python

  colon = bencoded_value.index(b":")

  length = int(bencoded_value[:colon])

  value = bencoded_value[colon + 1 : colon + 1 + length]

  print(json.dumps(value.decode("utf-8")))

  ```'
ref_files:
- app/main.py
check:
  question: In bencode, how is the string 'spam' encoded?
  options:
  - '''spam'''
  - 4:spam
  - s4:spam
  answer: 1
  explanation: Bencoded byte strings have the form `<byte-length>:<bytes>`, so 'spam' encodes to `4:spam`.
---

BitTorrent stores `.torrent` metadata and tracker responses in a compact serialization format
called **bencode**. Every value — strings, integers, lists and dictionaries — is encoded with
zero ambiguity and no whitespace.

In this stage you decode bencoded strings.

## Your task

When invoked as:

```bash
python -m app.main decode <bencoded_string>
```

decode the bencoded string and print it as JSON to stdout.

Example:

```bash
python -m app.main decode 5:hello
# "hello"
```

Keep any debug output on `stderr` so `stdout` contains only the JSON result.

## What you need to know

A bencoded string is written as `<length>:<contents>`:

- `5:hello` → `"hello"`
- `0:` → `""`
- `12:hello:world!` → `"hello:world!"`

Because the length prefix comes first, strings can safely contain colons, quotes or raw
binary bytes without escaping.

## Step by step

1. Read the command (`sys.argv[1]`) and argument (`sys.argv[2]`).
2. Encode the argument to `bytes`.
3. Locate the first `b":"` byte and parse the slice before it as an integer `length`.
4. Slice exactly `length` bytes after the colon.
5. Decode the bytes as UTF-8 and print `json.dumps(...)`.

## Common mistakes

- **Using `str.split(":")` instead of `index(":")` + length slicing** — breaks on strings
  that contain colons like `12:hello:world!`.
- **Printing debug logs to `stdout`** — the tester parses `stdout` as JSON. Write logs with
  `file=sys.stderr`.
- **Forgetting `json.dumps`** — the output must be a quoted JSON string (`"hello"`), not bare
  text (`hello`).

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 1
python tester.py 1
```

Use `python tester.py -v 1` if you want the full pytest assertion diff.
