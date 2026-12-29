"""Reference solution for Build your own Shell (all 76 stages)."""

from __future__ import annotations

import os
import re
import select
import shlex
import subprocess
import sys
import termios
import threading
from dataclasses import dataclass
from typing import Callable, Optional, TextIO

PROMPT = "$ "
BUILTINS = ("exit", "echo", "type", "pwd", "cd", "complete", "jobs", "history", "declare")
BUILTIN_SET = set(BUILTINS)
VAR_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
VAR_START_RE = re.compile(r"[A-Za-z_]")
VAR_CONT_RE = re.compile(r"[A-Za-z0-9_]")
DOUBLE_QUOTE_ESCAPES = {'"', "\\", "$", "`"}


@dataclass
class Token:
    text: str
    is_op: bool = False


@dataclass
class Command:
    argv: list[str]
    stdout_path: Optional[str] = None
    stdout_append: bool = False
    stderr_path: Optional[str] = None
    stderr_append: bool = False


@dataclass
class Job:
    job_id: int
    pid: int
    proc: subprocess.Popen
    command: str


def find_executable(name: str) -> Optional[str]:
    """Locate an executable file by absolute/relative path or $PATH lookup."""
    if not name:
        return None
    if os.sep in name or (os.altsep and os.altsep in name):
        if os.path.isfile(name) and os.access(name, os.X_OK):
            return name
        return None
    path_env = os.environ.get("PATH", "")
    for directory in path_env.split(os.pathsep):
        if not directory:
            continue
        candidate = os.path.join(directory, name)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def list_path_executables(prefix: str) -> list[str]:
    """Return sorted unique executable names on $PATH starting with prefix."""
    found: set[str] = set()
    path_env = os.environ.get("PATH", "")
    for directory in path_env.split(os.pathsep):
        if not directory or not os.path.isdir(directory):
            continue
        try:
            entries = os.listdir(directory)
        except OSError:
            continue
        for entry in entries:
            if not entry.startswith(prefix):
                continue
            full = os.path.join(directory, entry)
            if os.path.isfile(full) and os.access(full, os.X_OK):
                found.add(entry)
    return sorted(found)


def longest_common_prefix(items: list[str]) -> str:
    if not items:
        return ""
    prefix = items[0]
    for item in items[1:]:
        while not item.startswith(prefix):
            prefix = prefix[:-1]
            if not prefix:
                return ""
    return prefix


def format_command_text(argv: list[str]) -> str:
    """Format argv back to a readable command string for job listings."""
    parts = []
    for arg in argv:
        if any(c.isspace() or c in "'\"\\" for c in arg):
            parts.append(shlex.quote(arg))
        else:
            parts.append(arg)
    return " ".join(parts)


