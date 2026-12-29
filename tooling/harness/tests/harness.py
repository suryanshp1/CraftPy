"""
Shared test harness for Build-Your-Own-X (Python) projects.

You normally don't need to edit this file. The stage tests in this folder use it
to start *your* program (``python -m app.main``), talk to it (stdin, TCP, UDP,
a terminal) and produce friendly failure messages.

Everything here is standard library only, so it works offline.
"""

from __future__ import annotations

import os
import re
import select
import socket
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional, Pattern, Sequence, Union

ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
IS_WINDOWS = os.name == "nt"

ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b[()][A-Za-z0-9]|\x1b[=>]")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def strip_ansi(text: str) -> str:
    """Remove terminal colour / cursor escape codes from ``text``."""
    return ANSI_RE.sub("", text)


def program_cmd(*args: object) -> list[str]:
    """The command used to launch your program: ``python -u -m app.main ...``."""
    return [sys.executable, "-u", "-m", "app.main", *[str(a) for a in args]]


def program_env(extra: Optional[dict] = None) -> dict:
    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    env["BYO_TEST"] = "1"
    if extra:
        env.update({k: str(v) for k, v in extra.items()})
    return env


def _short(text: str, limit: int = 4000) -> str:
    text = text if text is not None else ""
    if len(text) > limit:
        return text[:limit] + f"\n... ({len(text) - limit} more characters)"
    return text


def fail(message: str, logs: Optional[str] = None) -> None:
    """Fail the current test with a beginner-friendly message."""
    if logs is not None and logs.strip():
        message += "\n\n--- output from your program ---\n" + _short(logs)
    raise AssertionError(message)


def expect_eq(actual, expected, what: str = "value", logs: Optional[str] = None) -> None:
    """Assert ``actual == expected`` and explain the difference if not."""
    if actual != expected:
        fail(f"Unexpected {what}.\n  expected: {expected!r}\n  received: {actual!r}", logs)


def check(condition: bool, message: str, logs: Optional[str] = None) -> None:
    if not condition:
        fail(message, logs)


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# --------------------------------------------------------------------------- #
# Running your program once (CLI-style stages)
# --------------------------------------------------------------------------- #
@dataclass
class Result:
    returncode: int
    stdout: str
    stderr: str
    stdout_bytes: bytes
    stderr_bytes: bytes

    @property
    def logs(self) -> str:
        return (self.stdout or "") + (("\n[stderr]\n" + self.stderr) if self.stderr else "")


def run_program(
    *args: object,
    input: Union[str, bytes, None] = None,
    timeout: float = 10,
    cwd: Union[str, Path, None] = None,
    env: Optional[dict] = None,
) -> Result:
    """Run ``python -m app.main *args`` to completion and capture its output."""
    data = input.encode() if isinstance(input, str) else input
    try:
        cp = subprocess.run(
            program_cmd(*args),
            input=data,
            capture_output=True,
            timeout=timeout,
            cwd=str(cwd or ROOT),
            env=program_env(env),
        )
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode(errors="replace")
        fail(
            f"Your program did not finish within {timeout}s when run with arguments {list(map(str, args))}.\n"
            "Is it stuck in a loop or waiting for input?",
            out,
        )
        raise  # unreachable, keeps type-checkers happy
    return Result(
        cp.returncode,
        cp.stdout.decode(errors="replace"),
        cp.stderr.decode(errors="replace"),
        cp.stdout,
        cp.stderr,
    )


# --------------------------------------------------------------------------- #
# Long-running programs (servers)
# --------------------------------------------------------------------------- #
class Program:
    """Start your program in the background and collect its output."""

    def __init__(self, *args: object, cwd=None, env: Optional[dict] = None, stdin: bool = False):
        self.args = args
        self.cwd = str(cwd or ROOT)
        self.env = program_env(env)
        self.want_stdin = stdin
        self.proc: Optional[subprocess.Popen] = None
        self._out = bytearray()
        self._lock = threading.Lock()
        self._threads: list[threading.Thread] = []

    def start(self) -> "Program":
        self.proc = subprocess.Popen(
            program_cmd(*self.args),
            cwd=self.cwd,
            env=self.env,
            stdin=subprocess.PIPE if self.want_stdin else subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        t = threading.Thread(target=self._pump, args=(self.proc.stdout,), daemon=True)
        t.start()
        self._threads.append(t)
        return self

    def _pump(self, stream) -> None:
        for chunk in iter(lambda: stream.read1(4096) if hasattr(stream, "read1") else stream.read(1), b""):
            with self._lock:
                self._out.extend(chunk)

    @property
    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def logs(self) -> str:
        with self._lock:
            return bytes(self._out).decode(errors="replace")

    def wait(self, timeout: float = 5) -> int:
        assert self.proc
        try:
            return self.proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            fail(f"Your program did not exit within {timeout}s.", self.logs())
            raise

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=3)
        for t in self._threads:
            t.join(timeout=1)

    def __enter__(self) -> "Program":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.stop()


