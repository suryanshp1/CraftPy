---
order: 7
id: parse-compressed-packet
title: Parse compressed packet
difficulty: medium
extension: base
estimate: 30
concepts:
  - DNS name compression
  - 0xC0 pointer
  - multi-question packets
  - cycle guard
test: test_07_parse_compressed.py
hints:
  - If `(length & 0xC0) == 0xC0`, the two bytes form a **compression pointer**, not a label. The
    14-bit offset is `((length & 0x3F) << 8) | data[pos + 1]`.
  - Save `next_offset = pos + 2` **only on the first jump**! Subsequent jumps (chained pointers)
    must not overwrite where the caller continues reading `QTYPE`/`QCLASS`.
  - |-
    Track `seen` offsets to guard against malformed pointer loops:
    ```python
    if (length & 0xC0) == 0xC0:
        ptr = ((length & 0x3F) << 8) | data[pos + 1]
        if next_offset is None:
            next_offset = pos + 2
        pos = ptr
        continue
    ```
ref_files:
  - app/main.py
check:
  question: In RFC 1035 DNS name compression, what do the top two bits `11` (`0xC0`) of a length byte mean?
  options:
    - The label is UTF-8 encoded
    - This byte plus the next byte form a 14-bit offset pointer back into the packet
    - The query requires TCP fallback
  answer: 1
  explanation: Normal labels are at most 63 bytes (top two bits 00). Top bits 11 signal a 2-byte
    pointer whose lower 14 bits give the target offset.
---

DNS packets try hard to stay under 512 bytes. When multiple domain names share a suffix — like
`abc.longassdomainname.com` and `def.longassdomainname.com` — RFC 1035 avoids repeating the suffix
by inserting a 2-byte **compression pointer**.

## Your task

Upgrade `decode_name()` to handle **compression pointers** (including chained pointers) and
multi-question packets (`QDCOUNT > 1`).

In your **response**, encode all question and answer names **uncompressed** so clients and the
upstream forwarding stage always receive clean, self-contained names.

## How DNS name compression works (RFC 1035 §4.1.4)

Normal labels are at most 63 bytes long, so their length byte always starts with binary `00`
(`0x00..0x3F`). A compression pointer sets the top two bits to `11` (`0xC0`):

```
+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+
| 1 | 1 |                14-bit OFFSET                          |
+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+
  byte pos                        byte pos + 1
```

Example packet with 2 questions:

```
Offset 12:  \x03abc \x11longassdomainname \x03com \x00  <QTYPE> <QCLASS>
                    ^
                    offset 16 (0x10)

Offset 39:  \x03def \xC0\x10                            <QTYPE> <QCLASS>
                    ^^^^^^^^                            ^
                    jump to 16 -> longassdomainname.com next_offset = 39 + 4 + 2 = 45!
```

When reading Question 2:

1. Read label `"def"`.
2. See `0xC0 0x10` — top two bits are `11`, offset is `16`.
3. Remember `next_offset = pos + 2` (right after the 2-byte pointer — there is **no** trailing
   `0x00` after a pointer!).
4. Jump `pos = 16` and keep reading labels until `0x00`.
5. Return `("def.longassdomainname.com", next_offset)`.

Chained pointers work automatically as long as you only record `next_offset` the **first** time
you jump.

## Step by step

1. Update `decode_name(data, offset)` to track `next_offset = None` and `seen = set()`.
2. Detect pointers with `(length & 0xC0) == 0xC0`.
3. Compute `ptr = ((length & 0x3F) << 8) | data[pos + 1]`.
4. Raise `ValueError` if `pos in seen` or if an offset falls outside `len(data)`.
5. Make sure your server loops over all `header.qdcount` questions and emits an answer for each.

## Run the tests

```bash
python tester.py
```

The tester sends both a 2-question compressed packet and a 3-question **chained** pointer packet.

## Common mistakes

- **Expecting a `0x00` byte after a compression pointer** — pointers *terminate* the name on their
  own, so `QTYPE` starts immediately at `pos + 2`.
- **Overwriting `next_offset` on a second jump** — corrupts the caller's read position for
  chained pointers.
- **Masking with `0x3F` on the wrong byte** — mask the *first* byte (`length & 0x3F`), shift left
  8, then OR with the *second* byte (`data[pos + 1]`).

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `2053`):

```bash
python tester.py --only 7
python tester.py 7
```
