---
order: 19
id: include-produce-in-apiversions
title: Include Produce in ApiVersions
difficulty: easy
extension: producing-messages
estimate: 10
concepts:
  - ApiVersions
  - Produce
  - API key 0
test: test_19_apiversions_produce.py
hints:
  - Add `(0, 0, 11)` to `SUPPORTED_APIS`.
  - "Break the stage down by checking these test scenarios one by one: `api versions includes
    produce`."
ref_files:
  - app/main.py
---

Producers write message batches to a Kafka broker using the **`Produce` API (key `0`, version
`11`)**. First, advertise it in `ApiVersions`.

## Your task

Add `Produce` to the `api_keys` array returned by `ApiVersions`:

- `api_key`: `0`
- `min_version`: `0`
- `max_version`: `11`

## Step by step

1. Add `(0, 0, 11)` to `SUPPORTED_APIS`.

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
python tester.py --only 19
python tester.py 19
```

## Common mistakes

- **Advertising the wrong API key for `Produce`** — `Produce` is key `0` (not `1`, which is `Fetch`), supporting `0..11`.
- **Dropping earlier API entries** — keep `ApiVersions` (18), `DescribeTopicPartitions` (75), and `Fetch` (1) listed alongside `Produce` (0).
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `ApiVersions, Produce, API key 0`.