class Shell:
    def __init__(self) -> None:
        self.variables: dict[str, str] = {}
        self.completions: dict[str, dict[str, str]] = {}
        self.history: list[str] = []
        self.history_appended: int = 0
        self.jobs: dict[int, Job] = {}
        self.job_order: list[int] = []
        self.histfile: Optional[str] = os.environ.get("HISTFILE") or None
        self.last_exit_code: int = 0
        self._load_histfile_on_startup()

    # ------------------------------------------------------------------ #
    # Parameter expansion & lexing
    # ------------------------------------------------------------------ #
    def get_var(self, name: str) -> str:
        if name in self.variables:
            return self.variables[name]
        return os.environ.get(name, "")

    def _expand_dollar(self, line: str, i: int) -> tuple[str, int]:
        """Expand $VAR or ${VAR} starting at index i (where line[i] == '$')."""
        n = len(line)
        if i + 1 >= n:
            return "$", i + 1
        nxt = line[i + 1]
        if nxt == "{":
            end = line.find("}", i + 2)
            if end == -1:
                return "${", i + 2
            name = line[i + 2 : end]
            return self.get_var(name), end + 1
        if VAR_START_RE.match(nxt):
            j = i + 2
            while j < n and VAR_CONT_RE.match(line[j]):
                j += 1
            return self.get_var(line[i + 1 : j]), j
        return "$", i + 1

    def tokenize(self, line: str) -> list[Token]:
        """Tokenize a shell command line into word and operator tokens."""
        tokens: list[Token] = []
        buf: list[str] = []
        has_token = False
        in_single = False
        in_double = False
        i = 0
        n = len(line)

        def flush() -> None:
            nonlocal has_token
            if has_token:
                tokens.append(Token("".join(buf), is_op=False))
                buf.clear()
                has_token = False

        while i < n:
            ch = line[i]
            if in_single:
                if ch == "'":
                    in_single = False
                else:
                    buf.append(ch)
                i += 1
                continue

            if in_double:
                if ch == '"':
                    in_double = False
                    i += 1
                elif ch == "\\":
                    if i + 1 < n and line[i + 1] in DOUBLE_QUOTE_ESCAPES:
                        buf.append(line[i + 1])
                        i += 2
                    elif i + 1 < n and line[i + 1] == "\n":
                        i += 2
                    else:
                        buf.append("\\")
                        i += 1
                elif ch == "$":
                    expanded, i = self._expand_dollar(line, i)
                    buf.append(expanded)
                else:
                    buf.append(ch)
                    i += 1
                continue

            # Unquoted mode
            if ch in (" ", "\t", "\r", "\n"):
                flush()
                i += 1
            elif ch == "'":
                in_single = True
                has_token = True
                i += 1
            elif ch == '"':
                in_double = True
                has_token = True
                i += 1
            elif ch == "\\":
                has_token = True
                if i + 1 < n:
                    if line[i + 1] != "\n":
                        buf.append(line[i + 1])
                    i += 2
                else:
                    i += 1
            elif ch == "$":
                has_token = True
                expanded, i = self._expand_dollar(line, i)
                buf.append(expanded)
            elif ch == "|":
                flush()
                tokens.append(Token("|", is_op=True))
                i += 1
            elif ch == "&":
                flush()
                tokens.append(Token("&", is_op=True))
                i += 1
            elif ch == ">":
                flush()
                if i + 1 < n and line[i + 1] == ">":
                    tokens.append(Token(">>", is_op=True))
                    i += 2
                else:
                    tokens.append(Token(">", is_op=True))
                    i += 1
            elif ch in ("1", "2") and not has_token and i + 1 < n and line[i + 1] == ">":
                flush()
                if i + 2 < n and line[i + 2] == ">":
                    tokens.append(Token(f"{ch}>>", is_op=True))
                    i += 3
                else:
                    tokens.append(Token(f"{ch}>", is_op=True))
                    i += 2
            else:
                has_token = True
                buf.append(ch)
                i += 1

        flush()
        return tokens

    def parse(self, line: str) -> tuple[list[Command], bool]:
        """Parse a line into (pipeline_commands, is_background)."""
        tokens = self.tokenize(line)
        if not tokens:
            return [], False

        is_background = False
        if tokens[-1].is_op and tokens[-1].text == "&":
            is_background = True
            tokens = tokens[:-1]
            if not tokens:
                return [], False

        segments: list[list[Token]] = [[]]
        for tok in tokens:
            if tok.is_op and tok.text == "|":
                segments.append([])
            else:
                segments[-1].append(tok)

        commands: list[Command] = []
        for seg in segments:
            cmd = Command(argv=[])
            idx = 0
            while idx < len(seg):
                tok = seg[idx]
                if tok.is_op and tok.text in (">", "1>", ">>", "1>>"):
                    if idx + 1 < len(seg):
                        cmd.stdout_path = seg[idx + 1].text
                        cmd.stdout_append = tok.text.endswith(">>")
                        idx += 2
                    else:
                        idx += 1
                elif tok.is_op and tok.text in ("2>", "2>>"):
                    if idx + 1 < len(seg):
                        cmd.stderr_path = seg[idx + 1].text
                        cmd.stderr_append = tok.text.endswith(">>")
                        idx += 2
                    else:
                        idx += 1
                else:
                    cmd.argv.append(tok.text)
                    idx += 1
            if cmd.argv:
                commands.append(cmd)
        return commands, is_background

    # ------------------------------------------------------------------ #
    # History persistence
    # ------------------------------------------------------------------ #
    def _read_history_file(self, path: str) -> None:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for raw in f:
                entry = raw.rstrip("\r\n")
                if entry:
                    self.history.append(entry)

    def _write_history_file(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            for entry in self.history:
                f.write(entry + "\n")
        self.history_appended = len(self.history)

    def _append_history_file(self, path: str) -> None:
        new_entries = self.history[self.history_appended :]
        if not new_entries and os.path.exists(path):
            return
        need_leading_newline = False
        if os.path.exists(path) and os.path.getsize(path) > 0:
            with open(path, "rb") as rf:
                rf.seek(-1, os.SEEK_END)
                if rf.read(1) != b"\n":
                    need_leading_newline = True
        with open(path, "a", encoding="utf-8") as f:
            if need_leading_newline:
                f.write("\n")
            for entry in new_entries:
                f.write(entry + "\n")
        self.history_appended = len(self.history)

    def _load_histfile_on_startup(self) -> None:
        if not self.histfile or not os.path.isfile(self.histfile):
            return
        try:
            self._read_history_file(self.histfile)
            self.history_appended = len(self.history)
        except OSError:
            pass

    def _save_histfile_on_exit(self) -> None:
        if not self.histfile:
            return
        try:
            self._append_history_file(self.histfile)
        except OSError:
            pass

    # ------------------------------------------------------------------ #
    # Background jobs
    # ------------------------------------------------------------------ #
    def _allocate_job_id(self) -> int:
        job_id = 1
        while job_id in self.jobs:
            job_id += 1
        return job_id

    def _job_markers(self) -> dict[int, str]:
        markers: dict[int, str] = {}
        active = [jid for jid in self.job_order if jid in self.jobs]
        for idx, jid in enumerate(active):
            if idx == len(active) - 1:
                markers[jid] = "+"
            elif idx == len(active) - 2:
                markers[jid] = "-"
            else:
                markers[jid] = " "
        return markers

    def reap_jobs(self, out: Optional[TextIO] = None) -> None:
        stream = out if out is not None else sys.stdout
        markers = self._job_markers()
        done_ids: list[int] = []
        for jid in sorted(self.jobs):
            job = self.jobs[jid]
            if job.proc.poll() is not None:
                marker = markers.get(jid, " ")
                stream.write(f"[{jid}]{marker}  Done                    {job.command}\n")
                stream.flush()
                done_ids.append(jid)
        for jid in done_ids:
            self.jobs.pop(jid, None)
            if jid in self.job_order:
                self.job_order.remove(jid)

    def _start_background(self, cmd: Command) -> None:
        exe = find_executable(cmd.argv[0])
        if exe is None:
            sys.stdout.write(f"{cmd.argv[0]}: command not found\n")
            sys.stdout.flush()
            return
        stdout_f = None
        stderr_f = None
        try:
            if cmd.stdout_path:
                mode = "a" if cmd.stdout_append else "w"
                stdout_f = open(cmd.stdout_path, mode)
            if cmd.stderr_path:
                mode = "a" if cmd.stderr_append else "w"
                stderr_f = open(cmd.stderr_path, mode)
            proc = subprocess.Popen(
                cmd.argv,
                executable=exe,
                stdin=subprocess.DEVNULL,
                stdout=stdout_f if stdout_f is not None else None,
                stderr=stderr_f if stderr_f is not None else None,
            )
        except OSError as exc:
            sys.stderr.write(f"{cmd.argv[0]}: {exc.strerror}\n")
            sys.stderr.flush()
            return
        finally:
            if stdout_f is not None:
                stdout_f.close()
            if stderr_f is not None:
                stderr_f.close()

        job_id = self._allocate_job_id()
        self.jobs[job_id] = Job(
            job_id=job_id,
            pid=proc.pid,
            proc=proc,
            command=format_command_text(cmd.argv),
        )
        self.job_order.append(job_id)
        sys.stdout.write(f"[{job_id}] {proc.pid}\n")
        sys.stdout.flush()

    # ------------------------------------------------------------------ #
    # Builtins
    # ------------------------------------------------------------------ #
    def run_builtin(
        self,
        argv: list[str],
        out: TextIO,
        err: TextIO,
        in_pipeline: bool = False,
    ) -> Optional[int]:
        """Run a builtin command. Returns exit code if shell should exit, else None."""
        cmd = argv[0]
        args = argv[1:]

        if cmd == "exit":
            code = 0
            if args:
                try:
                    code = int(args[0])
                except ValueError:
                    code = 0
            if in_pipeline:
                self.last_exit_code = code
                return None
            self._save_histfile_on_exit()
            return code

        if cmd == "echo":
            out.write(" ".join(args) + "\n")
            out.flush()
            self.last_exit_code = 0
            return None

        if cmd == "pwd":
            out.write(os.getcwd() + "\n")
            out.flush()
            self.last_exit_code = 0
            return None

        if cmd == "cd":
            target = args[0] if args else os.environ.get("HOME", "")
            if target == "~":
                target = os.environ.get("HOME", "")
            elif target.startswith("~/"):
                target = os.path.join(os.environ.get("HOME", ""), target[2:])
            try:
                os.chdir(target)
                self.last_exit_code = 0
            except OSError:
                err.write(f"cd: {target}: No such file or directory\n")
                err.flush()
                self.last_exit_code = 1
            return None

        if cmd == "type":
            for name in args:
                if name in BUILTIN_SET:
                    out.write(f"{name} is a shell builtin\n")
                else:
                    path = find_executable(name)
                    if path is not None:
                        out.write(f"{name} is {path}\n")
                    else:
                        out.write(f"{name}: not found\n")
            out.flush()
            self.last_exit_code = 0
            return None

        if cmd == "complete":
            self._builtin_complete(args, out, err)
            return None

        if cmd == "jobs":
            self._builtin_jobs(out)
            return None

        if cmd == "history":
            self._builtin_history(args, out, err)
            return None

        if cmd == "declare":
            self._builtin_declare(args, out, err)
            return None

        return None

    def _format_completion_spec(self, name: str, spec: dict[str, str]) -> str:
        if "C" in spec:
            return f"complete -C {spec['C']} {name}"
        if "W" in spec:
            return f"complete -W '{spec['W']}' {name}"
        return f"complete {name}"

    def _builtin_complete(self, args: list[str], out: TextIO, err: TextIO) -> None:
        if not args:
            for name in sorted(self.completions):
                out.write(self._format_completion_spec(name, self.completions[name]) + "\n")
            out.flush()
            return

        if args[0] == "-p":
            names = args[1:]
            if not names:
                for name in sorted(self.completions):
                    out.write(self._format_completion_spec(name, self.completions[name]) + "\n")
                out.flush()
                return
            for name in names:
                spec = self.completions.get(name)
                if spec is None:
                    err.write(f"complete: {name}: no completion specification\n")
                else:
                    out.write(self._format_completion_spec(name, spec) + "\n")
            out.flush()
            err.flush()
            return

        if args[0] == "-r":
            for name in args[1:]:
                if name in self.completions:
                    del self.completions[name]
                else:
                    err.write(f"complete: {name}: no completion specification\n")
            err.flush()
            return

        spec: dict[str, str] = {}
        i = 0
        names: list[str] = []
        while i < len(args):
            if args[i] == "-C" and i + 1 < len(args):
                spec["C"] = args[i + 1]
                i += 2
            elif args[i] == "-W" and i + 1 < len(args):
                spec["W"] = args[i + 1]
                i += 2
            else:
                names.append(args[i])
                i += 1
        for name in names:
            self.completions[name] = dict(spec)

    def _builtin_jobs(self, out: TextIO) -> None:
        markers = self._job_markers()
        done_ids: list[int] = []
        for jid in sorted(self.jobs):
            job = self.jobs[jid]
            marker = markers.get(jid, " ")
            if job.proc.poll() is not None:
                out.write(f"[{jid}]{marker}  Done                    {job.command}\n")
                done_ids.append(jid)
            else:
                out.write(f"[{jid}]{marker}  Running                 {job.command} &\n")
        out.flush()
        for jid in done_ids:
            self.jobs.pop(jid, None)
            if jid in self.job_order:
                self.job_order.remove(jid)

    def _builtin_history(self, args: list[str], out: TextIO, err: TextIO) -> None:
        if len(args) >= 2 and args[0] == "-r":
            try:
                self._read_history_file(args[1])
                self.history_appended = len(self.history)
            except OSError as exc:
                err.write(f"history: {args[1]}: {exc.strerror}\n")
                err.flush()
            return

        if len(args) >= 2 and args[0] == "-w":
            try:
                self._write_history_file(args[1])
            except OSError as exc:
                err.write(f"history: {args[1]}: {exc.strerror}\n")
                err.flush()
            return

        if len(args) >= 2 and args[0] == "-a":
            try:
                self._append_history_file(args[1])
            except OSError as exc:
                err.write(f"history: {args[1]}: {exc.strerror}\n")
                err.flush()
            return

        entries = list(enumerate(self.history, start=1))
        if args:
            try:
                limit = int(args[0])
                if limit >= 0:
                    entries = entries[-limit:] if limit > 0 else []
            except ValueError:
                pass
        for idx, entry in entries:
            out.write(f"{idx:>5}  {entry}\n")
        out.flush()

    def _builtin_declare(self, args: list[str], out: TextIO, err: TextIO) -> None:
        if not args or (args == ["-p"]):
            for name in sorted(self.variables):
                val = self.variables[name]
                out.write(f'declare -- {name}="{val}"\n')
            out.flush()
            return

        if args[0] == "-p":
            for name in args[1:]:
                if name in self.variables:
                    out.write(f'declare -- {name}="{self.variables[name]}"\n')
                else:
                    err.write(f"declare: {name}: not found\n")
            out.flush()
            err.flush()
            return

        for arg in args:
            if "=" in arg:
                name, value = arg.split("=", 1)
                if not VAR_NAME_RE.match(name):
                    err.write(f"declare: '{arg}': not a valid identifier\n")
                    continue
                self.variables[name] = value
            else:
                if not VAR_NAME_RE.match(arg):
                    err.write(f"declare: '{arg}': not a valid identifier\n")
                    continue
                self.variables.setdefault(arg, "")
        err.flush()

    # ------------------------------------------------------------------ #
    # Command & pipeline execution
    # ------------------------------------------------------------------ #
    def execute_line(self, line: str) -> Optional[int]:
        """Expand history (!n), record history, parse, and execute a command line."""
        stripped = line.strip()
        if not stripped:
            return None

        # History event expansion (!n)
        m = re.fullmatch(r"!(\d+)", stripped)
        if m:
            idx = int(m.group(1))
            if 1 <= idx <= len(self.history):
                line = self.history[idx - 1]
                sys.stdout.write(line + "\n")
                sys.stdout.flush()
            else:
                sys.stderr.write(f"sh: !{idx}: event not found\n")
                sys.stderr.flush()
                return None

        self.history.append(line)

        commands, is_background = self.parse(line)
        if not commands:
            return None

        if len(commands) == 1:
            cmd = commands[0]
            if is_background:
                self._start_background(cmd)
                return None
            return self._execute_single(cmd)

        self._execute_pipeline(commands)
        return None

    def _execute_single(self, cmd: Command) -> Optional[int]:
        name = cmd.argv[0]
        stdout_f = None
        stderr_f = None
        try:
            if cmd.stdout_path is not None:
                stdout_f = open(cmd.stdout_path, "a" if cmd.stdout_append else "w")
            if cmd.stderr_path is not None:
                stderr_f = open(cmd.stderr_path, "a" if cmd.stderr_append else "w")

            if name in BUILTIN_SET:
                return self.run_builtin(
                    cmd.argv,
                    out=stdout_f if stdout_f is not None else sys.stdout,
                    err=stderr_f if stderr_f is not None else sys.stderr,
                )

            exe = find_executable(name)
            if exe is None:
                err_stream = stderr_f if stderr_f is not None else sys.stdout
                err_stream.write(f"{name}: command not found\n")
                err_stream.flush()
                self.last_exit_code = 127
                return None

            proc = subprocess.Popen(
                cmd.argv,
                executable=exe,
                stdout=stdout_f if stdout_f is not None else None,
                stderr=stderr_f if stderr_f is not None else None,
            )
            self.last_exit_code = proc.wait()
            return None
        except OSError as exc:
            sys.stderr.write(f"{name}: {exc.strerror}\n")
            sys.stderr.flush()
            self.last_exit_code = 1
            return None
        finally:
            if stdout_f is not None:
                stdout_f.close()
            if stderr_f is not None:
                stderr_f.close()

    def _execute_pipeline(self, commands: list[Command]) -> None:
        n = len(commands)
        pipes = [os.pipe() for _ in range(n - 1)]
        procs: list[subprocess.Popen] = []
        threads: list[threading.Thread] = []

        def run_builtin_stage(
            cmd: Command,
            in_fd: Optional[int],
            out_fd: Optional[int],
        ) -> None:
            out_stream: Optional[TextIO] = None
            err_stream: Optional[TextIO] = None
            close_out = False
            close_err = False
            try:
                if in_fd is not None:
                    os.close(in_fd)
                if cmd.stdout_path is not None:
                    out_stream = open(cmd.stdout_path, "a" if cmd.stdout_append else "w")
                    close_out = True
                    if out_fd is not None:
                        os.close(out_fd)
                elif out_fd is not None:
                    out_stream = os.fdopen(out_fd, "w", closefd=True)
                    close_out = True
                else:
                    out_stream = sys.stdout

                if cmd.stderr_path is not None:
                    err_stream = open(cmd.stderr_path, "a" if cmd.stderr_append else "w")
                    close_err = True
                else:
                    err_stream = sys.stderr

                self.run_builtin(cmd.argv, out=out_stream, err=err_stream, in_pipeline=True)
            finally:
                if close_out and out_stream is not None:
                    out_stream.close()
                if close_err and err_stream is not None:
                    err_stream.close()

        for i, cmd in enumerate(commands):
            in_fd = pipes[i - 1][0] if i > 0 else None
            out_fd = pipes[i][1] if i < n - 1 else None

            if cmd.argv[0] in BUILTIN_SET:
                t = threading.Thread(target=run_builtin_stage, args=(cmd, in_fd, out_fd), daemon=True)
                t.start()
                threads.append(t)
                continue

            exe = find_executable(cmd.argv[0])
            if exe is None:
                sys.stderr.write(f"{cmd.argv[0]}: command not found\n")
                sys.stderr.flush()
                if in_fd is not None:
                    os.close(in_fd)
                if out_fd is not None:
                    os.close(out_fd)
                continue

            stdout_target = None
            stderr_target = None
            stdout_file = None
            stderr_file = None
            try:
                if cmd.stdout_path is not None:
                    stdout_file = open(cmd.stdout_path, "a" if cmd.stdout_append else "w")
                    stdout_target = stdout_file
                elif out_fd is not None:
                    stdout_target = out_fd
                if cmd.stderr_path is not None:
                    stderr_file = open(cmd.stderr_path, "a" if cmd.stderr_append else "w")
                    stderr_target = stderr_file

                proc = subprocess.Popen(
                    cmd.argv,
                    executable=exe,
                    stdin=in_fd if in_fd is not None else None,
                    stdout=stdout_target,
                    stderr=stderr_target,
                )
                procs.append(proc)
            finally:
                if in_fd is not None:
                    os.close(in_fd)
                if out_fd is not None:
                    os.close(out_fd)
                if stdout_file is not None:
                    stdout_file.close()
                if stderr_file is not None:
                    stderr_file.close()

        for t in threads:
            t.join()
        for proc in procs:
            self.last_exit_code = proc.wait()

    # ------------------------------------------------------------------ #
    # Completion engine
    # ------------------------------------------------------------------ #
    def _split_completion_context(self, line: str) -> tuple[bool, str, str, str]:
        """Return (is_command_pos, word, cmd_name, prev_word)."""
        parts = line.split()
        ends_with_space = line.endswith(" ") or line.endswith("\t")
        if not parts:
            return True, "", "", ""
        if ends_with_space:
            cmd_name = parts[0]
            prev_word = parts[-1]
            return False, "", cmd_name, prev_word
        if len(parts) == 1:
            word = parts[0]
            if "/" in word:
                return False, word, word, ""
            return True, word, word, ""
        return False, parts[-1], parts[0], parts[-2]

    def _complete_commands(self, prefix: str) -> list[tuple[str, str, str]]:
        names = set(b for b in BUILTINS if b.startswith(prefix))
        names.update(list_path_executables(prefix))
        return [(name, name, " ") for name in sorted(names)]

    def _complete_filenames(self, word: str) -> list[tuple[str, str, str]]:
        if "/" in word:
            dir_part, base_prefix = word.rsplit("/", 1)
            dir_prefix = dir_part + "/"
            search_dir = dir_part if dir_part else "/"
        else:
            dir_prefix = ""
            base_prefix = word
            search_dir = "."

        if not os.path.isdir(search_dir):
            return []
        try:
            entries = os.listdir(search_dir)
        except OSError:
            return []

        results: list[tuple[str, str, str]] = []
        for entry in sorted(entries):
            if entry.startswith(".") and not base_prefix.startswith("."):
                continue
            if not entry.startswith(base_prefix):
                continue
            full_path = os.path.join(search_dir, entry)
            if os.path.isdir(full_path):
                results.append((dir_prefix + entry + "/", entry + "/", ""))
            else:
                results.append((dir_prefix + entry, entry, " "))
        return results

    def _complete_programmable(
        self,
        spec: dict[str, str],
        line: str,
        word: str,
        cmd_name: str,
        prev_word: str,
    ) -> list[tuple[str, str, str]]:
        if "C" in spec:
            completer = spec["C"]
            exe = find_executable(completer)
            if exe is None:
                return []
            env = dict(os.environ)
            env["COMP_LINE"] = line
            env["COMP_POINT"] = str(len(line))
            try:
                cp = subprocess.run(
                    [completer, cmd_name, word, prev_word],
                    executable=exe,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
            except (OSError, subprocess.TimeoutExpired):
                return []
            candidates = sorted({ln.strip("\r") for ln in cp.stdout.splitlines() if ln.strip()})
            return [(c, c, " ") for c in candidates]

        if "W" in spec:
            words = spec["W"].split()
            candidates = sorted({w for w in words if w.startswith(word)})
            return [(c, c, " ") for c in candidates]

        return []

    def get_completions(self, line: str) -> tuple[str, list[tuple[str, str, str]]]:
        """Return (current_word_prefix, list of (full_text, display_text, suffix))."""
        is_cmd, word, cmd_name, prev_word = self._split_completion_context(line)
        if is_cmd:
            return word, self._complete_commands(word)
        spec = self.completions.get(cmd_name)
        if spec is not None and ("C" in spec or "W" in spec):
            return word, self._complete_programmable(spec, line, word, cmd_name, prev_word)
        return word, self._complete_filenames(word)

    # ------------------------------------------------------------------ #
    # Raw-mode interactive line editor (termios + select, no readline)
    # ------------------------------------------------------------------ #
    def read_line(self, prompt: str = PROMPT) -> Optional[str]:
        if not sys.stdin.isatty():
            sys.stdout.write(prompt)
            sys.stdout.flush()
            line = sys.stdin.readline()
            if not line:
                return None
            return line.rstrip("\r\n")

        fd = sys.stdin.fileno()
        old_attrs = termios.tcgetattr(fd)
        new_attrs = termios.tcgetattr(fd)
        # Disable canonical mode, echo, signals, and extended input processing;
        # keep OPOST/ONLCR enabled so '\n' renders as '\r\n'.
        new_attrs[0] &= ~(termios.IXON | termios.ICRNL)
        new_attrs[3] &= ~(termios.ECHO | termios.ICANON | termios.IEXTEN | termios.ISIG)
        new_attrs[6][termios.VMIN] = 1
        new_attrs[6][termios.VTIME] = 0

        buf: list[str] = []
        last_tab_line: Optional[str] = None
        hist_index: Optional[int] = None
        saved_line = ""

        def replace_line(new_text: str) -> None:
            if buf:
                sys.stdout.write("\b \b" * len(buf))
            buf.clear()
            buf.extend(new_text)
            if new_text:
                sys.stdout.write(new_text)
            sys.stdout.flush()

        try:
            # Enter raw mode BEFORE printing the prompt so input arriving
            # immediately after `$ ` is never buffered in canonical mode.
            termios.tcsetattr(fd, termios.TCSADRAIN, new_attrs)
            sys.stdout.write(prompt)
            sys.stdout.flush()
            while True:
                raw = os.read(fd, 1)
                if not raw:
                    if not buf:
                        return None
                    sys.stdout.write("\n")
                    sys.stdout.flush()
                    return "".join(buf)

                ch = raw.decode("utf-8", errors="replace")

                if ch in ("\r", "\n"):
                    sys.stdout.write("\n")
                    sys.stdout.flush()
                    return "".join(buf)

                if ch == "\x04":  # Ctrl+D
                    if not buf:
                        sys.stdout.write("\n")
                        sys.stdout.flush()
                        return None
                    continue

                if ch == "\x03":  # Ctrl+C
                    sys.stdout.write("^C\n" + prompt)
                    sys.stdout.flush()
                    buf.clear()
                    last_tab_line = None
                    hist_index = None
                    saved_line = ""
                    continue

                if ch in ("\x7f", "\x08"):  # Backspace
                    if buf:
                        buf.pop()
                        sys.stdout.write("\b \b")
                        sys.stdout.flush()
                    last_tab_line = None
                    continue

                if ch == "\t":  # TAB completion
                    current = "".join(buf)
                    word, matches = self.get_completions(current)
                    if not matches:
                        sys.stdout.write("\x07")
                        sys.stdout.flush()
                        last_tab_line = None
                    elif len(matches) == 1:
                        full, _disp, suffix = matches[0]
                        if full.startswith(word):
                            addition = full[len(word) :] + suffix
                            buf.extend(addition)
                            sys.stdout.write(addition)
                        else:
                            replace_line(current[: len(current) - len(word)] + full + suffix)
                        sys.stdout.flush()
                        last_tab_line = None
                    else:
                        lcp = longest_common_prefix([m[0] for m in matches])
                        if len(lcp) > len(word) and lcp.startswith(word):
                            addition = lcp[len(word) :]
                            buf.extend(addition)
                            sys.stdout.write(addition)
                            sys.stdout.flush()
                            last_tab_line = None
                        elif last_tab_line == current:
                            displays = "  ".join(m[1] for m in matches)
                            sys.stdout.write(f"\n{displays}\n{prompt}{current}")
                            sys.stdout.flush()
                            last_tab_line = None
                        else:
                            sys.stdout.write("\x07")
                            sys.stdout.flush()
                            last_tab_line = current
                    continue

                if ch == "\x1b":  # Escape sequence (arrows)
                    r, _, _ = select.select([fd], [], [], 0.05)
                    if r:
                        seq = os.read(fd, 1)
                        if seq == b"[":
                            r2, _, _ = select.select([fd], [], [], 0.05)
                            if r2:
                                code = os.read(fd, 1)
                                if code == b"A":  # Up arrow
                                    if self.history:
                                        if hist_index is None:
                                            saved_line = "".join(buf)
                                            hist_index = len(self.history) - 1
                                        elif hist_index > 0:
                                            hist_index -= 1
                                        replace_line(self.history[hist_index])
                                elif code == b"B":  # Down arrow
                                    if hist_index is not None:
                                        if hist_index < len(self.history) - 1:
                                            hist_index += 1
                                            replace_line(self.history[hist_index])
                                        else:
                                            hist_index = None
                                            replace_line(saved_line)
                    last_tab_line = None
                    continue

                if ord(ch) >= 32:
                    buf.append(ch)
                    sys.stdout.write(ch)
                    sys.stdout.flush()
                    last_tab_line = None
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_attrs)

    # ------------------------------------------------------------------ #
    # Main loop
    # ------------------------------------------------------------------ #
    def run(self) -> int:
        while True:
            self.reap_jobs()
            line = self.read_line(PROMPT)
            if line is None:
                self._save_histfile_on_exit()
                return self.last_exit_code
            exit_code = self.execute_line(line)
            if exit_code is not None:
                return exit_code


def main() -> None:
    shell = Shell()
    sys.exit(shell.run())


if __name__ == "__main__":
    main()
