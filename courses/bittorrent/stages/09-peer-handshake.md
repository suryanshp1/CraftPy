---
order: 9
id: peer-handshake
title: Peer handshake
difficulty: medium
extension: base
estimate: 25
concepts:
  - TCP
  - binary protocol
  - handshake
test: test_09_peer_handshake.py
hints:
  - "The handshake is exactly 68 bytes: `b'\\x13BitTorrent protocol' + b'\\x00'*8 + info_hash +
    peer_id`."
  - Use a `recv_exact(sock, 68)` loop because TCP `recv(68)` is allowed to return fewer than 68
    bytes in one call.
  - |-
    ```python
    handshake = bytes([19]) + b"BitTorrent protocol" + b"\x00" * 8 + info_hash + peer_id
    sock.sendall(handshake)
    resp = recv_exact(sock, 68)
    print(f"Peer ID: {resp[48:68].hex()}")
    ```
ref_files:
  - app/main.py
check:
  question: What is the exact total length of the standard BitTorrent peer handshake?
  options:
    - 32 bytes
    - 68 bytes
    - 128 bytes
  answer: 1
  explanation: 1 (pstrlen=19) + 19 ("BitTorrent protocol") + 8 (reserved) + 20 (info_hash) + 20
    (peer_id) = 68 bytes.
---

Now you speak directly to another peer over TCP. Every BitTorrent peer connection opens with a
fixed **68-byte handshake** so both sides confirm they speak the same protocol and want the same
torrent.

## Your task

Implement the `handshake` subcommand:

```bash
python -m app.main handshake <torrent_file> <peer_ip>:<peer_port>
```

Connect to the peer, send the handshake, read the peer's 68-byte reply, and print:

```text
Peer ID: <40-char lowercase hex>
```

## What you need to know

The 68-byte handshake layout is identical in both directions:

| Offset | Length | Field |
|--------|--------|-------|
| 0 | 1 | Length of protocol string (`19` / `0x13`) |
| 1 | 19 | `BitTorrent protocol` (ASCII) |
| 20 | 8 | Reserved bytes (all `0x00` for now) |
| 28 | 20 | Raw SHA-1 `info_hash` |
| 48 | 20 | `peer_id` |

If the peer's `info_hash` does not match yours, abort — you are talking to a peer for a
different torrent.

## Step by step

1. Parse the torrent file to obtain the 20-byte `info_hash`.
2. Split `<peer_ip>:<peer_port>` using `rsplit(":", 1)`.
3. Connect over TCP with `socket.create_connection((host, int(port)), timeout=10)`.
4. Send the 68-byte handshake using `sock.sendall(...)`.
5. Read exactly 68 bytes back with a `recv_exact` loop.
6. Verify the header and `info_hash`, then print `Peer ID: {resp[48:68].hex()}`.

## Common mistakes

- **Using the hex `info_hash` (40 bytes) instead of raw bytes (20 bytes)** — makes the
  handshake 88 bytes long and peers will drop the connection.
- **Calling `sock.recv(68)` once** — TCP is a byte stream, not message-framed. Always loop
  until all 68 bytes arrive.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 9
python tester.py 9
```

Use `python tester.py -v 9` if you want the full pytest assertion diff.