def wait_for_tcp(port: int, host: str = "127.0.0.1", timeout: float = 5, program: Optional[Program] = None) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if program is not None and not program.alive:
            fail(
                f"Your program exited (code {program.proc.returncode}) before it started listening on port {port}.",
                program.logs(),
            )
        try:
            with socket.create_connection((host, port), timeout=0.25):
                return
        except OSError:
            time.sleep(0.05)
    fail(
        f"Could not connect to {host}:{port} within {timeout}s.\n"
        "Is your server listening on the right port (and on 127.0.0.1 or 0.0.0.0)?",
        program.logs() if program else None,
    )


@contextmanager
def server(
    *args: object,
    port: int,
    timeout: float = 5,
    cwd=None,
    env: Optional[dict] = None,
    udp: bool = False,
) -> Iterator[Program]:
    """Start your program as a server and wait until it accepts connections.

    For UDP servers we can't "connect", so we wait briefly and make sure the
    process is still running.
    """
    prog = Program(*args, cwd=cwd, env=env).start()
    try:
        if udp:
            deadline = time.time() + min(timeout, 1.0)
            while time.time() < deadline:
                if not prog.alive:
                    fail(f"Your program exited (code {prog.proc.returncode}) right after starting.", prog.logs())
                time.sleep(0.05)
        else:
            wait_for_tcp(port, timeout=timeout, program=prog)
        yield prog
    finally:
        prog.stop()


# --------------------------------------------------------------------------- #
# Socket helpers
# --------------------------------------------------------------------------- #
def connect(port: int, host: str = "127.0.0.1", timeout: float = 5) -> socket.socket:
    s = socket.create_connection((host, port), timeout=timeout)
    s.settimeout(timeout)
    return s


def recv_until(sock: socket.socket, marker: bytes, timeout: float = 5, logs=None) -> bytes:
    """Read from ``sock`` until ``marker`` appears. Returns everything read."""
    buf = b""
    sock.settimeout(timeout)
    deadline = time.time() + timeout
    while marker not in buf:
        if time.time() > deadline:
            fail(f"Timed out waiting for {marker!r}. Received so far: {buf!r}", logs() if callable(logs) else logs)
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            fail(f"Timed out waiting for {marker!r}. Received so far: {buf!r}", logs() if callable(logs) else logs)
        if not chunk:
            fail(f"Connection closed before {marker!r} was received. Received: {buf!r}", logs() if callable(logs) else logs)
        buf += chunk
    return buf


def recv_exact(sock: socket.socket, n: int, timeout: float = 5, logs=None) -> bytes:
    buf = b""
    sock.settimeout(timeout)
    while len(buf) < n:
        try:
            chunk = sock.recv(n - len(buf))
        except socket.timeout:
            fail(f"Timed out: expected {n} bytes, got {len(buf)}: {buf!r}", logs() if callable(logs) else logs)
        if not chunk:
            fail(f"Connection closed: expected {n} bytes, got {len(buf)}: {buf!r}", logs() if callable(logs) else logs)
        buf += chunk
    return buf


def recv_all(sock: socket.socket, timeout: float = 5) -> bytes:
    """Read until the peer closes the connection (or timeout)."""
    buf = b""
    sock.settimeout(timeout)
    try:
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            buf += chunk
    except socket.timeout:
        pass
    return buf


def udp_query(port: int, payload: bytes, host: str = "127.0.0.1", timeout: float = 3, logs=None) -> bytes:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        s.sendto(payload, (host, port))
        try:
            data, _ = s.recvfrom(65535)
        except socket.timeout:
            fail(f"No UDP response from 127.0.0.1:{port} within {timeout}s.", logs() if callable(logs) else logs)
        return data


