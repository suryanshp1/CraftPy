---
order: 19
id: download-the-whole-file-magnet
title: Download the whole file
difficulty: hard
extension: magnet-links
estimate: 25
concepts:
- end-to-end download
- magnet links
- SHA-1 verification
test: test_19_magnet_download_file.py
hints:
- This is stage 11 wired to `_connect_and_magnet_handshake()` + `fetch_metadata()` instead of `parse_torrent_file()`.
- Reuse the single unchoked connection for all pieces and verify every piece's SHA-1 hash before writing
  the output file.
ref_files:
- app/main.py
---

One command, a magnet link, zero `.torrent` files — and a verified file lands on disk.

## Your task

Implement the `magnet_download` subcommand:

```bash
python -m app.main magnet_download -o <output_path> <magnet_link>
```

Fetch metadata via BEP-10/BEP-9, download every piece in order, verify every piece's SHA-1
hash, and write the complete file to `<output_path>`.

## Step by step

1. Parse `-o <output_path>` and `<magnet_link>`.
2. Connect, run the base + extension handshake, and fetch + SHA-1-verify metadata.
3. Loop over all pieces on the same TCP socket, carrying `unchoked` state from piece to piece.
4. Concatenate all verified pieces and write the file in binary mode (`"wb"`).

## What you built

From an empty Python file and the standard library alone, you implemented:

- A recursive, canonical **bencode** decoder and encoder
- `.torrent` file parsing and **SHA-1 info hash** calculation
- **HTTP tracker** discovery with BEP-23 compact peer decoding
- The 68-byte **peer wire handshake** and length-prefixed binary framing
- Pipelined 16 KiB block downloading with per-piece **SHA-1 verification**
- **Magnet link** parsing and **BEP-10 / BEP-9** metadata exchange

Congratulations!

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 19
python tester.py 19
```

Use `python tester.py -v 19` if you want the full pytest assertion diff.

## Common mistakes

- **Decoding raw bytes as UTF-8 too early** — `.torrent` files and peer messages contain binary SHA-1 hashes; parse with `bytes` and `bytearray`.
- **Incorrect big-endian framing** — peer wire lengths, piece indices, and offsets are unsigned 4-byte big-endian integers (`struct.pack("!I", ...)`).
- **Off-by-one byte slices on end-to-end download, magnet links, SHA-1 verification** — verify exact field lengths before passing to the next stage.
