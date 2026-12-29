---
order: 6
id: parse-question-section
title: Parse question section
difficulty: easy
extension: base
estimate: 20
concepts:
  - label decoding
  - binary parsing
  - offset tracking
test: test_06_parse_question.py
hints:
  - Start reading the question section at byte offset `12` (right after the header).
  - "Read one length byte at a time: while `length != 0`, slice `data[pos+1 : pos+1+length]` as a
    label and advance `pos` by `1 + length`."
  - |-
    After the `0x00` terminator, advance past it and unpack the 4-byte `QTYPE` and `QCLASS`:
    ```python
    def decode_name(data: bytes, offset: int) -> tuple[str, int]:
        labels = []
        pos = offset
        while data[pos] != 0:
            length = data[pos]
            labels.append(data[pos + 1 : pos + 1 + length].decode("ascii"))
            pos += 1 + length
        return ".".join(labels), pos + 1
    ```
ref_files:
  - app/main.py
check:
  question: What tells the DNS parser where `QNAME` ends when reading an uncompressed domain name?
  options:
    - A fixed 32-byte field width
    - A label length byte equal to `0x00`
    - A trailing `\r\n` delimiter
  answer: 1
  explanation: After stepping through each length-prefixed label, a `0x00` byte marks the root and
    ends QNAME right before QTYPE and QCLASS.
---

Now let's stop hardcoding `example.com`! In this stage you parse the incoming **question
section** so your server answers whatever domain name the client asks for.

## Your task

Read `QDCOUNT` questions from the request packet starting at byte offset `12`. For each
question:

1. Echo the question (`name`, `qtype`, `qclass`) in the response's question section.
2. Generate an `A` record answer (`rtype=1`, `rclass=1`, `ttl=60`, `rdata=b"\x08\x08\x08\x08"`) for
   that exact domain name in the response's answer section.
3. Set `QDCOUNT` and `ANCOUNT` in the response header to match.

## Parsing length-prefixed labels

Walking a DNS name is like walking a tiny linked list of slices:

```
offset:  12   13 14 15   16   17 18 ... 33   34   35 36 37   38
bytes:  [03] [a  b  c ] [11] [l  o  ...  e] [03] [c  o  m ] [00]
         ^               ^                   ^               ^
         len=3           len=17 (0x11)       len=3           end!
```

When `data[pos] == 0`, the name ends and the next field (`QTYPE`) starts at `pos + 1`.

## Step by step

1. Implement `decode_name(data, offset)` returning `(domain_name, next_offset)`.
2. Loop `for _ in range(header.qdcount):`:
   - Decode the name and update `offset`.
   - Unpack `qtype, qclass = struct.unpack_from("!HH", data, offset)` and add `4` to `offset`.
   - Append `(name, qtype, qclass)` to a `questions` list.
3. Build the response question and answer bytes from that list instead of hardcoding
   `"example.com"`.

## Try it yourself

```bash
dig @127.0.0.1 -p 2053 example.org +norec
```

You should see both the question and the answer for `example.org.`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Off-by-one after `0x00`** — returning `pos` instead of `pos + 1` leaves `QTYPE` shifted by
  one byte.
- **Decoding the whole packet as UTF-8** — `QTYPE`, `QCLASS`, and length bytes are raw binary; only
  slice and decode the label bytes themselves.
- **Forgetting to update `offset` by `+4`** after reading `QTYPE` and `QCLASS`.