# --------------------------------------------------------------------------- #
# Interactive programs (REPLs, shells) — uses a real terminal on macOS/Linux
# --------------------------------------------------------------------------- #
class Interactive:
    """Drive an interactive program like a person typing in a terminal.

    >>> with Interactive() as sh:
    ...     sh.expect("$ ")
    ...     sh.send_line("echo hi")
    ...     sh.expect("hi")
    """

    def __init__(self, *args: object, cwd=None, env: Optional[dict] = None, use_pty: bool = True,
                 cols: int = 200, rows: int = 50):
        self.args = args
        self.cwd = str(cwd or ROOT)
        base_env = {"TERM": "xterm", "COLUMNS": str(cols), "LINES": str(rows)}
        base_env.update(env or {})
        self.env = program_env(base_env)
        self.use_pty = use_pty and not IS_WINDOWS
        self.cols, self.rows = cols, rows
        self.buffer = ""  # everything received (ANSI stripped)
        self.raw = b""
        self.pos = 0  # read cursor used by expect()
        self.proc: Optional[subprocess.Popen] = None
        self._fd: Optional[int] = None
        self._lock = threading.Lock()
        self._reader: Optional[threading.Thread] = None
        self._closed = False

    def start(self) -> "Interactive":
        if self.use_pty:
            import fcntl
            import pty
            import struct
            import termios

            master, slave = pty.openpty()
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", self.rows, self.cols, 0, 0))
            self.proc = subprocess.Popen(
                program_cmd(*self.args), cwd=self.cwd, env=self.env,
                stdin=slave, stdout=slave, stderr=slave, start_new_session=True, close_fds=True,
            )
            os.close(slave)
            self._fd = master
        else:
            self.proc = subprocess.Popen(
                program_cmd(*self.args), cwd=self.cwd, env=self.env,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
        self._reader = threading.Thread(target=self._pump, daemon=True)
        self._reader.start()
        return self

    def _pump(self) -> None:
        while not self._closed:
            try:
                if self.use_pty:
                    r, _, _ = select.select([self._fd], [], [], 0.05)
                    if not r:
                        if self.proc.poll() is not None:
                            # drain remaining bytes
                            try:
                                chunk = os.read(self._fd, 65536)
                            except OSError:
                                break
                            if not chunk:
                                break
                        else:
                            continue
                    else:
                        chunk = os.read(self._fd, 65536)
                else:
                    chunk = self.proc.stdout.read1(65536)
            except OSError:
                break
            if not chunk:
                break
            with self._lock:
                self.raw += chunk
                self.buffer = strip_ansi(self.raw.decode(errors="replace")).replace("\r\n", "\n").replace("\r", "")

    # -- sending ------------------------------------------------------------
    def send(self, text: Union[str, bytes]) -> None:
        data = text.encode() if isinstance(text, str) else text
        if self.use_pty:
            os.write(self._fd, data)
        else:
            self.proc.stdin.write(data)
            self.proc.stdin.flush()

    def send_line(self, line: str) -> None:
        self.send(line + ("\r" if self.use_pty else "\n"))

    # -- reading ------------------------------------------------------------
    def output(self) -> str:
        with self._lock:
            return self.buffer

    def expect(self, pattern: Union[str, Pattern[str]], timeout: float = 3) -> Union[str, re.Match]:
        """Wait until ``pattern`` appears after the read cursor, then move past it."""
        deadline = time.time() + timeout
        while True:
            with self._lock:
                window = self.buffer[self.pos:]
            if isinstance(pattern, str):
                idx = window.find(pattern)
                if idx >= 0:
                    self.pos += idx + len(pattern)
                    return pattern
            else:
                m = pattern.search(window)
                if m:
                    self.pos += m.end()
                    return m
            if time.time() > deadline:
                shown = pattern if isinstance(pattern, str) else pattern.pattern
                fail(
                    f"Expected to see {shown!r} but it didn't appear within {timeout}s.\n"
                    f"Recent output (after the last match):\n{_short(window, 1500)!r}",
                    self.output(),
                )
            if self.proc.poll() is not None and not self._reader.is_alive():
                with self._lock:
                    window = self.buffer[self.pos:]
                if (isinstance(pattern, str) and pattern in window) or (
                    not isinstance(pattern, str) and pattern.search(window)
                ):
                    continue
                fail(f"Your program exited (code {self.proc.returncode}) while we waited for {pattern!r}.", self.output())
            time.sleep(0.02)

    def read_quiet(self, quiet: float = 0.3, timeout: float = 3) -> str:
        """Return new output once the program has been silent for ``quiet`` seconds."""
        deadline = time.time() + timeout
        last_len = -1
        last_change = time.time()
        while time.time() < deadline:
            with self._lock:
                n = len(self.buffer)
            if n != last_len:
                last_len, last_change = n, time.time()
            elif time.time() - last_change >= quiet:
                break
            time.sleep(0.02)
        with self._lock:
            out = self.buffer[self.pos:]
            self.pos = len(self.buffer)
        return out

    def wait_exit(self, timeout: float = 3) -> int:
        try:
            return self.proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            fail(f"Expected your program to exit within {timeout}s, but it is still running.", self.output())
            raise

    def close(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self._closed = True
        if self._reader:
            self._reader.join(timeout=1)
        if self._fd is not None:
            try:
                os.close(self._fd)
            except OSError:
                pass

    def __enter__(self) -> "Interactive":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.close()


__all__ = [
    "ROOT", "TESTS_DIR", "IS_WINDOWS", "strip_ansi", "program_cmd", "program_env", "fail", "expect_eq", "check",
    "free_port", "Result", "run_program", "Program", "wait_for_tcp", "server", "connect", "recv_until",
    "recv_exact", "recv_all", "udp_query", "Interactive",
]
