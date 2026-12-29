"""Stage 5 — Process isolation: kernel CLONE_NEWPID on Linux root, honest simulation elsewhere."""
import json
import os
import platform
import sys

from docker_helpers import IMAGE
from harness import check, expect_eq, run_program


def _probe_process() -> str:
    return (
        "import json, os; "
        "sid = os.getsid(0) if hasattr(os, 'getsid') else None; "
        "print(json.dumps({"
        "'pid': os.getpid(), "
        "'ppid': os.getppid(), "
        "'sid': sid, "
        "'byo_pid_ns': os.environ.get('BYO_PID_NS', ''), "
        "'byo_pid_ns_mode': os.environ.get('BYO_PID_NS_MODE', ''), "
        "'byo_pid': os.environ.get('BYO_PID', '')"
        "}))"
    )


def test_pid_isolation_contract():
    res = run_program("run", IMAGE, sys.executable, "-c", _probe_process())
    expect_eq(res.returncode, 0, "exit code of `run`", res.logs)
    info = json.loads(res.stdout)

    expect_eq(info["byo_pid_ns"], "1", "BYO_PID_NS env var", res.logs)
    expect_eq(info["byo_pid"], "1", "BYO_PID env var (container-local PID 1)", res.logs)
    check(
        info["byo_pid_ns_mode"] in ("kernel", "simulated"),
        f"BYO_PID_NS_MODE must be 'kernel' or 'simulated', got {info['byo_pid_ns_mode']!r}.",
        res.logs,
    )

    is_linux_root = platform.system() == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0
    if not is_linux_root:
        expect_eq(
            info["byo_pid_ns_mode"],
            "simulated",
            "BYO_PID_NS_MODE on non-Linux / non-root systems (must not fake kernel PID namespaces)",
            res.logs,
        )

    if info["byo_pid_ns_mode"] == "kernel":
        expect_eq(info["pid"], 1, "real kernel PID inside CLONE_NEWPID namespace", res.logs)
    elif os.name == "posix":
        # In portable POSIX fallback, the container runs in its own session / process group.
        expect_eq(info["sid"], info["pid"], "POSIX session leader id (start_new_session=True)", res.logs)
        check(
            info["sid"] != os.getsid(0),
            "Expected the container process to run in a separate POSIX session from the test runner.",
            res.logs,
        )


def test_streams_and_exit_code_work_with_pid_isolation():
    code = (
        "import os, sys; "
        "assert os.environ.get('BYO_PID_NS') == '1'; "
        "sys.stdout.write('pid-ok\\n'); "
        "sys.stderr.write('pid-err\\n'); "
        "sys.exit(9)"
    )
    res = run_program("run", IMAGE, sys.executable, "-c", code)
    expect_eq(res.returncode, 9, "exit code with PID isolation enabled", res.logs)
    expect_eq(res.stdout, "pid-ok\n", "stdout with PID isolation", res.logs)
    expect_eq(res.stderr, "pid-err\n", "stderr with PID isolation", res.logs)


def test_separate_invocations_have_isolated_sessions():
    r1 = run_program("run", IMAGE, sys.executable, "-c", _probe_process())
    r2 = run_program("run", IMAGE, sys.executable, "-c", _probe_process())
    expect_eq(r1.returncode, 0, "first run exit code", r1.logs)
    expect_eq(r2.returncode, 0, "second run exit code", r2.logs)
    i1 = json.loads(r1.stdout)
    i2 = json.loads(r2.stdout)
    expect_eq(i1["byo_pid"], "1", "first container virtual PID", r1.logs)
    expect_eq(i2["byo_pid"], "1", "second container virtual PID", r2.logs)
    if os.name == "posix" and i1["byo_pid_ns_mode"] == "simulated":
        check(
            i1["sid"] != i2["sid"],
            "Expected each container invocation to get its own session ID.",
            r1.logs + "\n" + r2.logs,
        )
