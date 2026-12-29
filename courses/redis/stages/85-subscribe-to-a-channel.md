---
order: 85
id: subscribe-to-a-channel
title: Subscribe to a channel
difficulty: easy
extension: pub-sub
estimate: 20
concepts:
  - SUBSCRIBE
  - channels
test: test_85_subscribe_to_a_channel.py
hints:
  - "Keep per-connection `subscriptions: set[str]`."
  - Store channel subscribers as `(client_id, send_callback)` in the store.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `pub-sub` — builds on the base server.

Implement `SUBSCRIBE <channel>` adding the client to the channel and returning the 3-element subscription reply.

## What you need to know

For each subscribed channel, send `["subscribe", channel_name, total_subscription_count]`.

## Wire format example

```text
SUBSCRIBE news -> ["subscribe", "news", 1]
```

## Step by step

1. Parse the command and arguments for **Subscribe to a channel** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Switch subscribed sockets into pub/sub mode (restricting allowed commands) and isolate subscriber delivery queues so one slow consumer cannot stall others.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 85`.
4. Confirm your implementation covers these test cases: `subscribe single`.
5. Run `python tester.py 85` to confirm every earlier base and `pub-sub` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 85
```

## Common mistakes

- Returning `+OK` instead of the 3-element `["subscribe", ch, count]` array.
