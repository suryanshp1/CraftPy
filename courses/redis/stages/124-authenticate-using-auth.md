---
order: 124
id: authenticate-using-auth
title: Authenticate using AUTH
difficulty: medium
extension: authentication
estimate: 15
concepts:
  - end-to-end AUTH
  - session state
test: test_124_authenticate_using_auth.py
hints:
  - Verify both `AUTH <password>` and `AUTH <username> <password>` unlock the connection.
  - Make sure other unauthenticated connections stay blocked.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `authentication` — builds on the base server.

Mark the client authenticated after a valid `AUTH` so all subsequent commands succeed.

## What you need to know

Set `client.authed = True` and `client.username = uname`, then reply `+OK\r\n`.

## Wire format example

```text
NOAUTH -> AUTH mysecret -> OK -> PING -> PONG
```

## Step by step

1. Parse the command and arguments for **Authenticate using AUTH** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 124`.
4. Confirm your implementation covers these test cases: `authenticate using auth`.
5. Run `python tester.py 124` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 124
```

## Common mistakes

- Setting authentication globally instead of per-connection!
