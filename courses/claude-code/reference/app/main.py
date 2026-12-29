"""Reference solution for Build your own Claude Code (all 18 stages, stdlib only)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "anthropic/claude-haiku-4.5"
MAX_TURNS = 20

SEVERITY_NAMES = {
    1: "error",
    2: "warning",
    3: "info",
    4: "hint",
}

LANGUAGE_IDS = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".tsx": "typescriptreact",
    ".jsx": "javascriptreact",
    ".go": "go",
    ".rs": "rust",
    ".json": "json",
}


# --------------------------------------------------------------------------- #
# Tool schemas (OpenAI-compatible Chat Completions format)
# --------------------------------------------------------------------------- #
READ_TOOL = {
    "type": "function",
    "function": {
        "name": "Read",
        "description": "Read and return the UTF-8 contents of a file.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to read.",
                }
            },
            "required": ["file_path"],
        },
    },
}

WRITE_TOOL = {
    "type": "function",
    "function": {
        "name": "Write",
        "description": "Write UTF-8 content to a file, creating parent directories if needed.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to write.",
                },
                "content": {
                    "type": "string",
                    "description": "Full text content to write to the file.",
                },
            },
            "required": ["file_path", "content"],
        },
    },
}

BASH_TOOL = {
    "type": "function",
    "function": {
        "name": "Bash",
        "description": "Execute a shell command and return its stdout and stderr.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "Shell command to execute.",
                }
            },
            "required": ["command"],
        },
    },
}

SKILL_TOOL = {
    "type": "function",
    "function": {
        "name": "Skill",
        "description": "Invoke a reusable skill by name and return its instructions.",
        "parameters": {
            "type": "object",
            "properties": {
                "skill": {
                    "type": "string",
                    "description": "Name of the skill to invoke.",
                },
                "args": {
                    "type": "string",
                    "description": "Optional arguments passed to the skill.",
                },
            },
            "required": ["skill"],
        },
    },
}

LSP_TOOL = {
    "type": "function",
    "function": {
        "name": "LSP",
        "description": (
            "Query the Language Server Protocol for code intelligence. "
            "Line and character numbers are 1-based."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["goToDefinition", "findReferences", "diagnostics"],
                    "description": "LSP operation to run.",
                },
                "file_path": {
                    "type": "string",
                    "description": "Path to the source file.",
                },
                "line": {
                    "type": "integer",
                    "description": "1-based line number (for goToDefinition/findReferences).",
                },
                "character": {
                    "type": "integer",
                    "description": "1-based column number (for goToDefinition/findReferences).",
                },
            },
            "required": ["operation", "file_path"],
        },
    },
}


# --------------------------------------------------------------------------- #
# Skills discovery & rendering
# --------------------------------------------------------------------------- #
@dataclass
class Skill:
    name: str
    description: str
    body: str
    directory: Path
    context: str = "inline"  # "inline" or "fork"
    scripts: list[Path] = field(default_factory=list)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse minimal YAML frontmatter delimited by --- without third-party libs."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return {}, text
    meta: dict[str, str] = {}
    for line in lines[1:end]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        meta[key] = value
    body = "\n".join(lines[end + 1 :]).strip()
    return meta, body


def load_skills(skills_dir: Optional[str]) -> dict[str, Skill]:
    """Discover <dir>/<skill>/SKILL.md files."""
    if skills_dir:
        root = Path(skills_dir).expanduser().resolve()
    else:
        default = Path.cwd() / ".claude" / "skills"
        if not default.is_dir():
            return {}
        root = default.resolve()

    if not root.is_dir():
        return {}

    skills: dict[str, Skill] = {}
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        skill_file = entry / "SKILL.md"
        if not skill_file.is_file():
            continue
        raw = skill_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        name = meta.get("name") or entry.name
        description = meta.get("description", "")
        context = meta.get("context", "inline").lower()
        scripts_dir = entry / "scripts"
        scripts = sorted(p for p in scripts_dir.iterdir() if p.is_file()) if scripts_dir.is_dir() else []
        skills[name] = Skill(
            name=name,
            description=description,
            body=body,
            directory=entry,
            context=context,
            scripts=scripts,
        )
    return skills


def render_skill(skill: Skill, args: str = "") -> str:
    """Substitute skill directory and arguments into a skill body."""
    body = skill.body
    skill_dir = str(skill.directory)
    body = body.replace("${CLAUDE_SKILL_DIR}", skill_dir).replace("$CLAUDE_SKILL_DIR", skill_dir)

    args = args.strip()
    has_arg_placeholder = "$ARGUMENTS" in body or bool(re.search(r"\$[1-9]\b", body))
    if "$ARGUMENTS" in body:
        body = body.replace("$ARGUMENTS", args)

    tokens = shlex.split(args) if args else []
    for idx in range(1, 10):
        placeholder = f"${idx}"
        if placeholder in body:
            value = tokens[idx - 1] if idx - 1 < len(tokens) else ""
            body = re.sub(rf"\${idx}\b", lambda _m, v=value: v, body)

    parts = [f"# Skill: {skill.name}", f"Base directory: {skill_dir}"]
    if skill.scripts:
        script_list = "\n".join(f"- {p}" for p in skill.scripts)
        parts.append(f"Bundled scripts:\n{script_list}")
    parts.append(body)
    if args and not has_arg_placeholder:
        parts.append(f"ARGUMENTS: {args}")
    return "\n\n".join(parts)


def build_skills_catalog(skills: dict[str, Skill]) -> str:
    if not skills:
        return ""
    lines = [
        "Available skills (invoke via the `Skill` tool when relevant; "
        "do not guess a skill's instructions before loading it):"
    ]
    for skill in skills.values():
        desc = f": {skill.description}" if skill.description else ""
        lines.append(f"- {skill.name}{desc}")
    return "\n".join(lines)


def parse_leading_skills(prompt: str, skills: dict[str, Skill]) -> tuple[list[Skill], str]:
    """Extract one or more leading `/skill-name` invocations and remaining args."""
    remaining = prompt.lstrip()
    invoked: list[Skill] = []
    while remaining.startswith("/"):
        match = re.match(r"^/([A-Za-z0-9._-]+)(?:\s+|$)", remaining)
        if not match:
            break
        name = match.group(1)
        if name not in skills:
            break
        invoked.append(skills[name])
        remaining = remaining[match.end() :].lstrip()
    return invoked, remaining


# --------------------------------------------------------------------------- #
# Minimal stdlib LSP JSON-RPC 2.0 client over stdio
# --------------------------------------------------------------------------- #
class LSPClient:
    def __init__(self, command: str, root_dir: Path):
        self.command = command
        self.root_dir = root_dir.resolve()
        self._proc: Optional[subprocess.Popen[bytes]] = None
        self._write_lock = threading.Lock()
        self._next_id = 1
        self._pending: dict[int, tuple[threading.Event, list[Any]]] = {}
        self._pending_lock = threading.Lock()
        self._diag_cond = threading.Condition()
        self._diagnostics: dict[str, list[dict[str, Any]]] = {}
        self._diag_versions: dict[str, int] = {}
        self._doc_versions: dict[str, int] = {}
        self._doc_texts: dict[str, str] = {}
        self._reader_thread: Optional[threading.Thread] = None
        self._closed = False

    def start(self) -> None:
        argv = shlex.split(self.command)
        self._proc = subprocess.Popen(
            argv,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(self.root_dir),
        )
        self._reader_thread = threading.Thread(target=self._read_loop, daemon=True)
        self._reader_thread.start()
        self.request(
            "initialize",
            {
                "processId": os.getpid(),
                "rootUri": self.root_dir.as_uri(),
                "capabilities": {
                    "textDocument": {
                        "synchronization": {"didSave": True},
                        "definition": {},
                        "references": {},
                        "publishDiagnostics": {},
                    }
                },
            },
        )
        self.notify("initialized", {})

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._proc is None:
            return
        try:
            if self._proc.poll() is None:
                try:
                    self.request("shutdown", None, timeout=2.0)
                except Exception:
                    pass
                try:
                    self.notify("exit", None)
                except Exception:
                    pass
                try:
                    self._proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    self._proc.kill()
        finally:
            if self._reader_thread:
                self._reader_thread.join(timeout=1.0)

    def _send(self, payload: dict[str, Any]) -> None:
        if not self._proc or not self._proc.stdin:
            raise RuntimeError("LSP server is not running")
        body = json.dumps(payload).encode("utf-8")
        header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
        with self._write_lock:
            self._proc.stdin.write(header + body)
            self._proc.stdin.flush()

    def _read_message(self) -> Optional[dict[str, Any]]:
        assert self._proc and self._proc.stdout
        stream = self._proc.stdout
        headers: dict[str, str] = {}
        while True:
            line = stream.readline()
            if not line:
                return None
            if line in (b"\r\n", b"\n"):
                break
            decoded = line.decode("ascii", errors="replace").strip()
            if ":" in decoded:
                k, v = decoded.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        length = int(headers.get("content-length", "0"))
        if length <= 0:
            return None
        data = b""
        while len(data) < length:
            chunk = stream.read(length - len(data))
            if not chunk:
                return None
            data += chunk
        return json.loads(data.decode("utf-8"))

    def _read_loop(self) -> None:
        while not self._closed:
            try:
                msg = self._read_message()
            except Exception:
                break
            if msg is None:
                break
            if "id" in msg and ("result" in msg or "error" in msg):
                req_id = msg["id"]
                with self._pending_lock:
                    entry = self._pending.pop(req_id, None)
                if entry is not None:
                    event, holder = entry
                    holder.append(msg)
                    event.set()
            elif msg.get("method") == "textDocument/publishDiagnostics":
                params = msg.get("params") or {}
                uri = params.get("uri")
                if uri:
                    with self._diag_cond:
                        self._diagnostics[uri] = params.get("diagnostics") or []
                        self._diag_versions[uri] = self._diag_versions.get(uri, 0) + 1
                        self._diag_cond.notify_all()
        # Wake any waiting requests on EOF
        with self._pending_lock:
            for event, holder in self._pending.values():
                holder.append({"error": {"message": "LSP server closed stdout"}})
                event.set()
            self._pending.clear()

    def request(self, method: str, params: Any, timeout: float = 10.0) -> Any:
        event = threading.Event()
        holder: list[Any] = []
        with self._pending_lock:
            req_id = self._next_id
            self._next_id += 1
            self._pending[req_id] = (event, holder)
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self._send(payload)
        if not event.wait(timeout=timeout):
            with self._pending_lock:
                self._pending.pop(req_id, None)
            raise TimeoutError(f"LSP request {method} timed out after {timeout}s")
        resp = holder[0]
        if "error" in resp:
            raise RuntimeError(f"LSP error in {method}: {resp['error']}")
        return resp.get("result")

    def notify(self, method: str, params: Any) -> None:
        payload: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        self._send(payload)

    def _language_id(self, path: Path) -> str:
        return LANGUAGE_IDS.get(path.suffix.lower(), "plaintext")

    def sync_file(self, file_path: str, wait_diagnostics: bool = True, timeout: float = 1.0) -> tuple[str, list[dict[str, Any]]]:
        """Ensure the LSP server has the latest on-disk contents of file_path."""
        path = Path(file_path).resolve()
        uri = path.as_uri()
        text = path.read_text(encoding="utf-8")

        with self._diag_cond:
            prev_diag_ver = self._diag_versions.get(uri, 0)

        changed = False
        if uri not in self._doc_versions:
            self._doc_versions[uri] = 1
            self._doc_texts[uri] = text
            self.notify(
                "textDocument/didOpen",
                {
                    "textDocument": {
                        "uri": uri,
                        "languageId": self._language_id(path),
                        "version": 1,
                        "text": text,
                    }
                },
            )
            changed = True
        elif self._doc_texts.get(uri) != text:
            new_ver = self._doc_versions[uri] + 1
            self._doc_versions[uri] = new_ver
            self._doc_texts[uri] = text
            self.notify(
                "textDocument/didChange",
                {
                    "textDocument": {"uri": uri, "version": new_ver},
                    "contentChanges": [{"text": text}],
                },
            )
            changed = True

        if wait_diagnostics and changed:
            with self._diag_cond:
                self._diag_cond.wait_for(
                    lambda: self._diag_versions.get(uri, 0) > prev_diag_ver,
                    timeout=timeout,
                )

        with self._diag_cond:
            return uri, list(self._diagnostics.get(uri, []))

    def format_diagnostics(self, diagnostics: list[dict[str, Any]]) -> str:
        if not diagnostics:
            return "No diagnostics."
        lines = []
        for diag in diagnostics:
            rng = diag.get("range") or {}
            start = rng.get("start") or {}
            line = int(start.get("line", 0)) + 1
            col = int(start.get("character", 0)) + 1
            sev = SEVERITY_NAMES.get(int(diag.get("severity", 1)), "error")
            msg = diag.get("message", "")
            lines.append(f"line {line}:{col} [{sev}] {msg}")
        return "\n".join(lines)

    def _format_locations(self, result: Any) -> str:
        if not result:
            return "No locations found."
        locs = result if isinstance(result, list) else [result]
        lines = []
        for loc in locs:
            if not isinstance(loc, dict):
                continue
            uri = loc.get("uri") or loc.get("targetUri") or ""
            rng = loc.get("range") or loc.get("targetSelectionRange") or {}
            start = rng.get("start") or {}
            line = int(start.get("line", 0)) + 1
            col = int(start.get("character", 0)) + 1
            if uri.startswith("file://"):
                display = urllib.request.url2pathname(uri[len("file://") :])
            else:
                display = uri
            lines.append(f"{display}:{line}:{col}")
        return "\n".join(lines) if lines else "No locations found."

    def execute(self, operation: str, file_path: str, line: int = 1, character: int = 1) -> str:
        uri, diags = self.sync_file(file_path, wait_diagnostics=(operation == "diagnostics"))
        if operation == "diagnostics":
            return self.format_diagnostics(diags)
        pos = {"line": max(0, int(line) - 1), "character": max(0, int(character) - 1)}
        if operation == "goToDefinition":
            result = self.request(
                "textDocument/definition",
                {"textDocument": {"uri": uri}, "position": pos},
            )
            return self._format_locations(result)
        if operation == "findReferences":
            result = self.request(
                "textDocument/references",
                {
                    "textDocument": {"uri": uri},
                    "position": pos,
                    "context": {"includeDeclaration": True},
                },
            )
            return self._format_locations(result)
        return f"Unknown LSP operation: {operation}"


# --------------------------------------------------------------------------- #
# HTTP client for OpenAI-compatible Chat Completions
# --------------------------------------------------------------------------- #
def chat_completion(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    base_url: str,
    api_key: str,
    model: str,
) -> dict[str, Any]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
    }
    if tools:
        payload["tools"] = tools

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LLM API returned HTTP {exc.code}: {body}") from exc


# --------------------------------------------------------------------------- #
# Agent runtime
# --------------------------------------------------------------------------- #
class Agent:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        skills: dict[str, Skill],
        lsp: Optional[LSPClient],
    ):
        self.base_url = base_url
        self.api_key = api_key
        self.model = model
        self.skills = skills
        self.lsp = lsp

    def _tools(self, allow_skills: bool = True) -> list[dict[str, Any]]:
        tools = [READ_TOOL, WRITE_TOOL, BASH_TOOL]
        if allow_skills and self.skills:
            tools.append(SKILL_TOOL)
        if self.lsp is not None:
            tools.append(LSP_TOOL)
        return tools

    def _exec_read(self, args: dict[str, Any]) -> str:
        path = Path(args["file_path"])
        try:
            return path.read_text(encoding="utf-8")
        except Exception as exc:
            return f"Error reading {path}: {exc}"

    def _exec_write(self, args: dict[str, Any]) -> str:
        path = Path(args["file_path"])
        content = args.get("content", "")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            data = content.encode("utf-8")
            path.write_bytes(data)
        except Exception as exc:
            return f"Error writing {path}: {exc}"
        result = f"Wrote {len(data)} bytes to {path}"
        if self.lsp is not None:
            try:
                _uri, diags = self.lsp.sync_file(str(path), wait_diagnostics=True)
                if diags:
                    result += "\nDiagnostics:\n" + self.lsp.format_diagnostics(diags)
            except Exception as exc:
                result += f"\nDiagnostics unavailable: {exc}"
        return result

    def _exec_bash(self, args: dict[str, Any]) -> str:
        command = args.get("command", "")
        try:
            cp = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            return "Error: command timed out after 30s"
        except Exception as exc:
            return f"Error running command: {exc}"

        parts = []
        if cp.stdout:
            parts.append(cp.stdout)
        if cp.stderr:
            parts.append(cp.stderr)
        if not parts and cp.returncode != 0:
            return f"Command exited with code {cp.returncode}"
        return "".join(parts)

    def _exec_skill_subagent(self, skill: Skill, skill_args: str) -> str:
        rendered = render_skill(skill, skill_args)
        sub_messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": (
                    "You are a focused subagent executing a skill in an isolated context.\n\n"
                    + rendered
                ),
            },
            {
                "role": "user",
                "content": skill_args.strip() or f"Execute the '{skill.name}' skill.",
            },
        ]
        return self._run_loop(sub_messages, allow_skills=False)

    def _exec_skill(self, args: dict[str, Any]) -> str:
        name = args.get("skill", "")
        skill_args = args.get("args", "") or ""
        skill = self.skills.get(name)
        if skill is None:
            available = ", ".join(sorted(self.skills)) or "(none)"
            return f"Unknown skill '{name}'. Available skills: {available}"
        if skill.context == "fork":
            return self._exec_skill_subagent(skill, skill_args)
        return render_skill(skill, skill_args)

    def _exec_lsp(self, args: dict[str, Any]) -> str:
        if self.lsp is None:
            return "LSP is not configured."
        try:
            return self.lsp.execute(
                operation=args.get("operation", ""),
                file_path=args.get("file_path", ""),
                line=int(args.get("line", 1)),
                character=int(args.get("character", 1)),
            )
        except Exception as exc:
            return f"LSP error: {exc}"

    def execute_tool(self, name: str, raw_args: str, allow_skills: bool = True) -> str:
        try:
            args = json.loads(raw_args) if raw_args else {}
        except json.JSONDecodeError as exc:
            return f"Invalid JSON arguments for {name}: {exc}"
        if name == "Read":
            return self._exec_read(args)
        if name == "Write":
            return self._exec_write(args)
        if name == "Bash":
            return self._exec_bash(args)
        if name == "Skill" and allow_skills:
            return self._exec_skill(args)
        if name == "LSP":
            return self._exec_lsp(args)
        return f"Unknown tool: {name}"

    def _run_loop(self, messages: list[dict[str, Any]], allow_skills: bool = True) -> str:
        tools = self._tools(allow_skills=allow_skills)
        for _ in range(MAX_TURNS):
            data = chat_completion(messages, tools, self.base_url, self.api_key, self.model)
            choices = data.get("choices") or []
            if not choices:
                raise RuntimeError(f"LLM response contained no choices: {data}")
            message = choices[0].get("message") or {}
            tool_calls = message.get("tool_calls") or []
            assistant_msg: dict[str, Any] = {
                "role": "assistant",
                "content": message.get("content"),
            }
            if tool_calls:
                assistant_msg["tool_calls"] = tool_calls
            messages.append(assistant_msg)

            if not tool_calls:
                return message.get("content") or ""

            for tc in tool_calls:
                fn = tc.get("function") or {}
                output = self.execute_tool(
                    fn.get("name", ""),
                    fn.get("arguments", "{}"),
                    allow_skills=allow_skills,
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.get("id", ""),
                        "content": output,
                    }
                )
        raise RuntimeError(f"Agent exceeded maximum turns ({MAX_TURNS})")

    def run(self, prompt: str) -> str:
        messages: list[dict[str, Any]] = []
        catalog = build_skills_catalog(self.skills)
        if catalog:
            messages.append({"role": "system", "content": catalog})

        invoked, remaining = parse_leading_skills(prompt, self.skills)
        if invoked:
            forked = [s for s in invoked if s.context == "fork"]
            inline = [s for s in invoked if s.context != "fork"]
            if forked and not inline and len(forked) == 1:
                return self._exec_skill_subagent(forked[0], remaining)
            for skill in inline:
                messages.append({"role": "system", "content": render_skill(skill, remaining)})
            for skill in forked:
                summary = self._exec_skill_subagent(skill, remaining)
                messages.append(
                    {
                        "role": "system",
                        "content": f"Subagent output for skill '{skill.name}':\n{summary}",
                    }
                )
            user_text = remaining or f"Apply: {', '.join(s.name for s in invoked)}"
            messages.append({"role": "user", "content": user_text})
        else:
            messages.append({"role": "user", "content": prompt})

        return self._run_loop(messages, allow_skills=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build your own Claude Code")
    parser.add_argument("-p", "--prompt", required=True, help="Prompt to send to the model")
    parser.add_argument("--skills-dir", help="Directory containing SKILL.md skill folders")
    parser.add_argument("--lsp-cmd", help="Command to launch an LSP server over stdio")
    args = parser.parse_args()

    base_url = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL)
    api_key = os.environ.get("OPENAI_API_KEY", "")
    model = os.environ.get("MODEL", DEFAULT_MODEL)

    skills = load_skills(args.skills_dir)
    lsp: Optional[LSPClient] = None
    if args.lsp_cmd:
        lsp = LSPClient(args.lsp_cmd, Path.cwd())
        lsp.start()

    try:
        agent = Agent(base_url=base_url, api_key=api_key, model=model, skills=skills, lsp=lsp)
        output = agent.run(args.prompt)
        sys.stdout.write(output)
        if output and not output.endswith("\n"):
            sys.stdout.write("\n")
    finally:
        if lsp is not None:
            lsp.close()


if __name__ == "__main__":
    main()
