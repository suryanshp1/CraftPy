---
order: 14
id: send-extension-handshake
title: Send extension handshake
difficulty: easy
extension: magnet-links
estimate: 20
concepts:
- BEP-10
- extension handshake
- message framing
test: test_14_send_ext_handshake.py
hints:
- An extended message has peer wire message ID `20`. The first byte of its payload is the extension message
  ID (`0` for the extension handshake), followed by a bencoded dictionary.
- '```python

  payload = bytes([0]) + bencode({b"m": {b"ut_metadata": 16}})

  send_message(sock, 20, payload)

  ```'
ref_files:
- app/main.py
---

Once both sides set the BEP-10 bit in the base handshake, they exchange an **extension
handshake** to advertise which extensions they support and agree on numeric IDs for each one.

## Your task

Extend `magnet_handshake <magnet_link>` so that after confirming the peer supports BEP-10,
your client sends a BEP-10 extension handshake advertising `ut_metadata`.

## What you need to know

All BEP-10 messages use peer wire message ID **`20`**:

```text
+------------------+---------+------------+-------------------------+
| length (4 bytes) | id = 20 | ext_id (1) | payload (len - 2 bytes) |
+------------------+---------+------------+-------------------------+
```

For the **extension handshake**, `ext_id` is always **`0`**, and the payload is a bencoded
dictionary with an `m` map of `<extension_name> -> <your_chosen_nonzero_id>`:

```python
{b"m": {b"ut_metadata": 16}}
```

The ID you choose (`16` above, or any positive integer 1..255) is the `ext_id` the **peer**
must use when sending `ut_metadata` messages back to you.

## Step by step

1. Check `peer_reserved[5] & 0x10` after the base handshake.
2. Build `payload = bytes([0]) + bencode({b"m": {b"ut_metadata": 16}})`.
3. Send it with `send_message(sock, 20, payload)`.

## Common mistakes

- **Putting `ext_id = 0` inside the bencoded dictionary instead of as the 1-byte prefix** —
  the wire format is `<length><20><0><bencoded dict>`.
- **Using `0` as your `ut_metadata` ID** — `0` is permanently reserved for the extension
  handshake itself.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 14
python tester.py 14
```

Use `python tester.py -v 14` if you want the full pytest assertion diff.
