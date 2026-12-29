"""Helpers shared by the Tokenizer stage tests."""

from __future__ import annotations

import json

from harness import check, fail, run_program


def run_ok(*args: object, input: str | bytes | None = None):
    res = run_program(*args, input=input)
    if res.returncode != 0:
        fail(
            f"Expected exit code 0 when running {list(map(str, args))}, got {res.returncode}.",
            res.logs,
        )
    return res


def parse_int_list(stdout: str, logs: str | None = None) -> list[int]:
    text = stdout.strip()
    if not text:
        return []
    out: list[int] = []
    for tok in text.split():
        try:
            out.append(int(tok))
        except ValueError:
            fail(
                f"Expected space-separated integers, but found {tok!r} in output {stdout!r}.",
                logs,
            )
    return out


def parse_json_output(stdout: str, logs: str | None = None):
    text = stdout.strip()
    check(bool(text), "Expected JSON output on stdout, got empty output.", logs)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"Output is not valid JSON ({exc}). Output was: {stdout!r}", logs)


def bytes_to_unicode() -> dict[int, str]:
    """Exact GPT-2 invertible mapping from byte values (0..255) to printable Unicode chars."""
    bs = (
        list(range(ord("!"), ord("~") + 1))
        + list(range(ord("¡"), ord("¬") + 1))
        + list(range(ord("®"), ord("ÿ") + 1))
    )
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, (chr(c) for c in cs)))
