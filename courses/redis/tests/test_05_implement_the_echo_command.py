"""Stage 5 — Implement ECHO returning a RESP2 bulk string."""
from harness import expect_eq, server
from redis_helpers import DEFAULT_PORT, RedisClient, encode_command, send_and_read_raw


def test_echo_command():
    with server(port=DEFAULT_PORT) as prog:
        raw = send_and_read_raw(DEFAULT_PORT, encode_command("ECHO", "hey"))
        expect_eq(raw, b"$3\r\nhey\r\n", "raw ECHO response", prog.logs())
        with RedisClient(DEFAULT_PORT) as c:
            expect_eq(c.cmd("ECHO", "hello world", logs=prog.logs), "hello world", "ECHO phrase", prog.logs())
            expect_eq(c.cmd("echo", "", logs=prog.logs), "", "ECHO empty string", prog.logs())
