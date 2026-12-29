---
order: 4
id: decode-bencoded-dictionaries
title: Decode bencoded dictionaries
difficulty: easy
extension: base
estimate: 20
concepts:
  - bencode
  - dictionaries
  - recursion
test: test_04_decode_dicts.py
hints:
  - A dictionary is just like a list, except each iteration reads a key (must be a byte string) and
    then a value.
  - Keep dictionary keys as `bytes` in `bdecode` — `.torrent` files contain raw binary values like
    `pieces`, so only decode to UTF-8 at the JSON boundary.
  - |-
    ```python
    if data[idx : idx + 1] == b"d":
        result, pos = {}, idx + 1
        while data[pos : pos + 1] != b"e":
            key, pos = decode_at(data, pos)
            val, pos = decode_at(data, pos)
            result[key] = val
        return result, pos + 1
    ```
ref_files:
  - app/main.py
check:
  question: What type must bencoded dictionary keys always be?
  options:
    - Integers or byte strings
    - Byte strings only, ordered lexicographically
    - UTF-8 JSON objects
  answer: 1
  explanation: Bencode restricts dict keys to sorted byte strings so hashing the raw info dict
    produces identical info hashes across all clients.
---

Dictionaries complete the bencode format. A `.torrent` file is a single bencoded dictionary
whose keys are byte strings and whose values may be strings, integers, lists or nested
dictionaries.

## Your task

Extend `decode` to handle bencoded dictionaries:

- `d3:foo3:bar5:helloi52ee` → `{"foo": "bar", "hello": 52}`
- `de` → `{}`
- Nested dicts and lists work arbitrarily deep.

## What you need to know

A dictionary starts with `d`, contains alternating `<key><value>` pairs, and ends with `e`.
Per BEP-3:

- Keys are always bencoded byte strings.
- Keys in a valid dictionary appear sorted in raw byte (lexicographical) order — important when
  you write your **encoder** in stage 6!

## Step by step

1. Add a `d` branch to `decode_at(data, idx)`.
2. Loop while `data[pos:pos+1] != b"e"`: decode `key`, verify it is `bytes`, then decode `val`.
3. Store `result[key] = val` and return `(result, pos + 1)`.
4. Extend `to_jsonable()` to convert dict keys and values from `bytes` to `str` recursively.
5. Make sure the top-level `bdecode(data)` works with arbitrary `bytes` (not just UTF-8 text)
   so you can reuse it directly on binary `.torrent` files.

## Common mistakes

- **Decoding all bencoded byte strings to `str` inside `decode_at`** — that will crash with
  `UnicodeDecodeError` in the next stage when you read the binary `pieces` field of a
  `.torrent` file. Keep `bdecode` operating strictly on `bytes`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 4
python tester.py 4
```

Use `python tester.py -v 4` if you want the full pytest assertion diff.
