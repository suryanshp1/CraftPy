---
order: 16
id: request-metadata
title: Request metadata
difficulty: easy
extension: magnet-links
estimate: 20
concepts:
- BEP-9
- ut_metadata
- extension messages
test: test_16_request_metadata.py
hints:
- 'Send a peer wire message with `id = 20`, `ext_id = peer_ut_metadata_id`, and payload `bencode({b''msg_type'':
  0, b''piece'': 0})`.'
- Use the peer's `ut_metadata` ID from stage 15, not your own ID (`16`).
ref_files:
- app/main.py
---

With BEP-10 negotiated, you can speak **BEP-9 (`ut_metadata`)** to ask the peer for the raw
bencoded `info` dictionary that a `.torrent` file would have contained.

## Your task

Start implementing the `magnet_info` subcommand:

```bash
python -m app.main magnet_info <magnet_link>
```

After completing the base and extension handshakes, send a BEP-9 metadata request for piece
`0` using the peer's `ut_metadata` extension ID.

## What you need to know

BEP-9 divides metadata into 16 KiB (`16384`-byte) pieces and defines three message types:

| `msg_type` | Meaning |
|------------|---------|
| `0` | `request` — ask the peer for a metadata piece |
| `1` | `data` — peer returns the header dict + raw metadata bytes |
| `2` | `reject` — peer refuses the request |

A request frame looks like:

```text
+------------------+---------+----------------------+---------------------------------------+
| length (4 bytes) | id = 20 | peer_ut_metadata_id  | bencode({b"msg_type": 0, b"piece": 0})|
+------------------+---------+----------------------+---------------------------------------+
```

## Step by step

1. Reuse your magnet handshake helper to obtain `(sock, peer_id, peer_ut_metadata_id, metadata_size)`.
2. Bencode `{b"msg_type": 0, b"piece": 0}`.
3. Send `send_message(sock, 20, bytes([peer_ut_metadata_id]) + req_bytes)`.

## Common mistakes

- **Using your own `ut_metadata` ID (`16`) instead of `peer_ut_metadata_id`** — the peer
  expects its own advertised extension ID on incoming requests.
- **Sending `ext_id = 0`** — `0` is only for the BEP-10 extension handshake.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 16
python tester.py 16
```

Use `python tester.py -v 16` if you want the full pytest assertion diff.
