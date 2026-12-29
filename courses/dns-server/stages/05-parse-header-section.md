---
order: 5
id: parse-header-section
title: Parse header section
difficulty: hard
extension: base
estimate: 30
concepts:
  - struct.unpack_from
  - bit masking
  - OPCODE
  - RD
  - RCODE
test: test_05_parse_header.py
hints:
  - Unpack the first 12 bytes of the incoming packet with `struct.unpack_from('!HHHHHH', data, 0)`.
  - "Extract bit fields from the 16-bit `flags` integer using right-shift (`>>`) and mask (`&`):
    `opcode = (flags >> 11) & 0xF`, `rd = (flags >> 8) & 0x1`."
  - |-
    Set `RCODE` based on `OPCODE`:
    ```python
    packet_id, flags, qdcount, ancount, nscount, arcount = struct.unpack_from("!HHHHHH", data, 0)
    opcode = (flags >> 11) & 0xF
    rd = (flags >> 8) & 0x1
    rcode = 0 if opcode == 0 else 4  # 4 = Not Implemented
    ```
ref_files:
  - app/main.py
check:
  question: Why must a DNS server echo back the client’s 16-bit header `ID` unchanged?
  options:
    - UDP has no connection handshake, so clients use `ID` to match incoming replies to pending
      queries
    - The ID encodes the IPv4 subnet mask
    - Firewalls drop packets whose ID is even
  answer: 0
  explanation: Multiple concurrent UDP lookups share a socket; the 16-bit transaction ID correlates
    each response with its original query.
---

Up to now your server ignored the bytes the client actually sent and returned a hardcoded `ID`.
Real clients use the header `ID` to match replies to requests, and pass flags like `OPCODE` and
`RD` (Recursion Desired).

## Your task

Parse the incoming 12-byte DNS header and build your response header by mimicking its fields:

| Field | Response value |
| --- | --- |
| `ID` | Same as request |
| `QR` | `1` (response) |
| `OPCODE` | Same as request |
| `AA`, `TC`, `RA`, `Z` | `0` |
| `RD` | Same as request |
| `RCODE` | `0` if `OPCODE == 0`, otherwise `4` (Not Implemented) |
| `NSCOUNT`, `ARCOUNT` | `0` |

## Extracting bit fields from `flags`

Remember the 16-bit flags layout:

```
bit:  15   14 13 12 11   10   9   8   7   6  5  4   3  2  1  0
     +----+-------------+----+----+----+----+--------+----------+
     | QR |   OPCODE    | AA | TC | RD | RA |   Z    |  RCODE   |
     +----+-------------+----+----+----+----+--------+----------+
```

To read any field: **shift it down to bit 0**, then **mask off the higher bits**:

```python
qr     = (flags >> 15) & 0x1   # 1 bit
opcode = (flags >> 11) & 0xF   # 4 bits (0b1111 = 0xF = 15)
rd     = (flags >>  8) & 0x1   # 1 bit
```

And to pack them back into `flags`:

```python
flags = (
    ((qr & 0x1) << 15)
    | ((opcode & 0xF) << 11)
    | ((rd & 0x1) << 8)
    | (rcode & 0xF)
)
```

## Step by step

1. Check that `len(data) >= 12` before unpacking.
2. Unpack `(packet_id, flags, qdcount, ancount, nscount, arcount)` with `struct.unpack_from("!HHHHHH", data, 0)`.
3. Extract `opcode` and `rd`.
4. Compute `rcode = 0 if opcode == 0 else 4`.
5. Pass `packet_id`, `qr=1`, `opcode`, `rd`, and `rcode` into your header packer.

## Run the tests

```bash
python tester.py
```

The tester sends multiple randomized combinations of `ID`, `OPCODE`, and `RD`, including
non-zero opcodes (`1`, `2`, and random `3..15`).

## Common mistakes

- **Forgetting `& 0xF` when extracting `OPCODE`** — leaves the `QR` bit attached if it were set.
- **Wrong shift amount** — double-check that `OPCODE` starts at bit 11 (bits 14..11) and `RD` is at
  bit 8.
- **Returning `RCODE = 0` for non-zero `OPCODE`** — RFC 1035 specifies `4` (Not Implemented) for
  unsupported opcodes.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `2053`):

```bash
python tester.py --only 5
python tester.py 5
```
