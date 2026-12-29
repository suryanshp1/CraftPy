"""Stage 44 — XADD validates entry IDs (> 0-0 and strictly greater than last ID)."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, RespError, free_port


def test_validate_stream_ids():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            err0 = c.cmd("XADD", "s", "0-0", "k", "v", logs=prog.logs)
            check(isinstance(err0, RespError) and "0-0" in err0.message, f"Expected 0-0 error, got {err0!r}", prog.logs())
            expect_eq(c.cmd("XADD", "s", "1-1", "k", "v", logs=prog.logs), "1-1", "valid 1-1", prog.logs())
            err_eq = c.cmd("XADD", "s", "1-1", "k", "v2", logs=prog.logs)
            check(isinstance(err_eq, RespError) and "equal or smaller" in err_eq.message, f"Expected monotonic error, got {err_eq!r}", prog.logs())
            err_lt = c.cmd("XADD", "s", "0-9", "k", "v3", logs=prog.logs)
            check(isinstance(err_lt, RespError), f"Expected error for smaller id, got {err_lt!r}", prog.logs())
