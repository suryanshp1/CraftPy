---
order: 4
id: write-answer-section
title: Write answer section
difficulty: easy
extension: base
estimate: 20
concepts:
  - resource records
  - TTL
  - RDLENGTH
  - RDATA
  - IPv4
test: test_04_write_answer.py
hints:
  - An answer (resource record) starts with `NAME`, then `TYPE` (2B), `CLASS` (2B), `TTL` (4B),
    `RDLENGTH` (2B), and `RDATA` (`RDLENGTH` bytes).
  - Use `struct.pack('!HHIH', rtype, rclass, ttl, len(rdata))` — notice the `I` (32-bit unsigned
    int) for `TTL`.
  - |-
    For an IPv4 `A` record pointing to `8.8.8.8` with a 60-second TTL:
    ```python
    rdata = b"\x08\x08\x08\x08"  # or socket.inet_aton("8.8.8.8")
    answer = encode_name("example.com") + struct.pack("!HHIH", 1, 1, 60, len(rdata)) + rdata
    ```
ref_files:
  - app/main.py
check:
  question: For an IPv4 `A` record in a DNS answer section, what value must `RDLENGTH` be?
  options:
    - 2 bytes
    - 4 bytes
    - 16 bytes
  answer: 1
  explanation: An IPv4 address is 32 bits = 4 bytes packed in network byte order (`socket.inet_aton`).
---

Time to actually answer the question! Right after the question section comes the **answer
section**, which holds one or more DNS **resource records** (RRs).

## Your task

Return a DNS packet containing:

1. Header with `QR = 1`, `QDCOUNT = 1`, `ANCOUNT = 1`.
2. Question section for `example.com` (`A`, `IN`).
3. Answer section with an `A` record for `example.com`:
   - `NAME`: `example.com`
   - `TYPE`: `1` (`A`)
   - `CLASS`: `1` (`IN`)
   - `TTL`: `60` (any positive 32-bit integer)
   - `RDLENGTH`: `4`
   - `RDATA`: `8.8.8.8` (`b"\x08\x08\x08\x08"`)

## Resource record wire layout (RFC 1035 §4.1.3)

```
+--------------------------------------------+
|   NAME     (encoded labels + 0x00)         |  variable
+--------------------------------------------+
|   TYPE     (16-bit big-endian uint)        |  2 bytes
+--------------------------------------------+
|   CLASS    (16-bit big-endian uint)        |  2 bytes
+--------------------------------------------+
|   TTL      (32-bit big-endian uint)        |  4 bytes
+--------------------------------------------+
|   RDLENGTH (16-bit big-endian uint)        |  2 bytes
+--------------------------------------------+
|   RDATA    (raw bytes; IPv4 = 4 bytes)     |  RDLENGTH bytes
+--------------------------------------------+
```

For an `A` record, `RDATA` is **not** the ASCII string `"8.8.8.8"` — it is the four raw octets
`b"\x08\x08\x08\x08"`.

## Step by step

1. Write a `build_answer(name, rtype, rclass, ttl, rdata)` helper using `struct.pack("!HHIH", ...)`.
2. Build an answer for `"example.com"` with `rtype=1`, `rclass=1`, `ttl=60`, and
   `rdata=b"\x08\x08\x08\x08"`.
3. Update `ANCOUNT` in the header to `1`.
4. Send `header + question + answer`.

## Try it yourself

```bash
dig @127.0.0.1 -p 2053 example.com +norec
```

You should see an `ANSWER SECTION:` line:

```
example.com.  60  IN  A  8.8.8.8
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Encoding `TTL` as `H` (2 bytes) instead of `I` (4 bytes)** — shifts `RDLENGTH` and `RDATA`
  out of alignment.
- **Sending `"8.8.8.8".encode()` (7 ASCII bytes)** instead of `socket.inet_aton("8.8.8.8")` (4 bytes).
- **Forgetting to set `ANCOUNT = 1`** — clients ignore the answer bytes if `ANCOUNT` is `0`.
