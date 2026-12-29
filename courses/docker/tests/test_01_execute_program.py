"""Stage 1 — Execute a program: `run <image> <command> [args...]` runs the command."""
import json
import sys
import tempfile
from pathlib import Path

from docker_helpers import IMAGE
from harness import check, expect_eq, run_program


def test_executes_command_with_args():
    with tempfile.TemporaryDirectory() as tmp:
        marker = Path(tmp) / "argv.json"
        code = (
            "import json, sys; from pathlib import Path; "
            "Path(sys.argv[1]).write_text(json.dumps(sys.argv[2:]), encoding='utf-8')"
        )
        args = ["hello world", "--flag", "42"]
        res = run_program("run", IMAGE, sys.executable, "-c", code, str(marker), *args)
        expect_eq(res.returncode, 0, "exit code of `run`", res.logs)
        check(
            marker.is_file(),
            f"Expected the executed command to create marker file {marker}.",
            res.logs,
        )
        got = json.loads(marker.read_text(encoding="utf-8"))
        expect_eq(got, args, "arguments passed to the child command", res.logs)


def test_missing_command_fails():
    res = run_program("run", IMAGE)
    check(res.returncode != 0, "Expected non-zero exit code when `<command>` is missing.", res.logs)


def test_unknown_subcommand_fails():
    res = run_program("bogus", IMAGE, sys.executable)
    check(res.returncode != 0, "Expected non-zero exit code for an unknown subcommand.", res.logs)
