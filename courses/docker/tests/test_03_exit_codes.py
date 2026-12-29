"""Stage 3 — Handle exit codes: propagate exact child exit codes and missing binaries."""
import os
import signal
import sys

from docker_helpers import IMAGE
from harness import check, expect_eq, run_program


def test_propagates_zero_and_nonzero_exit_codes():
    for code in (0, 1, 7, 42):
        res = run_program("run", IMAGE, sys.executable, "-c", f"import sys; sys.exit({code})")
        expect_eq(res.returncode, code, f"propagated exit code for child exiting {code}", res.logs)


def test_missing_executable_returns_nonzero():
    res = run_program("run", IMAGE, "definitely-not-a-real-binary-byo-docker")
    check(
        res.returncode != 0,
        "Expected a non-zero exit code when the requested command does not exist.",
        res.logs,
    )
    if os.name == "posix":
        expect_eq(res.returncode, 127, "exit code for command not found (POSIX 127)", res.logs)


def test_signal_termination_exit_code():
    if os.name != "posix":
        return
    sig = signal.SIGUSR1
    res = run_program(
        "run",
        IMAGE,
        sys.executable,
        "-c",
        f"import os, signal; os.kill(os.getpid(), {int(sig)})",
    )
    expect_eq(
        res.returncode,
        128 + int(sig),
        "POSIX exit code for child killed by signal (128 + signal)",
        res.logs,
    )
