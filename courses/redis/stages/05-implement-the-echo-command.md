---
order: 5
id: implement-the-echo-command
title: Implement the ECHO command
difficulty: medium
extension: base
estimate: 25
concepts:
  - RESP2 parser
  - bulk strings
  - arrays
test: test_05_implement_the_echo_command.py
hints:
  - Parse `*N\r\n`, then read `N` bulk strings of exact length `L` plus trailing `\r\n`.
  - Uppercase `args[0]` when dispatching commands.
  - Encode the reply as `f"${len(msg)}\r\n".encode() + msg + b"\r\n"`.
ref_files:
  - app/resp.py
  - app/main.py
check:
  question: How is the bulk string `"hey"` encoded in RESP2?
  options:
    - "`+hey\\r\\n`"
    - "`$3\\r\\nhey\\r\\n`"
    - "`*3\\r\\nhey\\r\\n`"
  answer: 1
  explanation: Bulk strings prefix the raw byte length with `$`, so binary payloads containing `\r\n`
    remain unambiguous.
---

Parse RESP2 command arrays and implement `ECHO <message>` returning a bulk string.

## What you need to know

Commands always arrive as a RESP2 array (`*<count>\r\n`) of bulk strings (`$<len>\r\n<bytes>\r\n`). Command names are case-insensitive (`ECHO`, `echo`, `EcHo`). Bulk strings carry an exact byte length so they are binary-safe and support empty strings (`$0\r\n\r\n`).

## Wire format example

```text
Client: *2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n
Server: $3\r\nhey\r\n
```

## Step by step

1. Parse the command and arguments for **Implement the ECHO command** in `app/resp.py` and dispatch it to `app/resp.py` from `app/main.py`.
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/resp.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 5`.
4. Confirm your implementation covers these test cases: `echo command`.
5. Run `python tester.py 5` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 5
```

## Common mistakes

- Splitting on spaces breaks values containing spaces or newlines.
- Forgetting the empty string case: `$0\r\n\r\n` is valid and has length 0.
