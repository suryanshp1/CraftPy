#!/usr/bin/env python3
"""
Local stage tester — run it from the project root.

    python tester.py            # test your current stage (+ earlier stages it builds on)
    python tester.py 5          # test stage 5 (+ the stages it builds on)
    python tester.py --only 5   # test stage 5 alone
    python tester.py --all      # test every stage
    python tester.py --watch    # auto-rerun whenever you save a file in app/
    python tester.py --hint     # show the next progressive hint for your current stage
    python tester.py --hint 5   # show the next hint for stage 5
    python tester.py --list     # show all stages and what you've passed
    python tester.py --reset    # forget local progress

Progress is stored in .byo/progress.json (local only, nothing is uploaded).
Import .byo/progress.json on the "My Progress" page in CraftPy to sync with your browser.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TESTS = ROOT / "tests"
APP_DIR = ROOT / "app"
STAGES_FILE = TESTS / "stages.json"
HINTS_FILE = TESTS / "hints.json"
PROGRESS_FILE = ROOT / ".byo" / "progress.json"

USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
if os.name == "nt":
    os.system("")  # enable ANSI escape codes on Windows 10+


def c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


GREEN, RED, DIM, BOLD, CYAN, YELLOW = "32", "31", "2", "1", "36", "33"

DIAGNOSTIC_RULES: list[tuple[str, str]] = [
    (
        "Address already in use",
        "Another copy of your server is still bound to that port. Stop it with Ctrl+C "
        "in its terminal (or run `lsof -i :<port>` on macOS/Linux / `netstat -ano` on Windows).",
    ),
    (
        "ConnectionRefusedError",
        "Nothing accepted the TCP connection. Check that your host/port match the stage spec, "
        "that your program does not exit before calling `.accept()`, and that it flushes startup errors.",
    ),
    (
        "UnicodeDecodeError",
        "Raw binary bytes were decoded as UTF-8. Parse framing, lengths, and headers on `bytes` first, "
        "and decode only known text payloads.",
    ),
    (
        "TimeoutError",
        "The test waited for a reply and timed out. Check for missing `\\r\\n` / `\\n` terminators, "
        "unflushed stdout (`sys.stdout.flush()`), or calling `recv()` for more bytes than the client sends.",
    ),
    (
        "BrokenPipeError",
        "The client closed the socket before you finished writing. Handle closed sockets cleanly "
        "and make sure you write valid Content-Length / frame sizes.",
    ),
    (
        "PermissionError",
        "Check file paths and permissions — avoid writing outside the temp directory or binding ports < 1024.",
    ),
    (
        "FileNotFoundError",
        "A file path or executable was not found. Check `sys.argv` handling and relative vs absolute paths.",
    ),
    (
        "ModuleNotFoundError",
        "An import failed. Make sure your virtual environment is active and use Python stdlib modules "
        "(plus anything listed in requirements.txt).",
    ),
    (
        "JSONDecodeError",
        "Invalid JSON output or input. Make sure debug logs go to stderr or are removed when the stage "
        "expects pure JSON on stdout.",
    ),
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_stages() -> list[dict]:
    if not STAGES_FILE.exists():
        sys.exit(c(RED, "tests/stages.json is missing. Re-download the starter project."))
    stages = json.loads(STAGES_FILE.read_text(encoding="utf-8"))
    return sorted(stages, key=lambda s: s["order"])


def load_hints() -> dict[str, list[str]]:
    if not HINTS_FILE.exists():
        return {}
    try:
        items = json.loads(HINTS_FILE.read_text(encoding="utf-8"))
        return {str(item["id"]): list(item.get("hints", [])) for item in items}
    except (OSError, json.JSONDecodeError, KeyError, TypeError):
        return {}


def load_progress() -> dict:
    try:
        raw = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        raw = {}
    if not isinstance(raw, dict):
        raw = {}
    return {
        "schema": 2,
        "course": raw.get("course") or _guess_course_slug(),
        "passed": list(raw.get("passed", [])),
        "passed_at": dict(raw.get("passed_at", {})),
        "attempts": dict(raw.get("attempts", {})),
        "hints_used": dict(raw.get("hints_used", {})),
    }


def _guess_course_slug() -> str | None:
    name = ROOT.name
    if name.startswith("byo-") and name.endswith("-python"):
        return name[len("byo-") : -len("-python")]
    return None


def save_progress(progress: dict) -> None:
    progress["schema"] = 2
    progress["passed"] = sorted(set(progress.get("passed", [])))
    PROGRESS_FILE.parent.mkdir(exist_ok=True)
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2) + "\n", encoding="utf-8")


def ensure_pytest() -> None:
    try:
        import pytest  # noqa: F401
    except ImportError:
        print(c(RED, "pytest is not installed in this Python environment."))
        print("Activate your virtual environment, then run:")
        print(c(BOLD, "    python -m pip install -r requirements-dev.txt"))
        sys.exit(2)


def plan_for(stage: dict, stages: list[dict]) -> list[dict]:
    """A stage builds on every base stage before it and earlier stages of its own extension."""
    ext = stage.get("extension", "base")
    return [
        s for s in stages
        if s["order"] <= stage["order"] and (s.get("extension", "base") in ("base", ext))
    ]


def diagnose_failure(output: str) -> str | None:
    for needle, hint in DIAGNOSTIC_RULES:
        if needle in output:
            return hint
    if "AssertionError" in output or "assert " in output:
        return (
            "The assertion shows expected vs actual output above. Re-run with "
            "`python tester.py -v` for the full traceback or `python tester.py --hint` for a nudge."
        )
    return None


def run_stage(stage: dict, verbose: bool) -> tuple[bool, str]:
    test_file = TESTS / stage["test"]
    if not test_file.exists():
        print(c(YELLOW, f"  ! missing test file {stage['test']}"))
        return False, ""
    cmd = [
        sys.executable, "-m", "pytest", str(test_file), "-q", "-x", "--no-header",
        "-p", "no:cacheprovider", "--tb=short" if not verbose else "--tb=long", "-rN",
    ]
    start = time.time()
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=not verbose, text=True)
    took = time.time() - start
    label = f"Stage {stage['order']:>2} · {stage['title']}"
    if proc.returncode == 0:
        print(f"  {c(GREEN, '✓')} {label} {c(DIM, f'({took:.1f}s)')}")
        return True, ""
    print(f"  {c(RED, '✗')} {c(BOLD, label)}")
    out = (proc.stdout or "") + (proc.stderr or "")
    if not verbose:
        lines = [ln for ln in out.splitlines() if ln.strip() and not ln.startswith("=")]
        print("\n".join("      " + ln for ln in lines[-60:]))
    tip = diagnose_failure(out)
    if tip:
        print()
        print(f"  {c(CYAN, 'Hint:')} {tip}")
    return False, out


def show_hint(stage: dict, progress: dict, show_all: bool) -> int:
    hints_map = load_hints()
    hints = hints_map.get(str(stage["id"]), [])
    if not hints:
        print(c(YELLOW, f"No offline hints bundled for Stage {stage['order']}: {stage['title']}."))
        return 0

    sid = str(stage["id"])
    used = int(progress["hints_used"].get(sid, 0))
    if show_all:
        to_show = list(enumerate(hints, start=1))
        progress["hints_used"][sid] = len(hints)
    else:
        idx = min(used, len(hints) - 1)
        to_show = [(idx + 1, hints[idx])]
        progress["hints_used"][sid] = min(used + 1, len(hints))
    save_progress(progress)

    print(c(BOLD, f"\nStage {stage['order']} · {stage['title']}"))
    for num, text in to_show:
        print(c(CYAN, f"\n  Hint {num} of {len(hints)}:"))
        for line in text.strip().splitlines():
            print(f"    {line}")
    if not show_all and progress["hints_used"][sid] < len(hints):
        print(c(DIM, f"\nRun `python tester.py --hint {stage['order']}` again for the next hint."))
    elif not show_all and used >= len(hints):
        print(c(DIM, "\nAll hints for this stage have been shown. Add `--all-hints` to print them together."))
    print()
    return 0


def run_once(args: argparse.Namespace, stages: list[dict], progress: dict) -> int:
    passed = set(progress.get("passed", []))
    if args.all:
        targets = stages
    else:
        if args.stage is None:
            current = next((s for s in stages if s["id"] not in passed), None)
            if current is None:
                print(c(GREEN, "Every stage passes. Try `python tester.py --all` to re-check everything."))
                return 0
        else:
            current = next((s for s in stages if s["order"] == args.stage), None)
            if current is None:
                print(c(RED, f"There is no stage {args.stage}. Use --list to see all stages."))
                return 2
        targets = [current] if args.only else plan_for(current, stages)

    print(c(BOLD, f"\nRunning {len(targets)} stage test(s)…\n"))
    ok_all = True
    now = utc_now()
    for s in targets:
        sid = str(s["id"])
        progress["attempts"][sid] = int(progress["attempts"].get(sid, 0)) + 1
        ok, _ = run_stage(s, args.verbose)
        if ok:
            passed.add(sid)
            progress["passed_at"].setdefault(sid, now)
        else:
            ok_all = False
            break

    progress["passed"] = sorted(passed)
    save_progress(progress)
    print()
    if ok_all:
        last = targets[-1]
        print(c(GREEN, f"All tests passed. Stage {last['order']} is done — import .byo/progress.json in CraftPy or mark it complete!"))
        return 0
    print(c(YELLOW, "Not yet. Read the message above, fix your code, and run the tester again."))
    print(c(DIM, "Tips: `python tester.py -v` (full traceback) · `--hint` (nudge) · `--watch` (auto-rerun)"))
    return 1


def watch_loop(callback, interval: float = 0.8) -> int:
    def snapshot() -> dict[Path, int]:
        if not APP_DIR.exists():
            return {}
        return {p: p.stat().st_mtime_ns for p in APP_DIR.rglob("*.py")}

    prev = snapshot()
    callback()
    print(c(DIM, "\nWatching app/**/*.py for changes… (Ctrl+C to stop)"))
    try:
        while True:
            time.sleep(interval)
            curr = snapshot()
            if curr != prev:
                prev = curr
                print(c(CYAN, "\nFile change detected — re-running tests…"))
                callback()
                print(c(DIM, "\nWatching app/**/*.py for changes… (Ctrl+C to stop)"))
    except KeyboardInterrupt:
        print("\nStopped watching.")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the stage tests locally.")
    parser.add_argument("stage", nargs="?", type=int, help="stage number to test")
    parser.add_argument("--only", action="store_true", help="skip earlier stages")
    parser.add_argument("--all", action="store_true", help="run every stage")
    parser.add_argument("--watch", action="store_true", help="re-run automatically when files in app/ change")
    parser.add_argument("--hint", action="store_true", help="reveal the next progressive hint offline")
    parser.add_argument("--all-hints", action="store_true", help="with --hint, print every hint for the stage")
    parser.add_argument("--list", action="store_true", help="list stages and progress")
    parser.add_argument("--reset", action="store_true", help="forget local progress")
    parser.add_argument("-v", "--verbose", action="store_true", help="show full pytest output")
    args = parser.parse_args()

    stages = load_stages()
    progress = load_progress()
    passed = set(progress.get("passed", []))

    if args.reset:
        save_progress({"schema": 2, "course": progress.get("course"), "passed": [], "passed_at": {}, "attempts": {}, "hints_used": {}})
        print("Progress reset.")
        return 0

    if args.list:
        for s in stages:
            sid = str(s["id"])
            mark = c(GREEN, "✓") if sid in passed else c(DIM, "·")
            ext = "" if s.get("extension", "base") == "base" else c(CYAN, f"  [{s['extension']}]")
            hints = int(progress["hints_used"].get(sid, 0))
            meta = c(DIM, f"  ({hints} hint{'s' if hints != 1 else ''})") if hints else ""
            print(f"  {mark} {s['order']:>3}  {s['title']}{ext}{meta}")
        return 0

    if args.hint or args.all_hints:
        if args.stage is None:
            target = next((s for s in stages if str(s["id"]) not in passed), stages[-1])
        else:
            target = next((s for s in stages if s["order"] == args.stage), None)
            if target is None:
                print(c(RED, f"There is no stage {args.stage}. Use --list to see all stages."))
                return 2
        return show_hint(target, progress, args.all_hints)

    ensure_pytest()

    if args.watch:
        return watch_loop(lambda: run_once(args, stages, load_progress()))

    return run_once(args, stages, progress)


if __name__ == "__main__":
    sys.exit(main())
