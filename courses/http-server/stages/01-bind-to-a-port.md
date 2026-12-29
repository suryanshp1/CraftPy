---
order: 1
id: bind-to-a-port
title: Bind to a port
difficulty: very_easy
extension: base
estimate: 15
concepts:
- TCP
- sockets
- ports
test: test_01_bind_port.py
hints:
- '`socket.create_server(("localhost", 4221))` creates a socket, binds it to the address and starts listening
  — all in one call.'
- A server that returns from `main()` immediately exits. Call `server_socket.accept()` so the program
  waits for a client.
- 'The whole stage fits in three lines:

  ```python

  import socket

  server_socket = socket.create_server(("localhost", 4221))

  connection, address = server_socket.accept()

  ```'
ref_files:
- app/main.py
check:
  question: Why does this project listen on port 4221 instead of port 80?
  options:
  - HTTP/1.1 only works on ports above 1024
  - Ports below 1024 are privileged and require admin/root permissions on most OSes
  - Python's socket module blocks port 80 by default
  answer: 1
  explanation: Ports 0–1023 are privileged system ports. Using 4221 lets any local user bind and test
    safely without sudo.
---

Every HTTP request travels over a **TCP connection**. Before you can speak HTTP you need a
program that waits for those connections. In this stage you build exactly that: a TCP server
listening on port **4221**.

## Your task

Make `python -m app.main` start a TCP server on port `4221` and accept a connection.

The tester starts your program, then tries to connect to `localhost:4221`. If the connection
succeeds, you pass.

## What you need to know

**TCP** is a reliable, ordered stream of bytes between two programs. One side *listens*
(the server) and the other side *connects* (the client). HTTP is just text that the two sides
agree to send over this stream.

A **port** is a number from 0 to 65535 that tells the operating system which program on the
machine should receive a connection. Web servers usually use 80 or 443; we use 4221 so you
don't need admin rights.

A server socket goes through four steps:

1. **create** a socket object,
2. **bind** it to an address (host + port),
3. **listen** so the OS queues incoming connections,
4. **accept** a connection — this call *blocks* (waits) until a client connects.

Python's `socket.create_server()` does steps 1–3 for you.

## Step by step

1. Open `app/main.py` in your IDE. Read the comments in `main()`.
2. Import the `socket` module.
3. Create a server socket bound to `("localhost", 4221)`.
4. Call `accept()` on it so the program waits for a client instead of exiting.

## Try it yourself

Run the program in one terminal:

```bash
python -m app.main
```

In a second terminal, connect to it:

```bash
curl -v http://localhost:4221
```

curl will say it connected (`Connected to localhost ... port 4221`) and then complain that the
server sent nothing back. That's fine — sending a response is the next stage.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **"Address already in use"** — an old copy of your server is still running. Stop it with
  `Ctrl+C` in its terminal (or close that terminal) and try again.
- **The program exits straight away** — you created the socket but never called `accept()`.
- **Using `http.server` or Flask** — the point of this project is to build those pieces
  yourself, so stick to `socket`.
