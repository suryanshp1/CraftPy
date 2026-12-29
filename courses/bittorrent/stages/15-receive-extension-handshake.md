---
order: 15
id: receive-extension-handshake
title: Receive extension handshake
difficulty: easy
extension: magnet-links
estimate: 20
concepts:
- BEP-10
- extension negotiation
- message loop
test: test_15_receive_ext_handshake.py
hints:
- Loop calling `recv_message(sock)` until `msg_id == 20` and `payload[0] == 0`. Peers commonly send `bitfield`
  (id `5`) before their extension handshake.
- Decode `bdecode(payload[1:])` and read `int(ext_dict[b'm'][b'ut_metadata'])`.
ref_files:
- app/main.py
---

The peer sends its own extension handshake telling you **its** numeric ID for `ut_metadata`
(and usually `metadata_size`, the byte length of the bencoded `info` dictionary).

## Your task

Extend `magnet_handshake <magnet_link>` to read the peer's BEP-10 extension handshake and
print both lines:

```text
Peer ID: <40-char lowercase hex>
Peer Metadata Extension ID: <integer>
```

## What you need to know

Do not assume the peer's `ut_metadata` ID matches yours! If you advertised `16`, the peer
might reply with `42`, `1`, or `19`. Every `ut_metadata` request you send to that peer must
use **the peer's** ID.

Also do not assume the extension handshake is the very first message after the base handshake
— peers routinely send `bitfield` (id `5`) first.

## Step by step

1. Write `recv_extension_handshake(sock)` that loops over `recv_message(sock)` until
   `msg_id == 20 and payload and payload[0] == 0`.
2. Bdecode `payload[1:]`.
3. Extract `peer_ut_id = int(ext_dict[b"m"][b"ut_metadata"])`.
4. Print:
   ```python
   print(f"Peer ID: {peer_id.hex()}")
   print(f"Peer Metadata Extension ID: {peer_ut_id}")
   ```

## Common mistakes

- **Calling `recv_message` only once** — if the peer sends `bitfield` first, you'll read
  `msg_id == 5` and fail to find the extension handshake.
- **Hardcoding `ut_metadata` ID instead of saving the peer's value** — the test uses a
  non-default ID specifically to verify you parsed it dynamically.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 15
python tester.py 15
```

Use `python tester.py -v 15` if you want the full pytest assertion diff.
