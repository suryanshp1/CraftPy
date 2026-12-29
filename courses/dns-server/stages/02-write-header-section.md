---
order: 2
id: write-header-section
title: Write header section
difficulty: medium
extension: base
estimate: 25
concepts:
- RFC 1035 header
- big-endian
- struct.pack
- bit flags
test: test_02_write_header.py
hints:
- 'A DNS header is always exactly 12 bytes: six unsigned 16-bit integers in big-endian (network) byte
  order — format string `''!HHHHHH''`.'
- '`QR` is the highest bit (bit 15) of the 16-bit `flags` field: `flags = (1 << 15)` gives `0x8000`.'
- 'For this stage all fields except `ID` and `QR` are `0`:

  ```python

  import struct


  packet_id = 1234

  flags = (1 << 15)  # QR=1 (response), all other flags=0

  header = struct.pack("!HHHHHH", packet_id, flags, 0, 0, 0, 0)

  udp_socket.sendto(header, source)

  ```'
ref_files:
- app/main.py
check:
  question: Which byte order (endianness) does DNS use on the wire?
  options:
  - Little-endian (<H)
  - Network byte order / big-endian (!H)
  - Depends on the client CPU
  answer: 1
  explanation: Internet protocols like DNS use network byte order (big-endian), encoded with Python's
    `!` prefix in struct.pack.
---

Every DNS message — query or response — starts with a fixed **12-byte header**. In this stage
you reply with a valid header instead of an empty packet.

## Your task

Reply to incoming UDP packets with a 12-byte DNS header where:

- `ID` = `1234`
- `QR` = `1` (response)
- `OPCODE` = `0`, `AA` = `0`, `TC` = `0`, `RD` = `0`, `RA` = `0`, `Z` = `0`, `RCODE` = `0`
- `QDCOUNT` = `0`, `ANCOUNT` = `0`, `NSCOUNT` = `0`, `ARCOUNT` = `0`

*(Later stages will compute `ID`, `OPCODE`, `RD`, `RCODE`, `QDCOUNT`, and `ANCOUNT` dynamically.)*

## Header wire layout (RFC 1035 §4.1.1)

Every number on the wire is **big-endian** (most significant byte first, called *network byte order*):

```
  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                      ID                       |  bytes 0–1
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|QR|   OPCODE  |AA|TC|RD|RA|   Z    |   RCODE   |  bytes 2–3 (flags)
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    QDCOUNT                    |  bytes 4–5
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    ANCOUNT                    |  bytes 6–7
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    NSCOUNT                    |  bytes 8–9
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    ARCOUNT                    |  bytes 10–11
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
```

| Field | Bits | Meaning |
| --- | --- | --- |
| `ID` | 16 | Matches a response to the request that triggered it |
| `QR` | 1 | `0` for query, `1` for response |
| `OPCODE` | 4 | Query kind (`0` = standard query) |
| `AA`, `TC`, `RD`, `RA` | 1 each | Authoritative, Truncated, Recursion Desired, Recursion Available |
| `Z` | 3 | Reserved, must be `0` |
| `RCODE` | 4 | Response code (`0` = no error, `4` = not implemented) |
| `QDCOUNT` | 16 | Number of entries in the question section |
| `ANCOUNT` | 16 | Number of entries in the answer section |
| `NSCOUNT` | 16 | Number of authority records |
| `ARCOUNT` | 16 | Number of additional records |

In Python, `struct.pack("!HHHHHH", ...)` packs six 16-bit unsigned integers in network byte
order (`!`).

## Step by step

1. Import `struct`.
2. Write a small helper function `build_header(...)` that combines `qr`, `opcode`, `aa`, `tc`,
   `rd`, `ra`, `z`, and `rcode` into a single 16-bit `flags` integer using left-shifts (`<<`) and
   bitwise OR (`|`).
3. Pack `(packet_id, flags, qdcount, ancount, nscount, arcount)` with `struct.pack("!HHHHHH", ...)`.
4. Send the 12 bytes back to `source`.

## Try it yourself

If you have `dig` installed:

```bash
dig @127.0.0.1 -p 2053 example.com +norec
```

Or inspect the raw 12 bytes in Python:

```bash
python -c "import socket,struct; s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.sendto(struct.pack('!HHHHHH',1234,0,0,0,0,0),('127.0.0.1',2053)); print(s.recvfrom(512)[0].hex())"
```

You should see `04d280000000000000000000` (`0x04d2` = `1234`, `0x8000` = `QR=1`).

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `<HHHHHH` or `=HHHHHH` instead of `!HHHHHH`** — little-endian puts bytes in the wrong
  order, turning `1234` (`0x04d2`) into `53764` (`0xd204`).
- **Shifting `QR` by 7 instead of 15** — `QR` is the top bit of the 16-bit flags word (`1 << 15`),
  or the top bit of the first flags *byte* (`1 << 7`). Don't mix the two conventions.
- **Returning more or fewer than 12 bytes** — check `len(header) == 12`.
