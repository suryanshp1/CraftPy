---
order: 17
id: receive-metadata
title: Receive metadata
difficulty: easy
extension: magnet-links
estimate: 25
concepts:
- BEP-9
- concatenated payloads
- SHA-1 verification
test: test_17_receive_metadata.py
hints:
- The peer's metadata `data` message contains a bencoded header dict immediately followed by raw `info`
  bytes — use your `decode_at(payload[1:], 0)` helper to get `(header, end)` and slice the raw bytes at
  `payload[1 + end:]`.
- Always verify `hashlib.sha1(raw_info).digest() == expected_info_hash` before trusting the metadata!
- For large torrents (`total_size > 16384`), loop requesting pieces `1..ceil(total_size / 16384) - 1`
  and concatenate them in order.
ref_files:
- app/main.py
---

When the peer answers your BEP-9 request, it sends back the raw bencoded `info` dictionary.
Once you verify its SHA-1 hash matches the magnet link's `info_hash`, you know everything a
`.torrent` file contains.

## Your task

Finish `magnet_info <magnet_link>`:

1. Receive the BEP-9 `data` message(s) for the metadata.
2. Verify that `sha1(raw_info)` equals the magnet link's info hash.
3. Decode `raw_info` and print:

```text
Tracker URL: <tracker URL>
Length: <file length>
Info Hash: <40-char lowercase hex>
Piece Length: <piece length>
Piece Hashes:
<piece 0 hex>
<piece 1 hex>
...
```

## What you need to know

A BEP-9 `data` payload is **two parts back-to-back** with no separator:

```text
<client_ut_metadata_id (1 byte)>
<bencoded dict: {msg_type: 1, piece: 0, total_size: N}>
<raw info dictionary bytes>
```

Because `decode_at(data, 0)` returns both the decoded dict **and** the byte offset `end` where
it finished, splitting the two parts is a single line:

```python
header, end = decode_at(payload[1:], 0)
raw_chunk = payload[1 + end :]
```

If `total_size > 16384`, request the remaining 16 KiB metadata pieces and concatenate their
`raw_chunk` bytes before hashing and decoding.

## Step by step

1. Wait for `msg_id == 20` with `payload[0] == CLIENT_UT_METADATA_ID`.
2. Split header and metadata chunk with `decode_at(payload[1:], 0)`.
3. Fail loudly if `header[b"msg_type"] == 2` (rejected).
4. Fetch any remaining metadata pieces if `total_size > 16384`.
5. Check `hashlib.sha1(raw_info).digest() == magnet["info_hash"]`.
6. Bdecode `raw_info` and print the exact same torrent summary format used by `info`.

## Common mistakes

- **Calling `bdecode(payload[1:])` on the `data` message** — fails with trailing bytes
  because the raw `info` dictionary follows immediately after the header dict.
- **Skipping the SHA-1 verification** — verifying the hash is what makes magnet links
  tamper-proof even against untrusted peers.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 17
python tester.py 17
```

Use `python tester.py -v 17` if you want the full pytest assertion diff.
