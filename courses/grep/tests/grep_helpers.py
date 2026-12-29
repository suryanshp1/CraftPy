"""Helpers shared by the grep stage tests."""

from __future__ import annotations

from harness import Interactive, check, expect_eq, fail, run_program

HL_OPEN = "\x1b[01;31m"
HL_CLOSE = "\x1b[m"


def hl(text: str) -> str:
    return f"{HL_OPEN}{text}{HL_CLOSE}"


def run_grep(*args: object, input: str | None = None, cwd=None, env: dict | None = None):
    return run_program(*args, input=input, cwd=cwd, env=env)


def assert_match(pattern: str, text: str, *extra_args: object) -> None:
    res = run_grep("-E", pattern, *extra_args, input=text)
    check(
        res.returncode == 0,
        f"Expected pattern {pattern!r} to MATCH input {text!r} (exit code 0), got exit code {res.returncode}.",
        res.logs,
    )


def assert_no_match(pattern: str, text: str, *extra_args: object) -> None:
    res = run_grep("-E", pattern, *extra_args, input=text)
    check(
        res.returncode == 1,
        f"Expected pattern {pattern!r} NOT to match input {text!r} (exit code 1), got exit code {res.returncode}.",
        res.logs,
    )


def assert_stdout(pattern: str, expected: str, *extra_args: object, input: str | None = None,
                  cwd=None, exit_code: int = 0) -> None:
    res = run_grep("-E", pattern, *extra_args, input=input, cwd=cwd)
    check(
        res.returncode == exit_code,
        f"For pattern {pattern!r} with args {list(extra_args)!r}: expected exit code {exit_code}, got {res.returncode}.",
        res.logs,
    )
    expect_eq(res.stdout, expected, f"stdout for pattern {pattern!r}", res.logs)


def run_grep_pty(*args: object, stdin_text: str | None = None, cwd=None, env: dict | None = None) -> tuple[int, str]:
    """Run grep attached to a real PTY so sys.stdout.isatty() returns True."""
    with Interactive(*args, cwd=cwd, env=env, use_pty=True) as proc:
        if stdin_text is not None:
            proc.send(stdin_text)
        code = proc.wait_exit(timeout=5)
        proc.read_quiet(quiet=0.15, timeout=2)
        raw = proc.raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
    return code, raw
