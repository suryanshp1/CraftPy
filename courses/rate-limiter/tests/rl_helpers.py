"""Helpers shared by the Rate Limiter stage tests."""

from __future__ import annotations

import http.client
import json

from harness import check, expect_eq, fail, run_program


def run_sim(*args: object, lines: list[str], timeout: float = 10) -> list[str]:
    """Run ``python -m app.main sim *args`` with stdin lines and return non-empty output lines."""
    payload = "\n".join(lines) + ("\n" if lines else "")
    res = run_program("sim", *args, input=payload, timeout=timeout)
    if res.returncode != 0:
        fail(
            f"Expected exit code 0 for `sim {' '.join(map(str, args))}`, got {res.returncode}.",
            res.logs,
        )
    return [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]


def assert_decisions(actual_lines: list[str], expected: list[str], label: str = "decisions") -> None:
    expect_eq(actual_lines, expected, label)


def parse_stats_output(actual_lines: list[str]) -> tuple[list[str], dict]:
    check(len(actual_lines) >= 1, "Expected at least a STATS line in stdout, got empty output.")
    last = actual_lines[-1]
    check(
        last.startswith("STATS "),
        f"Expected final line to start with 'STATS ', got {last!r}.",
    )
    raw = last[len("STATS "):].strip()
    try:
        stats = json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON in STATS line ({exc}): {last!r}")
    return actual_lines[:-1], stats


def http_request(
    port: int,
    path: str = "/",
    method: str = "GET",
    headers: dict[str, str] | None = None,
    timeout: float = 5,
) -> tuple[int, dict[str, str], dict]:
    """Send one HTTP/1.1 request to 127.0.0.1:port and return (status, lower_headers, json_body)."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request(method, path, headers=headers or {})
        resp = conn.getresponse()
        raw = resp.read().decode("utf-8", errors="replace")
        hdrs = {k.lower(): v for k, v in resp.getheaders()}
        try:
            body = json.loads(raw)
        except json.JSONDecodeError as exc:
            fail(f"Expected JSON body from {method} {path}, got ({exc}): {raw!r}")
        return resp.status, hdrs, body
    finally:
        conn.close()
