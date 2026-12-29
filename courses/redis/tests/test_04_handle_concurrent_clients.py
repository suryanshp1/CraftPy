"""Stage 4 — Handle multiple concurrent clients simultaneously."""
import threading
from harness import expect_eq, server
from redis_helpers import DEFAULT_PORT, RedisClient


def test_concurrent_clients():
    with server(port=DEFAULT_PORT) as prog:
        clients = [RedisClient(DEFAULT_PORT) for _ in range(5)]
        errors = []
        try:
            def worker(idx, cli):
                try:
                    for r in range(3):
                        res = cli.cmd("PING", logs=prog.logs)
                        if res != "PONG":
                            errors.append(f"client {idx} round {r}: got {res!r}")
                except Exception as exc:
                    errors.append(f"client {idx}: {exc}")

            threads = [threading.Thread(target=worker, args=(i, c)) for i, c in enumerate(clients)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=3)
            expect_eq(errors, [], "concurrent client errors", prog.logs())
        finally:
            for c in clients:
                c.close()
