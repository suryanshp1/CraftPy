"""Stage 2 — Wireup stdout & stderr: child streams pass through untouched and unmixed."""
import sys

from docker_helpers import IMAGE
from harness import expect_eq, run_program


def test_stdout_and_stderr_wired_separately():
    code = (
        "import sys; "
        "sys.stdout.write('hello stdout\\n'); "
        "sys.stderr.write('hello stderr\\n')"
    )
    res = run_program("run", IMAGE, sys.executable, "-c", code)
    expect_eq(res.returncode, 0, "exit code", res.logs)
    expect_eq(res.stdout, "hello stdout\n", "stdout from child process", res.logs)
    expect_eq(res.stderr, "hello stderr\n", "stderr from child process", res.logs)


def test_preserves_multiline_and_exact_bytes():
    code = (
        "import sys; "
        "sys.stdout.write('line-1\\nline-2'); "
        "sys.stderr.write('warn-1\\nwarn-2\\n')"
    )
    res = run_program("run", IMAGE, sys.executable, "-c", code)
    expect_eq(res.returncode, 0, "exit code", res.logs)
    expect_eq(res.stdout, "line-1\nline-2", "stdout without extra debug output or newlines", res.logs)
    expect_eq(res.stderr, "warn-1\nwarn-2\n", "stderr without extra debug output", res.logs)
