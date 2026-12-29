---
order: 13
id: include-fetch-in-apiversions
title: Include Fetch in ApiVersions
difficulty: medium
extension: consuming-messages
estimate: 10
concepts:
  - ApiVersions
  - Fetch
  - API key 1
test: test_13_apiversions_fetch.py
hints:
  - Add `(1, 0, 16)` to `SUPPORTED_APIS`.
  - "Break the stage down by checking these test scenarios one by one: `api versions includes
    fetch`."
ref_files:
  - app/main.py
---

Consumers read messages from a Kafka broker using the **`Fetch` API (key `1`, version `16`)**.
Before a consumer ever calls `Fetch`, it performs an `ApiVersions` **capability handshake** so both client and broker agree on the highest compatible wire format without guessing.

First, advertise it in `ApiVersions`.

## Your task

Add `Fetch` to the `api_keys` list returned by `ApiVersions`:

- `api_key`: `1`
- `min_version`: `0`
- `max_version`: `16`

## Step by step

1. Add `(1, 0, 16)` to `SUPPORTED_APIS`.

## Run the tests

```bash
python tester.py
```

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 13
python tester.py 13
```

## Common mistakes

- **Wrong max version for `Fetch`** — advertise `api_key=1, min_version=0, max_version=16` so v16 consumers accept the broker.
- **Forgetting `COMPACT_ARRAY` length encoding** — flexible `api_keys` array length is encoded as `len(apis) + 1` (unsigned varint).
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `ApiVersions, Fetch, API key 1`.
