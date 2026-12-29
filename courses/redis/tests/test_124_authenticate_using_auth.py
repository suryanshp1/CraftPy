"""Stage 124 — Clients regain access immediately after authenticating with AUTH."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, RespError, free_port


def test_authenticate_using_auth():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as admin:
            admin.cmd("ACL", "SETUSER", "default", ">mysecret", logs=prog.logs)
        with RedisClient(port) as client:
            res = client.cmd("PING", logs=prog.logs)
            check(isinstance(res, RespError) and "NOAUTH" in res.message, "blocked before AUTH", prog.logs())
            expect_eq(client.cmd("AUTH", "mysecret", logs=prog.logs), "OK", "AUTH single arg", prog.logs())
            expect_eq(client.cmd("PING", logs=prog.logs), "PONG", "PING after AUTH", prog.logs())
            expect_eq(client.cmd("SET", "k", "v", logs=prog.logs), "OK", "SET after AUTH", prog.logs())
            expect_eq(client.cmd("GET", "k", logs=prog.logs), "v", "GET after AUTH", prog.logs())
