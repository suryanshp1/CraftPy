---
order: 13
id: announce-extension-support
title: Announce extension support
difficulty: easy
extension: magnet-links
estimate: 15
concepts:
- BEP-10
- reserved bytes
- extension protocol
test: test_13_extension_support.py
hints:
- In the 8 reserved bytes of the base handshake, set byte index `5` to `0x10` (`reserved[5] |= 0x10`).
- Since you don't know the file length before fetching metadata, pass a placeholder like `left=999` when
  querying the tracker.
ref_files:
- app/main.py
---

Before you can ask a peer for torrent metadata, both sides need to agree that they speak
**BEP-10 (Extension Protocol)**. Clients signal this inside the 8 reserved bytes of the base
68-byte handshake.

## Your task

Implement the `magnet_handshake` subcommand:

```bash
python -m app.main magnet_handshake <magnet_link>
```

Parse the magnet link, discover peers from its tracker, connect to a peer, send a 68-byte
handshake with the **BEP-10 extension bit** set, read the peer's handshake, and print:

```text
Peer ID: <40-char lowercase hex>
```

## What you need to know

Remember the 8 reserved bytes at offset `20..27` of the 68-byte handshake? To advertise BEP-10
support, set the 20th bit from the right:

```python
reserved = bytearray(8)
reserved[5] |= 0x10  # 00 00 00 00 00 10 00 00
```

When the peer replies, check `bool(peer_reserved[5] & 0x10)` to confirm the peer also supports
extensions.

## Step by step

1. Reuse `parse_magnet_link()` to get `info_hash` and `tracker_url`.
2. Reuse `discover_peers(tracker_url, info_hash, left=999)` to find a peer.
3. Update `perform_handshake(sock, info_hash, supports_extensions=True)` to set
   `reserved[5] |= 0x10` when `supports_extensions` is true and return `(peer_id, peer_reserved)`.
4. Print `Peer ID: {peer_id.hex()}`.

## Common mistakes

- **Setting `reserved[5]` from the right instead of index `5` from the left** — in Python
  `bytearray(8)` indexing is zero-based from the left, so `00 00 00 00 00 10 00 00` is index
  `5` with value `0x10`.
- **Sending `0x01` instead of `0x10`** — `0x10` is `0001_0000` in binary (the 20th bit from
  the right across the 64-bit reserved field).

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 13
python tester.py 13
```

Use `python tester.py -v 13` if you want the full pytest assertion diff.
