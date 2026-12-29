"""Shared helpers for running Lox stage tests."""

from __future__ import annotations

import tempfile
from pathlib import Path

from harness import Result, check, expect_eq, run_program


def run_lox(command: str, source: str, timeout: float = 10) -> Result:
    """Write ``source`` to a temp ``.lox`` file and invoke ``python -m app.main <command> <file>``."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".lox", encoding="utf-8", delete=False
    ) as tmp:
        tmp.write(source)
        path = Path(tmp.name)
    try:
        return run_program(command, str(path), timeout=timeout)
    finally:
        path.unlink(missing_ok=True)


def expect_tokens(source: str, expected_lines: list[str], exit_code: int = 0) -> Result:
    res = run_lox("tokenize", source)
    expect_eq(res.returncode, exit_code, "exit code", res.logs)
    actual_lines = res.stdout.splitlines()
    expect_eq(actual_lines, expected_lines, "token output lines", res.logs)
    return res


def expect_parse(source: str, expected: str) -> Result:
    res = run_lox("parse", source)
    expect_eq(res.returncode, 0, "exit code", res.logs)
    expect_eq(res.stdout.strip(), expected, "parsed AST", res.logs)
    return res


def expect_parse_error(source: str) -> Result:
    res = run_lox("parse", source)
    expect_eq(res.returncode, 65, "exit code for syntax error", res.logs)
    check(len(res.stderr.strip()) > 0, "Expected an error message on stderr.", res.logs)
    return res


def expect_eval(source: str, expected: str) -> Result:
    res = run_lox("evaluate", source)
    expect_eq(res.returncode, 0, "exit code", res.logs)
    expect_eq(res.stdout.strip(), expected, "evaluated value", res.logs)
    return res


def expect_eval_error(source: str, expected_substring: str = "") -> Result:
    res = run_lox("evaluate", source)
    expect_eq(res.returncode, 70, "exit code for runtime error", res.logs)
    check(len(res.stderr.strip()) > 0, "Expected a runtime error message on stderr.", res.logs)
    if expected_substring:
        check(
            expected_substring.lower() in res.stderr.lower(),
            f"Expected stderr to mention {expected_substring!r}, got {res.stderr!r}.",
            res.logs,
        )
    return res


def expect_run(source: str, expected_lines: list[str]) -> Result:
    res = run_lox("run", source)
    expect_eq(res.returncode, 0, "exit code", res.logs)
    expect_eq(res.stdout.splitlines(), expected_lines, "program output lines", res.logs)
    return res


def expect_run_error(source: str, exit_code: int, expected_substring: str = "") -> Result:
    res = run_lox("run", source)
    expect_eq(res.returncode, exit_code, f"exit code (expected {exit_code})", res.logs)
    check(len(res.stderr.strip()) > 0, "Expected an error message on stderr.", res.logs)
    if expected_substring:
        check(
            expected_substring.lower() in res.stderr.lower(),
            f"Expected stderr to mention {expected_substring!r}, got {res.stderr!r}.",
            res.logs,
        )
    return res
