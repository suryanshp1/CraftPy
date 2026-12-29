---
order: 10
id: download-a-piece
title: Download a piece
difficulty: hard
extension: base
estimate: 45
concepts:
  - peer wire protocol
  - framing
  - blocks
  - SHA-1 verification
test: test_10_download_piece.py
hints:
  - Every peer wire message after the handshake is framed as `<4-byte big-endian length><1-byte
    message id><payload>`. A length of `0` is a keep-alive message with no id.
  - After the handshake, read messages (like `bitfield`, id `5`), send `interested` (id `2`), wait
    for `unchoke` (id `1`), then request 16 KiB (`16384`-byte) blocks with `request` (id `6`).
  - |-
    Request and piece payloads:
    ```python
    # request (id = 6): index, begin, length (three big-endian uint32)
    payload = struct.pack(">III", piece_index, begin, block_length)
    # piece (id = 7): index, begin (two big-endian uint32) + block bytes
    recv_index, recv_begin = struct.unpack(">II", payload[:8])
    block_data = payload[8:]
    ```
ref_files:
  - app/main.py
check:
  question: Why does BitTorrent split a piece into 16 KiB blocks when requesting data from a peer?
  options:
    - TCP packets cannot exceed 16 KiB across a stream
    - Smaller blocks let peers pipeline requests, share bandwidth fairly, and resume without wasting
      an entire piece
    - SHA-1 only hashes 16 KiB chunks
  answer: 1
  explanation: SHA-1 verifies the whole piece, while 16 KiB request blocks keep TCP pipelines full and
    prevent large stalls.
---

Time to pull actual file data across the wire. Peers split each piece into **16 KiB blocks**
(`16384` bytes) and exchange them using length-prefixed binary messages.

## Your task

Implement the `download_piece` subcommand:

```bash
python -m app.main download_piece -o <output_path> <torrent_file> <piece_index>
```

Discover peers via the tracker, download the requested piece, verify its SHA-1 hash against
the `.torrent` file, and write the raw piece bytes to `<output_path>`.

## What you need to know

After the 68-byte handshake, every message uses this framing:

```text
+-------------------+--------+------------------+
| length (4 bytes)  | id (1) | payload (len-1)  |
+-------------------+--------+------------------+
```

The message IDs you need here:

| ID | Name | Payload |
|----|------|---------|
| 0 | `choke` | none |
| 1 | `unchoke` | none |
| 2 | `interested` | none |
| 5 | `bitfield` | bitset of pieces the peer has |
| 6 | `request` | `>III`: `index`, `begin`, `length` |
| 7 | `piece` | `>II`: `index`, `begin`, then raw `block` bytes |

The exchange looks like:

1. Connect and complete the 68-byte handshake.
2. Receive `bitfield` (id `5`, ignore other informational messages like `have`).
3. Send `interested` (id `2`, no payload).
4. Wait until you receive `unchoke` (id `1`).
5. Compute this piece's actual length: `min(piece_length, total_length - piece_index * piece_length)`.
6. Request every block of size `min(16384, this_piece_len - offset)`.
7. Collect `piece` messages (id `7`) until the whole piece buffer is filled.
8. Verify `hashlib.sha1(piece_bytes).digest() == expected_hash`.
9. Write `piece_bytes` to `<output_path>`.

## Step by step

1. Write `send_message(sock, msg_id, payload=b"")` and `recv_message(sock) -> (msg_id, payload)`.
2. Skip keep-alive frames (`length == 0`) inside `recv_message`.
3. Wait for `unchoke` after sending `interested`.
4. Pipeline a few `request` messages (e.g. up to 5 in flight) or send them sequentially.
   Write each incoming `block` at `piece_buf[recv_begin : recv_begin + len(block)]`.
5. Check the SHA-1 hash before writing the output file.

## Common mistakes

- **Requesting a full `16384` bytes for the final block** — the last block of the last piece
  is usually smaller. Clamp length to `remaining`.
- **Forgetting to skip `bitfield` or keep-alive frames** — wait in a loop for the message ID
  you actually need instead of assuming exact arrival order.
- **Not verifying the SHA-1 digest** — integrity checking is a core guarantee of BitTorrent.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 10
python tester.py 10
```

Use `python tester.py -v 10` if you want the full pytest assertion diff.
