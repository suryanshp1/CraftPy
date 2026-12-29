"""Shared helpers for Build your own Shell stage tests."""

from __future__ import annotations

import os
import re
import stat
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

from harness import Interactive, check, fail


def make_executable(directory: str | Path, name: str, script: str) -> Path:
    """Create an executable script file in directory and return its Path."""
    path = Path(directory) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(script, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def wait_for_bell(sh: Interactive, timeout: float = 1.0) -> None:
    """Assert that a BEL (\\x07) byte was sent by the shell after the last read."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        with sh._lock:
            if b"\x07" in sh.raw:
                return
        time.sleep(0.02)
    fail("Expected terminal bell (\\x07), but none was received.", sh.output())


def raw_len(sh: Interactive) -> int:
    with sh._lock:
        return len(sh.raw)


def wait_for_bell_since(sh: Interactive, offset: int, timeout: float = 2.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with sh._lock:
            if b"\x07" in sh.raw[offset:]:
                return
        time.sleep(0.02)
    fail("Expected terminal bell (\\x07), but none was received.", sh.output())


def render_terminal_line(raw: bytes) -> str:
    """Replay basic terminal control codes (\\b, \\r, CSI K) on raw PTY bytes."""
    text = raw.decode("utf-8", errors="replace")
    # Remove non-line-clear ANSI sequences while keeping \x1b[K / \x1b[0K / \x1b[2K
    tokens = re.split(r"(\x1b\[[0-2]?K|\x1b\[[0-?]*[ -/]*[@-~]|\r\n|\r|\n|\x08)", text)
    line: list[str] = []
    lines: list[str] = []
    cursor = 0
    for tok in tokens:
        if not tok:
            continue
        if tok in ("\r\n", "\n"):
            lines.append("".join(line))
            line = []
            cursor = 0
        elif tok == "\r":
            cursor = 0
        elif tok == "\x08":
            if cursor > 0:
                cursor -= 1
        elif tok in ("\x1b[K", "\x1b[0K"):
            line = line[:cursor]
        elif tok == "\x1b[2K":
            line = []
            cursor = 0
        elif tok.startswith("\x1b["):
            continue
        else:
            for ch in tok:
                if ch == "\x07":
                    continue
                if cursor < len(line):
                    line[cursor] = ch
                else:
                    line.append(ch)
                cursor += 1
    lines.append("".join(line))
    return lines[-1]


def wait_for_line_contains(sh: Interactive, offset: int, substring: str, timeout: float = 2.0) -> str:
    """Wait until the rendered current terminal line after offset contains substring."""
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        with sh._lock:
            chunk = sh.raw[offset:]
        last = render_terminal_line(chunk)
        if substring in last:
            return last
        time.sleep(0.02)
    fail(
        f"Expected current terminal line to contain {substring!r}, got {last!r}",
        sh.output(),
    )
    return last


def wait_for_line_equals(sh: Interactive, offset: int, expected: str, timeout: float = 2.0) -> str:
    """Wait until the rendered current terminal line after offset matches expected (stripped right)."""
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        with sh._lock:
            chunk = sh.raw[offset:]
        last = render_terminal_line(chunk).rstrip()
        if last == expected.rstrip():
            return last
        time.sleep(0.02)
    fail(
        f"Expected current terminal line to be {expected!r}, got {last!r}",
        sh.output(),
    )
    return last


def wait_for_output_since(sh: Interactive, offset: int, substring: str, timeout: float = 2.0) -> str:
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        with sh._lock:
            chunk = sh.raw[offset:]
        last = chunk.decode("utf-8", errors="replace").replace("\r\n", "\n")
        if substring in last:
            return last
        time.sleep(0.02)
    fail(
        f"Expected output after action to contain {substring!r}, got {last!r}",
        sh.output(),
    )
    return last


def wait_for_prompt_after(sh: Interactive, offset: int, timeout: float = 2.0) -> str:
    """Wait until '$ ' appears in raw output after offset."""
    return wait_for_output_since(sh, offset, "$ ", timeout=timeout)


@contextmanager
def start_shell(
    *,
    cwd: Optional[str | Path] = None,
    extra_path: Optional[list[str | Path]] = None,
    env: Optional[dict[str, str]] = None,
    use_pty: bool = True,
) -> Iterator[Interactive]:
    merged_env = dict(env or {})
    if extra_path:
        prefix = os.pathsep.join(str(p) for p in extra_path)
        base_path = merged_env.get("PATH", os.environ.get("PATH", ""))
        merged_env["PATH"] = prefix + os.pathsep + base_path
    with Interactive(cwd=cwd, env=merged_env, use_pty=use_pty) as sh:
        yield sh


def run_cmd(sh: Interactive, cmd: str, expect_text: Optional[str] = None, timeout: float = 2.0) -> str:
    """Send a command line, wait for next '$ ' prompt, return output between them."""
    off = raw_len(sh)
    sh.send_line(cmd)
    out = wait_for_output_since(sh, off, "$ ", timeout=timeout)
    if expect_text is not None:
        check(
            expect_text in out,
            f"After running {cmd!r}, expected to see {expect_text!r}.\nReceived: {out!r}",
            sh.output(),
        )
    return out


def temp_env():
    return tempfile.TemporaryDirectory(prefix="byo-shell-")
