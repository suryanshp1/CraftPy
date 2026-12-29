---
order: 6
id: implement-the-set-and-get-commands
title: Implement the SET & GET commands
difficulty: medium
extension: base
estimate: 25
concepts:
  - key-value store
  - null bulk string
  - thread safety
test: test_06_implement_the_set_and_get_commands.py
hints:
  - Protect your shared dict with a `threading.RLock()`.
  - '`SET` returns `b"+OK\r\n"`.'
  - '`GET` returns `b"$-1\r\n"` when the key does not exist.'
ref_files:
  - app/store.py
  - app/main.py
check:
  question: What must Redis return for `GET` when a key does not exist (or has expired)?
  options:
    - "`$0\\r\\n\\r\\n` (empty string)"
    - "`$-1\\r\\n` (null bulk string)"
    - "`-ERR missing\\r\\n`"
  answer: 1
  explanation: RESP2 distinguishes an empty string (`$0\r\n\r\n`) from a missing key (`$-1\r\n`).
---

Implement `SET <key> <value>` and `GET <key>` backed by a thread-safe dictionary.

## What you need to know

`SET` stores the value and returns the simple string `+OK\r\n`. `GET` returns the bulk string if present, or the RESP2 **null bulk string** `$-1\r\n` if missing.

## Wire format example

```text
SET foo bar -> +OK\r\n
GET foo -> $3\r\nbar\r\n
GET missing -> $-1\r\n
```


## Command execution flow

```text
"*3\r\n$3\r\nSET\r\n..." ──► RESP Parser ──► ["SET","foo","bar"]
                                                    │
"+OK\r\n" ◄── RESP Encoder ◄── store["foo"]="bar" ◄─┘
```

## Step by step

1. Parse the command and arguments for **Implement the SET & GET commands** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 6`.
4. Confirm your implementation covers these test cases: `set and get`.
5. Run `python tester.py 6` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 6
```

## Common mistakes

- Returning `""` (`$0\r\n\r\n`) instead of `$-1\r\n` for missing keys.
- Forgetting to lock shared state across client threads.
