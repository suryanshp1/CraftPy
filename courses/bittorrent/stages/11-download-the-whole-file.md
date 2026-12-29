---
order: 11
id: download-the-whole-file
title: Download the whole file
difficulty: hard
extension: base
estimate: 35
concepts:
  - piece assembly
  - connection reuse
  - integrity checking
test: test_11_download_file.py
hints:
  - Reuse the single already-unchoked peer connection across all pieces instead of reconnecting and
    handshaking for every piece.
  - Track whether you are already unchoked so you only send `interested` and wait for `unchoke` once
    (or again if you receive `choke`).
ref_files:
  - app/main.py
check:
  question: Why is the final piece of a torrent often smaller than `piece length`?
  options:
    - The final piece omits its SHA-1 checksum
    - Total file length rarely divides evenly by `piece length`, so the last piece holds the
      remainder bytes
    - Trackers reserve the tail bytes for metadata
  answer: 1
  explanation: Piece size is fixed for pieces 0..N-2, while the last piece size is `total_length -
    (N-1) * piece_length`.
---

You can already download and verify any single piece. Now assemble every piece in order to
complete the base BitTorrent client.

## Your task

Implement the `download` subcommand:

```bash
python -m app.main download -o <output_path> <torrent_file>
```

Discover peers via the tracker, download all pieces (`0 .. num_pieces - 1`), verify each
piece's SHA-1 hash, concatenate them in order, and write the complete file to `<output_path>`.

## What you need to know

Every piece except possibly the last has length `piece length`. Once you are unchoked by a
peer, you do **not** need to send `interested` again — simply keep issuing `request` messages
for each piece in sequence and watch for `choke` (id `0`) in case the peer pauses transfers.

## Step by step

1. Parse the torrent file and ask the tracker for peers.
2. Open a TCP connection to a peer and complete the 68-byte handshake.
3. Loop over `enumerate(piece_hashes)`:
   - Download and SHA-1-verify piece `idx` using your helper from stage 10.
   - Pass `already_unchoked` into the helper so you stay on the same unchoked session.
   - Append the verified piece bytes to a list (or seek/write directly to disk).
4. Join all pieces and write them to `<output_path>` in binary mode (`"wb"`).

## Common mistakes

- **Sending `interested` again and waiting forever for a second `unchoke`** — peers do not
  re-send `unchoke` if you are already unchoked.
- **Opening the output file in text mode** — always use `"wb"`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 11
python tester.py 11
```

Use `python tester.py -v 11` if you want the full pytest assertion diff.
