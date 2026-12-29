---
order: 8
id: discover-peers
title: Discover peers
difficulty: medium
extension: base
estimate: 25
concepts:
  - HTTP tracker
  - BEP-23
  - compact peers
  - URL encoding
test: test_08_discover_peers.py
hints:
  - Send a `GET` request with `info_hash` as raw 20 bytes percent-encoded using `urllib.parse.quote`
    (not the 40-char hex string).
  - With `compact=1`, the tracker returns `peers` as a byte string where every 6 bytes is 4 bytes of
    IPv4 + 2 bytes of big-endian port.
  - |-
    ```python
    for i in range(0, len(peers_raw), 6):
        ip = socket.inet_ntoa(peers_raw[i : i + 4])
        port = struct.unpack(">H", peers_raw[i + 4 : i + 6])[0]
        print(f"{ip}:{port}")
    ```
ref_files:
  - app/main.py
check:
  question: In a compact BitTorrent tracker response (`peers` byte string), how many bytes represent
    one IPv4 peer?
  options:
    - 4 bytes (IP only)
    - 6 bytes (4-byte IPv4 + 2-byte big-endian port)
    - 8 bytes (4-byte IPv4 + 4-byte port)
  answer: 1
  explanation: Compact peer format packs 4 bytes for the IPv4 address followed by a 2-byte big-endian
    unsigned port (!I or 4B + H).
---

Before you can download bytes you need to know who has them. In BitTorrent, you ask the HTTP
**tracker** from `announce` for a list of peers participating in the swarm.

## Your task

Implement the `peers` subcommand:

```bash
python -m app.main peers <torrent_file>
```

Print each peer on its own line as `<ip>:<port>`:

```text
127.0.0.1:51413
10.0.0.7:6889
```

## What you need to know

Send an HTTP `GET` request to the tracker's `announce` URL with these query parameters:

| Parameter    | Value |
|--------------|-------|
| `info_hash`  | Raw 20-byte SHA-1 info hash (percent-encoded!) |
| `peer_id`    | Any 20-byte client ID (e.g. `b"-PC0001-0123456789ab"`) |
| `port`       | Port your client listens on (e.g. `6881`) |
| `uploaded`   | `0` |
| `downloaded` | `0` |
| `left`       | Total file length in bytes |
| `compact`    | `1` |

The tracker replies with a bencoded dictionary containing `peers`. Under **BEP-23** compact
format, `peers` is a byte string of length `6 * N`:

- First 4 bytes: IPv4 octets (`socket.inet_ntoa(...)`)
- Last 2 bytes: unsigned 16-bit big-endian port (`struct.unpack(">H", ...)[0]`)

## Step by step

1. Build the query string with `urllib.parse.urlencode(..., quote_via=urllib.parse.quote)`.
   Passing `info_hash` as raw `bytes` percent-encodes each byte properly.
2. Fetch the URL with `urllib.request.urlopen(url, timeout=10)`.
3. Bdecode the response body and read `response[b"peers"]`.
4. Slice `peers` into 6-byte records and print `f"{ip}:{port}"`.

## Common mistakes

- **Sending the 40-character hex string for `info_hash`** — the tracker expects the raw
  20-byte digest percent-encoded.
- **Forgetting `compact=1`** — without it, a tracker may return a list of dictionaries instead
  of 6-byte compact records.
- **Unpacking the port as little-endian (`<H`)** — network byte order is always big-endian
  (`>H`).

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 8
python tester.py 8
```

Use `python tester.py -v 8` if you want the full pytest assertion diff.
