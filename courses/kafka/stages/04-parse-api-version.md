---
order: 4
id: parse-api-version
title: Parse API Version
difficulty: medium
extension: base
estimate: 25
concepts:
  - api_version
  - error codes
  - UNSUPPORTED_VERSION
test: test_04_parse_api_version.py
hints:
  - ApiVersions supports versions `0` through `4`. Any version outside `0 <= api_version <= 4`
    returns error code `35` (`UNSUPPORTED_VERSION`).
  - "`error_code` is an `INT16` (`h`) placed immediately after `correlation_id` in the response."
  - |-
    ```python
    error_code = 0 if 0 <= api_version <= 4 else 35
    body = struct.pack(">ih", correlation_id, error_code)
    conn.sendall(struct.pack(">i", len(body)) + body)
    ```
ref_files:
  - app/main.py
check:
  question: What error code must a Kafka broker return when `request_api_version` is outside `0..4`
    for `ApiVersions`?
  options:
    - "`0` (NONE)"
    - "`35` (UNSUPPORTED_VERSION)"
    - Close the socket silently
  answer: 1
  explanation: Returning error code `35` lets clients negotiate down to a mutually supported version cleanly.
---

Clients negotiate protocol versions with a broker by checking the `error_code` field returned
for a given `request_api_version`. If the broker doesn't support that version, it responds
with error code **`35`** (`UNSUPPORTED_VERSION`).

## Your task

Validate `request_api_version` from the request header:

- If `0 <= api_version <= 4`, set `error_code = 0` (`NONE`).
- Otherwise, set `error_code = 35` (`UNSUPPORTED_VERSION`).

Return a response containing:

- `message_size` (`INT32`): `6` (4 bytes for `correlation_id` + 2 bytes for `error_code`)
- `correlation_id` (`INT32`): echoed from the request
- `error_code` (`INT16`): `0` or `35`

## Why ApiVersions uses Response Header v0

In Kafka's flexible protocol versions (KIP-482), almost every response uses **Response Header
v1** (`correlation_id` + `TAG_BUFFER`). **`ApiVersions` is the famous exception**: it always
uses **Response Header v0** (`correlation_id` only, no `TAG_BUFFER`) so that even older
clients can always read the `error_code` when negotiating versions.

## Step by step

1. Unpack `api_key, api_version, correlation_id` from the request payload.
2. Compute `error_code = 0 if 0 <= api_version <= 4 else 35`.
3. Build `body = struct.pack(">ih", correlation_id, error_code)`.
4. Send `struct.pack(">i", len(body)) + body`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `INT32` for `error_code`** — Kafka error codes are always `INT16` (2 bytes).
- **Forgetting to update `message_size`** — `message_size` must now reflect the full response
  body length (`len(body)`).

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 4
python tester.py 4
```
