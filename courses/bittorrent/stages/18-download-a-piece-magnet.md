---
order: 18
id: download-a-piece-magnet
title: Download a piece
difficulty: hard
extension: magnet-links
estimate: 25
concepts:
- composition
- BEP-9
- piece download
test: test_18_magnet_download_piece.py
hints:
- After `fetch_metadata()` succeeds, keep the TCP socket open and pass it straight into your existing
  `download_piece_from_sock()` helper from stage 10.
- You don't need to re-handshake — the peer already knows the `info_hash` and is ready for `interested`
  (id `2`).
ref_files:
- app/main.py
---

You now have every piece of the puzzle: you can turn a magnet link into a verified `info`
dictionary, and you can download and verify any piece over a peer TCP socket. Combine them!

## Your task

Implement the `magnet_download_piece` subcommand:

```bash
python -m app.main magnet_download_piece -o <output_path> <magnet_link> <piece_index>
```

Fetch the torrent metadata via BEP-10/BEP-9, download `<piece_index>` from the peer, verify
its SHA-1 hash, and write the raw piece bytes to `<output_path>`.

## What you need to know

Nothing new on the wire! Once metadata exchange finishes, the exact same TCP connection
transitions smoothly into standard BEP-3 downloading:

1. `interested` (id `2`)
2. wait for `unchoke` (id `1`)
3. `request` (id `6`) / `piece` (id `7`) for every 16 KiB block
4. verify piece SHA-1 against `piece_hashes[piece_index]`
5. write bytes to `<output_path>`

## Step by step

1. Parse `-o <output_path>`, `<magnet_link>`, and `<piece_index>`.
2. Run `_connect_and_magnet_handshake(magnet)` and `fetch_metadata(...)`.
3. Call `download_piece_from_sock(sock, piece_index, meta["length"], meta["piece_length"], meta["piece_hashes"][piece_index])`.
4. Write the returned bytes to `<output_path>`.

## Common mistakes

- **Closing the socket after `fetch_metadata` and expecting the peer to remember you** —
  reusing the existing socket avoids a second handshake round-trip.
- **Forgetting to handle the shorter final piece** — test both a full piece and the last piece.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 18
python tester.py 18
```

Use `python tester.py -v 18` if you want the full pytest assertion diff.
