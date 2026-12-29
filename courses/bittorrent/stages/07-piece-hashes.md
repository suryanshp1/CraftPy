---
order: 7
id: piece-hashes
title: Piece hashes
difficulty: easy
extension: base
estimate: 15
concepts:
  - pieces
  - SHA-1
  - chunking
test: test_07_piece_hashes.py
hints:
  - "`info[b'pieces']` is a single `bytes` object made of 20-byte SHA-1 digests glued together."
  - |-
    ```python
    pieces = info[b"pieces"]
    for i in range(0, len(pieces), 20):
        print(pieces[i : i + 20].hex())
    ```
ref_files:
  - app/main.py
check:
  question: If a torrent `pieces` field is 100 bytes long, how many pieces does the file contain?
  options:
    - 4 pieces
    - 5 pieces
    - 20 pieces
  answer: 1
  explanation: Each SHA-1 digest is exactly 20 bytes (160 bits), so 100 / 20 = 5 piece hashes.
---

BitTorrent never trusts a peer blindly. Files are sliced into fixed-size **pieces**, and the
`.torrent` file includes the SHA-1 hash of every piece so you can verify data as it arrives.

## Your task

Extend `info <torrent_file>` to print the piece length and every piece hash:

```text
Tracker URL: http://127.0.0.1:8081/announce
Length: 70000
Info Hash: <40-char hex>
Piece Length: 32768
Piece Hashes:
<piece 0 sha1 hex>
<piece 1 sha1 hex>
<piece 2 sha1 hex>
```

## What you need to know

A SHA-1 digest is always **20 bytes** (160 bits), which renders as 40 hex characters. Inside
`info[b"pieces"]`, all piece digests are concatenated directly with no delimiter, so its byte
length is always a multiple of 20.

If a file is 70,000 bytes and `piece length` is 32,768 bytes:

- Piece 0: bytes `0..32767` (32,768 bytes)
- Piece 1: bytes `32768..65535` (32,768 bytes)
- Piece 2: bytes `65536..69999` (4,464 bytes — the shorter final piece)

## Step by step

1. Print `Piece Length: {info[b"piece length"]}`.
2. Print `Piece Hashes:`.
3. Loop `for i in range(0, len(pieces), 20):` and print `pieces[i : i + 20].hex()`.

## Common mistakes

- **Splitting into 40-byte chunks instead of 20** — the raw bytes are binary, not hex text.
- **Assuming every piece has length `piece length`** — remember the last piece is usually
  shorter when you start downloading in stage 10.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 7
python tester.py 7
```

Use `python tester.py -v 7` if you want the full pytest assertion diff.
