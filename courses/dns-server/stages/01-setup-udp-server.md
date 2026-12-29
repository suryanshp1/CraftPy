---
order: 1
id: setup-udp-server
title: Setup UDP server
difficulty: very_easy
extension: base
estimate: 15
concepts:
- UDP
- SOCK_DGRAM
- ports
- datagrams
test: test_01_setup_udp_server.py
hints:
- Unlike TCP (`SOCK_STREAM`), UDP uses `socket.SOCK_DGRAM` and has no `listen()` or `accept()` step.
- Call `udp_socket.recvfrom(512)` in a loop — it returns `(data, source)` where `source` is the sender's
  `(ip, port)` tuple.
- "The whole stage fits in a few lines:\n```python\nimport socket\n\nudp_socket = socket.socket(socket.AF_INET,\
  \ socket.SOCK_DGRAM)\nudp_socket.bind((\"127.0.0.1\", 2053))\nwhile True:\n    data, source = udp_socket.recvfrom(512)\n\
  \    udp_socket.sendto(b\"\", source)\n```"
ref_files:
- app/main.py
check:
  question: How many bytes long is a fixed DNS message header?
  options:
  - 8 bytes
  - 12 bytes
  - 16 bytes
  answer: 1
  explanation: 'Every DNS header is exactly 12 bytes: six 16-bit big-endian unsigned integers (ID, FLAGS,
    QDCOUNT, ANCOUNT, NSCOUNT, ARCOUNT).'
---

DNS runs over **UDP** because a typical lookup fits in a single small packet and needs to finish
in one round trip with no connection handshake. In this stage you stand up a UDP server on
**`127.0.0.1:2053`** that accepts a datagram and sends a reply back.

## Your task

Make `python -m app.main` bind a UDP socket to `127.0.0.1:2053`, wait for incoming datagrams,
and reply to the sender with a UDP packet (an empty `b""` reply is enough for this stage).

## What you need to know

**TCP vs UDP:**

- With **TCP**, you `listen()`, `accept()` a connection, then `recv()` / `sendall()` on a stream.
- With **UDP**, there are no connections. Every packet (**datagram**) is self-contained and
  carries its sender's address.
- `recvfrom(512)` reads up to 512 bytes (the classic RFC 1035 UDP DNS limit) and returns
  `(data, source)`.
- `sendto(payload, source)` sends your reply back to that exact sender.

We use port **2053** instead of standard DNS port **53** so you don't need admin/root privileges.

## Step by step

1. Open `app/main.py` and inspect the starter comments in `main()`.
2. Import `socket`.
3. Create a UDP socket with `socket.socket(socket.AF_INET, socket.SOCK_DGRAM)`.
4. Bind it to `("127.0.0.1", 2053)`.
5. Loop forever: call `data, source = udp_socket.recvfrom(512)` and send `b""` back with
   `udp_socket.sendto(b"", source)`.

## Try it yourself

Start your server in one terminal:

```bash
python -m app.main
```

In a second terminal, send a UDP packet with Python:

```bash
python -c "import socket; s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.settimeout(2); s.sendto(b'hi',('127.0.0.1',2053)); print(s.recvfrom(512))"
```

You should see `(b'', ('127.0.0.1', 2053))`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `socket.create_server()`** — that creates a TCP socket, not UDP. Use `socket.SOCK_DGRAM`.
- **Forgetting the `while True:` loop** — replying once and exiting works for a single query but
  breaks as soon as a test sends two queries.
- **Address already in use** — stop any old server process running on port 2053 (`Ctrl+C`).

### Wire layout — 12-byte DNS header

```text
 0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                      ID                       |  bytes 0-1
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|QR|   OPCODE  |AA|TC|RD|RA|   Z    |   RCODE   |  bytes 2-3
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    QDCOUNT                    |  bytes 4-5
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    ANCOUNT                    |  bytes 6-7
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    NSCOUNT                    |  bytes 8-9
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
|                    ARCOUNT                    |  bytes 10-11
+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+--+
```
