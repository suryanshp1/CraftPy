---
order: 6
id: calculate-info-hash
title: Calculate info hash
difficulty: medium
extension: base
estimate: 25
concepts:
- SHA-1
- bencode encoding
- info hash
test: test_06_info_hash.py
hints:
- The info hash is `hashlib.sha1(bencode(meta[b'info'])).hexdigest()` — the SHA-1 of the **bencoded**
  `info` dictionary, not the whole torrent file.
- 'When bencoding a dictionary, sort keys in raw byte order (`sorted(items, key=lambda kv: kv[0])`).'
- "```python\ndef bencode(value) -> bytes:\n    if isinstance(value, int):\n        return f\"i{value}e\"\
  .encode(\"ascii\")\n    if isinstance(value, bytes):\n        return f\"{len(value)}:\".encode(\"ascii\"\
  ) + value\n    if isinstance(value, str):\n        raw = value.encode(\"utf-8\")\n        return f\"\
  {len(raw)}:\".encode(\"ascii\") + raw\n    if isinstance(value, list):\n        return b\"l\" + b\"\"\
  .join(bencode(x) for x in value) + b\"e\"\n    if isinstance(value, dict):\n        items = sorted(((k\
  \ if isinstance(k, bytes) else k.encode(\"utf-8\"), v) for k, v in value.items()))\n        return b\"\
  d\" + b\"\".join(bencode(k) + bencode(v) for k, v in items) + b\"e\"\n```"
ref_files:
- app/main.py
check:
  question: The BitTorrent `info_hash` is the SHA-1 digest of what?
  options:
  - The entire .torrent file
  - The exact bencoded bytes of the `info` dictionary value
  - The concatenated tracker announce URLs
  answer: 1
  explanation: Hashing only the bencoded `info` dict ensures the torrent's identity stays identical even
    if tracker URLs or comments change.
---

Every torrent on Earth is uniquely identified by its **info hash**: the 20-byte SHA-1 digest of
the bencoded `info` dictionary. Trackers use it to group peers, peers check it during the
handshake, and magnet links carry it directly.

## Your task

Extend `info <torrent_file>` to also print the 40-character lowercase hex info hash:

```text
Tracker URL: http://127.0.0.1:8080/announce
Length: 40000
Info Hash: <40-char lowercase hex>
```

## What you need to know

To compute the info hash:

1. Take the `meta[b"info"]` dictionary (excluding `announce` and any other top-level keys).
2. Bencode it strictly according to BEP-3 — dictionary keys sorted lexicographically as raw
   bytes.
3. Compute `hashlib.sha1(bencoded_info)`.

The raw 20-byte digest (`.digest()`) goes on the wire in tracker requests and peer handshakes;
the 40-character lowercase hex string (`.hexdigest()`) is for human-readable output and magnet
links.

## Step by step

1. Write `bencode(value) -> bytes` supporting `int`, `bytes`, `str`, `list` and `dict`.
2. Make sure `dict` keys are converted to `bytes` and sorted before encoding.
3. Remember in Python `isinstance(True, int)` is `True` — guard against `bool` if you like.
4. Compute `info_hash = hashlib.sha1(bencode(meta[b"info"])).hexdigest()`.
5. Print `Info Hash: {info_hash}`.

## Common mistakes

- **Hashing the entire `.torrent` file instead of just `info`** — produces a completely
  different hash that no tracker or peer will recognize.
- **Not sorting dictionary keys** — BEP-3 requires canonical sorted byte order.
- **Printing the base64 or uppercase hex** — use lowercase `.hexdigest()`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 6
python tester.py 6
```

Use `python tester.py -v 6` if you want the full pytest assertion diff.
