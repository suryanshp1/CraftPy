---
order: 8
id: forwarding-server
title: Forwarding Server
difficulty: medium
extension: base
estimate: 35
concepts:
  - argparse
  - UDP client
  - DNS forwarding
  - packet splitting
  - answer merging
test: test_08_forwarding_server.py
hints:
  - Parse `--resolver <ip:port>` with `argparse`, splitting host and port with
    `value.rpartition(':')`.
  - Many upstream DNS resolvers only handle **one question per packet**. Build a separate `QDCOUNT =
    1` query with an uncompressed domain name for each question, send it to the resolver, and
    collect its answers.
  - |-
    Merge all upstream answers back into a single response matching the client's original header:
    ```python
    answers = []
    for q in questions:
        fwd_header = build_header(req.packet_id, qr=0, opcode=req.opcode, rd=req.rd, qdcount=1)
        upstream.sendto(fwd_header + q.pack(), resolver_addr)
        reply, _ = upstream.recvfrom(4096)
        _h, _qs, fwd_answers = parse_message(reply)
        answers.extend(fwd_answers)
    ```
ref_files:
  - app/main.py
check:
  question: When a client sends a DNS packet containing 2 questions, why do many upstream resolvers
    prefer one question per forwarded query?
  options:
    - UDP forbids payloads over 64 bytes
    - Most public DNS servers reject or ignore packets with QDCOUNT > 1, so splitting and merging
      answers is safer
    - DNS answers cannot hold multiple resource records
  answer: 1
  explanation: Splitting multi-question requests into single-question upstream queries guarantees
    compatibility and lets you combine all returned answers.
---

Your server now speaks the full RFC 1035 wire format in both directions — except it still returns
a fake `8.8.8.8` answer. In this final stage you turn it into a real **forwarding DNS server**.

## Your task

Support an optional `--resolver <ip:port>` command-line flag:

```bash
python -m app.main --resolver 127.0.0.1:5353
```

When `--resolver` is provided (and `OPCODE == 0`):

1. Parse the incoming query (including any compression pointers and multiple questions).
2. For **each** question, send a separate UDP query with `QDCOUNT = 1` and an **uncompressed**
   question name to the upstream resolver.
3. Parse the upstream resolver's response (remember upstream answers may also use compression
   pointers — reuse your `decode_name()`!).
4. Merge all collected answers into **one** DNS response with:
   - The client's original `ID`, `OPCODE`, and `RD`
   - `QR = 1`, `RCODE = 0` (or the upstream error `RCODE` if non-zero)
   - `QDCOUNT = len(questions)` and `ANCOUNT = len(answers)`
   - All original questions (uncompressed) followed by all merged answers (uncompressed)
5. If `OPCODE != 0`, return `RCODE = 4` (Not Implemented) with no answers.
6. If `--resolver` is **not** passed, keep your existing stage 1–7 behavior so earlier tests keep
   passing!

## Why split multi-question packets?

Although RFC 1035 allows `QDCOUNT > 1`, almost no real upstream resolver (including Google
`8.8.8.8`, Cloudflare `1.1.1.1`, and `BIND`) answers more than one question per packet — they
reject it with `FORMERR`. Splitting each question into its own `QDCOUNT = 1` query and merging
the replies back guarantees every upstream resolver understands you:

```
Client                              Your Server                       Upstream Resolver
  |--- [Q1, Q2] (compressed) ---------->|                                    |
  |                                     |--- [Q1] (QDCOUNT=1) -------------->|
  |                                     |<-- [Q1, A1] -----------------------|
  |                                     |--- [Q2] (QDCOUNT=1) -------------->|
  |                                     |<-- [Q2, A2] -----------------------|
  |<-- [Q1, Q2, A1, A2] ----------------|                                    |
```

## Step by step

1. Import `argparse` and add `parser.add_argument("--resolver", ...)` parsing `<ip>:<port>` into
   `(host, int(port))`.
2. Create a second UDP socket for talking to the upstream resolver (set a timeout like `3.0`s so a
   dropped packet can't hang your server forever).
3. Write `parse_message(data)` so it parses both the question section and the **answer section**
   (name via `decode_name`, then `!HHIH` for `rtype, rclass, ttl, rdlength`, then `rdlength` bytes
   of `rdata`).
4. For each question, send a single-question query to `resolver_addr`, receive the reply, parse its
   answers, and extend your combined `answers` list.
5. Pack the merged header, questions, and answers and send the response back to `source`.

## Try it yourself

Run the local test suite — stage 8 spins up a fake upstream UDP resolver on a free localhost port,
so everything works 100% offline:

```bash
python tester.py --all
```

If you have internet access and want to see it work against a real resolver:

```bash
python -m app.main --resolver 1.1.1.1:53        # terminal 1
dig @127.0.0.1 -p 2053 example.com              # terminal 2
```

## Common mistakes

- **Forwarding the whole multi-question packet at once** — the tester verifies the upstream
  resolver receives one `QDCOUNT=1` packet per question.
- **Not decompressing the upstream response's answer `NAME`** — many resolvers compress answer
  names with `\xc0\x0c` pointing back to offset 12 (the question name).
- **Losing the upstream TTL or RDATA** — copy the exact `ttl` and `rdata` bytes returned by the
  upstream resolver instead of substituting `60` or `8.8.8.8`.
- **Reusing the listening socket to receive upstream replies** — keep a separate `upstream` UDP
  socket so client packets and resolver replies never get mixed up.
