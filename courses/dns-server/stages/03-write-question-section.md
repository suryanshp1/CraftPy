---
order: 3
id: write-question-section
title: Write question section
difficulty: medium
extension: base
estimate: 25
concepts:
  - DNS labels
  - question section
  - QTYPE
  - QCLASS
test: test_03_write_question.py
hints:
  - Domain names are NOT null-terminated C strings with dots. Each label between dots is prefixed by
    its 1-byte length, and the whole name ends with `\x00`.
  - "`example.com` encodes as `b'\\x07example\\x03com\\x00'` (7 = `0x07`, 3 = `0x03`)."
  - >-
    Append the 4-byte `QTYPE` and `QCLASS` right after the encoded name, and set `QDCOUNT = 1` in
    the header:

    ```python

    def encode_name(domain: str) -> bytes:
        out = bytearray()
        for label in domain.split("."):
            raw = label.encode("ascii")
            out.append(len(raw))
            out.extend(raw)
        out.append(0)
        return bytes(out)

    question = encode_name("example.com") + struct.pack("!HH", 1, 1)

    ```
ref_files:
  - app/main.py
check:
  question: How is the domain name `codecrafters.io` encoded in a DNS Question QNAME?
  options:
    - 'Null-terminated ASCII: "codecrafters.io\0"'
    - "Length-prefixed labels ending in a zero byte: \\x0ccodecrafters\\x02io\\x00"
    - 'JSON array: ["codecrafters", "io"]'
  answer: 1
  explanation: RFC 1035 prefixes each label with its 1-byte length (<=63) and terminates the sequence
    with a 0x00 root label byte.
---

A DNS response normally repeats the **question** it is answering right after the 12-byte header.
In this stage you add a hardcoded question section for **`example.com`**.

## Your task

Return a DNS packet containing:

1. The 12-byte header from stage 2, now with `QDCOUNT = 1`.
2. A single question entry:
   - `QNAME`: `example.com` (encoded as DNS labels)
   - `QTYPE`: `1` (`A` record — IPv4 address)
   - `QCLASS`: `1` (`IN` — Internet)

## Question wire layout (RFC 1035 §4.1.2)

```
+--------------------------------------------+
|   QNAME  (length-prefixed labels + 0x00)   |  variable length
+--------------------------------------------+
|   QTYPE  (16-bit big-endian uint)          |  2 bytes
+--------------------------------------------+
|   QCLASS (16-bit big-endian uint)          |  2 bytes
+--------------------------------------------+
```

Notice there are **no dots** on the wire! Instead, each label is written as `[length][bytes]`,
and a single `0x00` byte marks the end of the name:

```
example.com
  -> 7 "example"  3 "com"  0
  -> \x07example\x03com\x00
```

## Step by step

1. Write an `encode_name(domain)` helper that splits on `"."`, prefixes each ASCII label with
   its byte length (`len(label)`), and appends `b"\x00"`.
2. Encode the question as `encode_name("example.com") + struct.pack("!HH", 1, 1)`.
3. Update your header's `QDCOUNT` from `0` to `1`.
4. Send `header + question` back to `source`.

## Try it yourself

```bash
dig @127.0.0.1 -p 2053 example.com +norec
```

You should see `QUESTION SECTION:` listing `example.com. IN A` with no parse warning.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Leaving literal dots in `QNAME`** — `b"example.com\x00"` fails because the first byte
  `'e'` (101) is interpreted as a 101-byte label!
- **Forgetting the trailing `0x00` byte** — the parser reads into `QTYPE`/`QCLASS` looking for the
  end of the name.
- **Forgetting to bump `QDCOUNT` to `1`** — clients only read as many questions as `QDCOUNT` says.
