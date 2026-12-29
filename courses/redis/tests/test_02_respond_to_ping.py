"""Stage 2 — Respond to PING with RESP simple string +PONG\r\n."""
from harness import expect_eq, server
from redis_helpers import DEFAULT_PORT, RedisClient, send_and_read_raw, encode_command


def test_respond_to_ping():
    with server(port=DEFAULT_PORT) as prog:
        raw = send_and_read_raw(DEFAULT_PORT, encode_command("PING"))
        expect_eq(raw, b"+PONG\r\n", "raw PING response", prog.logs())
        with RedisClient(DEFAULT_PORT) as c:
            expect_eq(c.cmd("PING", logs=prog.logs), "PONG", "decoded PING", prog.logs())
