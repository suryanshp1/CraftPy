---
order: 5
id: parse-torrent-file
title: Parse torrent file
difficulty: easy
extension: base
estimate: 15
concepts:
  - torrent format
  - metadata
  - binary files
test: test_05_parse_torrent.py
hints:
  - Open the `.torrent` file in binary mode (`open(path, 'rb')`) and pass the raw bytes to your
    `bdecode()` function.
  - Access `meta[b'announce'].decode('utf-8')` and `meta[b'info'][b'length']`.
ref_files:
  - app/main.py
check:
  question: Why do real BitTorrent parsers keep `info` values like `pieces` as raw `bytes` instead of
    UTF-8 strings?
  options:
    - UTF-8 decoding is too slow for small files
    - "`pieces` holds concatenated raw 20-byte SHA-1 hashes that are not valid UTF-8"
    - Tracker URLs forbid UTF-8 encoding
  answer: 1
  explanation: Arbitrary binary SHA-1 digests contain bytes >= 0x80 that fail or corrupt under UTF-8
    decoding, breaking piece verification.
---

A `.torrent` file is a bencoded dictionary describing a file and where to find peers that share
it. In this stage you read one from disk and print its tracker URL and total length.

## Your task

Implement the `info` subcommand:

```bash
python -m app.main info <torrent_file>
```

Print:

```text
Tracker URL: <announce URL>
Length: <file length in bytes>
```

## What you need to know

A single-file `.torrent` dictionary contains:

- `announce` (byte string) — the HTTP tracker URL.
- `info` (dictionary):
  - `length` (int) — size of the file in bytes.
  - `name` (byte string) — suggested filename.
  - `piece length` (int) — bytes per piece (except possibly the last piece).
  - `pieces` (byte string) — concatenated 20-byte raw SHA-1 hashes of every piece.

Notice that `pieces` is raw binary data — not valid UTF-8. Reading the file with `"rb"` and
keeping `bdecode` byte-native makes this work effortlessly.

## Step by step

1. Add an `info` branch in `main()`.
2. Read the file bytes with `open(sys.argv[2], "rb").read()`.
3. Call `meta = bdecode(raw)`.
4. Print `Tracker URL:` using `meta[b"announce"].decode("utf-8")`.
5. Print `Length:` using `meta[b"info"][b"length"]`.

## Common mistakes

- **Opening the file in text mode** — corrupts or crashes on the binary `pieces` bytes.
- **Decoding `pieces` as UTF-8** — leave it as raw `bytes`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 5
python tester.py 5
```

Use `python tester.py -v 5` if you want the full pytest assertion diff.
