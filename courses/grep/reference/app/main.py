"""Reference solution for Build your own grep (all 33 stages).

Pure Python stdlib implementation — intentionally does NOT import `re`.
Implements a recursive-descent regex parser and continuation-passing
backtracking matcher supporting:
  - literals and escapes
  - \\d, \\w, positive [...] and negative [^...] character classes with ranges
  - ^ and $ anchors
  - . wildcard
  - +, ?, *, {n}, {n,}, {n,m} greedy quantifiers
  - | alternation and (...) capturing groups
  - \\1, \\2, ... backreferences including nested groups
  - single/multi-line stdin, single/multi-file and -r recursive search
  - -o (only-matching) output
  - --color=always|never|auto with ANSI SGR highlighting
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

HIGHLIGHT_START = "\x1b[01;31m"
HIGHLIGHT_END = "\x1b[m"

Captures = Dict[int, str]
Continuation = Callable[[int, Captures], Optional[Tuple[int, Captures]]]


# --------------------------------------------------------------------------- #
# AST nodes
# --------------------------------------------------------------------------- #
class Node:
    pass


@dataclass(frozen=True)
class Literal(Node):
    char: str


@dataclass(frozen=True)
class Digit(Node):
    pass


@dataclass(frozen=True)
class Word(Node):
    pass


@dataclass(frozen=True)
class Wildcard(Node):
    pass


@dataclass(frozen=True)
class AnchorStart(Node):
    pass


@dataclass(frozen=True)
class AnchorEnd(Node):
    pass


@dataclass(frozen=True)
class CharClass(Node):
    items: Tuple[Tuple[str, object], ...]  # ('char', c) | ('range', (a, b)) | ('digit', None) | ('word', None)
    negated: bool


@dataclass(frozen=True)
class Backref(Node):
    group_id: int


@dataclass(frozen=True)
class Group(Node):
    group_id: int
    body: Node


@dataclass(frozen=True)
class Repeat(Node):
    node: Node
    min_count: int
    max_count: Optional[int]  # None means unbounded


@dataclass(frozen=True)
class Seq(Node):
    items: Tuple[Node, ...]


@dataclass(frozen=True)
class Alt(Node):
    branches: Tuple[Node, ...]


# --------------------------------------------------------------------------- #
# Recursive-descent parser
# --------------------------------------------------------------------------- #
class Parser:
    def __init__(self, pattern: str):
        self.pattern = pattern
        self.pos = 0
        self.length = len(pattern)
        self.group_count = 0

    def peek(self) -> Optional[str]:
        if self.pos < self.length:
            return self.pattern[self.pos]
        return None

    def advance(self) -> str:
        ch = self.pattern[self.pos]
        self.pos += 1
        return ch

    def parse(self) -> Node:
        node = self.parse_alt()
        if self.pos != self.length:
            raise ValueError(f"Unexpected character {self.pattern[self.pos]!r} at index {self.pos}")
        return node

    def parse_alt(self) -> Node:
        branches = [self.parse_seq()]
        while self.peek() == "|":
            self.advance()
            branches.append(self.parse_seq())
        if len(branches) == 1:
            return branches[0]
        return Alt(tuple(branches))

    def parse_seq(self) -> Node:
        items: List[Node] = []
        while True:
            ch = self.peek()
            if ch is None or ch in ("|", ")"):
                break
            atom = self.parse_atom()
            quant = self.parse_quantifier()
            if quant is not None:
                min_c, max_c = quant
                atom = Repeat(atom, min_c, max_c)
            items.append(atom)
        return Seq(tuple(items))

    def parse_quantifier(self) -> Optional[Tuple[int, Optional[int]]]:
        ch = self.peek()
        if ch == "+":
            self.advance()
            return (1, None)
        if ch == "?":
            self.advance()
            return (0, 1)
        if ch == "*":
            self.advance()
            return (0, None)
        if ch == "{":
            return self._try_parse_brace_quantifier()
        return None

    def _try_parse_brace_quantifier(self) -> Optional[Tuple[int, Optional[int]]]:
        saved = self.pos
        self.advance()  # consume '{'
        start_digits = self.pos
        while self.peek() is not None and self.peek().isdigit():
            self.advance()
        if self.pos == start_digits:
            self.pos = saved
            return None
        min_c = int(self.pattern[start_digits:self.pos])

        ch = self.peek()
        if ch == "}":
            self.advance()
            return (min_c, min_c)
        if ch == ",":
            self.advance()
            if self.peek() == "}":
                self.advance()
                return (min_c, None)
            max_start = self.pos
            while self.peek() is not None and self.peek().isdigit():
                self.advance()
            if self.pos == max_start or self.peek() != "}":
                self.pos = saved
                return None
            max_c = int(self.pattern[max_start:self.pos])
            if max_c < min_c:
                raise ValueError(f"Invalid quantifier range {{{min_c},{max_c}}}")
            self.advance()  # consume '}'
            return (min_c, max_c)

        self.pos = saved
        return None

    def parse_atom(self) -> Node:
        ch = self.advance()
        if ch == "^":
            return AnchorStart()
        if ch == "$":
            return AnchorEnd()
        if ch == ".":
            return Wildcard()
        if ch == "[":
            return self.parse_char_class()
        if ch == "(":
            self.group_count += 1
            gid = self.group_count
            body = self.parse_alt()
            if self.peek() != ")":
                raise ValueError(f"Unclosed '(' for group {gid}")
            self.advance()
            return Group(gid, body)
        if ch == "\\":
            return self.parse_escape()
        return Literal(ch)

    def parse_escape(self) -> Node:
        if self.peek() is None:
            raise ValueError("Trailing backslash in pattern")
        ch = self.advance()
        if ch == "d":
            return Digit()
        if ch == "w":
            return Word()
        if ch.isdigit() and ch != "0":
            digits = ch
            # Support multi-digit backreferences when the group exists.
            while self.peek() is not None and self.peek().isdigit():
                candidate = int(digits + self.peek())
                if candidate <= self.group_count:
                    digits += self.advance()
                else:
                    break
            return Backref(int(digits))
        if ch == "n":
            return Literal("\n")
        if ch == "t":
            return Literal("\t")
        if ch == "r":
            return Literal("\r")
        return Literal(ch)

    def parse_char_class(self) -> CharClass:
        negated = False
        if self.peek() == "^":
            negated = True
            self.advance()
        items: List[Tuple[str, object]] = []
        first = True
        while True:
            ch = self.peek()
            if ch is None:
                raise ValueError("Unclosed '[' in pattern")
            if ch == "]" and not first:
                self.advance()
                break
            first = False
            if ch == "\\":
                self.advance()
                esc = self.peek()
                if esc is None:
                    raise ValueError("Trailing backslash inside character class")
                self.advance()
                if esc == "d":
                    items.append(("digit", None))
                elif esc == "w":
                    items.append(("word", None))
                elif esc == "n":
                    items.append(("char", "\n"))
                elif esc == "t":
                    items.append(("char", "\t"))
                else:
                    items.append(("char", esc))
                continue
            self.advance()
            # Range check: a-z (only if '-' is not immediately followed by ']')
            if self.peek() == "-" and self.pos + 1 < self.length and self.pattern[self.pos + 1] != "]":
                self.advance()  # consume '-'
                end_ch = self.advance()
                if end_ch == "\\" and self.peek() is not None:
                    end_ch = self.advance()
                items.append(("range", (ch, end_ch)))
            else:
                items.append(("char", ch))
        return CharClass(tuple(items), negated)


def compile_pattern(pattern: str) -> Node:
    return Parser(pattern).parse()


# --------------------------------------------------------------------------- #
# Continuation-passing backtracking matcher
# --------------------------------------------------------------------------- #
def is_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


def is_word(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9") or ch == "_"


def char_in_class(ch: str, node: CharClass) -> bool:
    matched = False
    for kind, val in node.items:
        if kind == "char" and ch == val:
            matched = True
            break
        if kind == "range":
            lo, hi = val  # type: ignore[misc]
            if lo <= ch <= hi:
                matched = True
                break
        if kind == "digit" and is_digit(ch):
            matched = True
            break
        if kind == "word" and is_word(ch):
            matched = True
            break
    return (not matched) if node.negated else matched


def match_node(
    node: Node,
    text: str,
    pos: int,
    caps: Captures,
    cont: Continuation,
) -> Optional[Tuple[int, Captures]]:
    if isinstance(node, Literal):
        if pos < len(text) and text[pos] == node.char:
            return cont(pos + 1, caps)
        return None

    if isinstance(node, Digit):
        if pos < len(text) and is_digit(text[pos]):
            return cont(pos + 1, caps)
        return None

    if isinstance(node, Word):
        if pos < len(text) and is_word(text[pos]):
            return cont(pos + 1, caps)
        return None

    if isinstance(node, Wildcard):
        if pos < len(text) and text[pos] != "\n":
            return cont(pos + 1, caps)
        return None

    if isinstance(node, AnchorStart):
        if pos == 0:
            return cont(pos, caps)
        return None

    if isinstance(node, AnchorEnd):
        if pos == len(text):
            return cont(pos, caps)
        return None

    if isinstance(node, CharClass):
        if pos < len(text) and char_in_class(text[pos], node):
            return cont(pos + 1, caps)
        return None

    if isinstance(node, Backref):
        captured = caps.get(node.group_id)
        if captured is None:
            return None
        end = pos + len(captured)
        if text[pos:end] == captured:
            return cont(end, caps)
        return None

    if isinstance(node, Group):
        start = pos

        def after_group(new_pos: int, new_caps: Captures) -> Optional[Tuple[int, Captures]]:
            updated = dict(new_caps)
            updated[node.group_id] = text[start:new_pos]
            return cont(new_pos, updated)

        return match_node(node.body, text, pos, caps, after_group)

    if isinstance(node, Seq):
        def match_seq(idx: int, cur_pos: int, cur_caps: Captures) -> Optional[Tuple[int, Captures]]:
            if idx == len(node.items):
                return cont(cur_pos, cur_caps)
            return match_node(
                node.items[idx],
                text,
                cur_pos,
                cur_caps,
                lambda np, nc: match_seq(idx + 1, np, nc),
            )

        return match_seq(0, pos, caps)

    if isinstance(node, Alt):
        for branch in node.branches:
            res = match_node(branch, text, pos, caps, cont)
            if res is not None:
                return res
        return None

    if isinstance(node, Repeat):
        return match_repeat(node.node, node.min_count, node.max_count, text, pos, caps, cont, 0)

    raise TypeError(f"Unknown AST node: {node!r}")


def match_repeat(
    inner: Node,
    min_c: int,
    max_c: Optional[int],
    text: str,
    pos: int,
    caps: Captures,
    cont: Continuation,
    count: int,
) -> Optional[Tuple[int, Captures]]:
    # Greedy: try consuming one more repetition before falling back to continuation.
    if max_c is None or count < max_c:
        def after_one(new_pos: int, new_caps: Captures) -> Optional[Tuple[int, Captures]]:
            if count >= min_c and new_pos == pos:
                return None
            return match_repeat(inner, min_c, max_c, text, new_pos, new_caps, cont, count + 1)

        res = match_node(inner, text, pos, caps, after_one)
        if res is not None:
            return res

    if count >= min_c:
        return cont(pos, caps)
    return None


def find_all_matches(ast: Node, line: str) -> List[Tuple[int, int]]:
    """Return all non-overlapping match spans (start, end) in `line`."""
    spans: List[Tuple[int, int]] = []
    pos = 0
    length = len(line)
    while pos <= length:
        res = match_node(ast, line, pos, {}, lambda p, c: (p, c))
        if res is not None:
            end, _ = res
            spans.append((pos, end))
            if end > pos:
                pos = end
            else:
                pos += 1
        else:
            pos += 1
    return spans


def highlight_line(line: str, spans: List[Tuple[int, int]]) -> str:
    parts: List[str] = []
    cursor = 0
    for start, end in spans:
        if end == start:
            continue
        parts.append(line[cursor:start])
        parts.append(HIGHLIGHT_START)
        parts.append(line[start:end])
        parts.append(HIGHLIGHT_END)
        cursor = end
    parts.append(line[cursor:])
    return "".join(parts)


# --------------------------------------------------------------------------- #
# CLI argument parsing & file traversal
# --------------------------------------------------------------------------- #
def parse_args(argv: List[str]) -> Tuple[str, bool, bool, str, List[str]]:
    pattern: Optional[str] = None
    recursive = False
    only_matching = False
    color = "never"
    paths: List[str] = []

    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--":
            paths.extend(argv[i + 1:])
            break
        if arg == "-E":
            if i + 1 >= len(argv):
                raise ValueError("Option -E requires a pattern argument")
            pattern = argv[i + 1]
            i += 2
            continue
        if arg.startswith("-E") and len(arg) > 2:
            pattern = arg[2:]
            i += 1
            continue
        if arg == "-r":
            recursive = True
            i += 1
            continue
        if arg == "-o":
            only_matching = True
            i += 1
            continue
        if arg.startswith("-") and not arg.startswith("--") and len(arg) > 2 and all(c in "ro" for c in arg[1:]):
            if "r" in arg[1:]:
                recursive = True
            if "o" in arg[1:]:
                only_matching = True
            i += 1
            continue
        if arg.startswith("--color="):
            value = arg.split("=", 1)[1]
            if value not in ("always", "never", "auto"):
                raise ValueError(f"Invalid --color value: {value!r}")
            color = value
            i += 1
            continue
        if arg == "--color":
            color = "always"
            i += 1
            continue
        if arg.startswith("-"):
            raise ValueError(f"Unknown option: {arg!r}")
        paths.append(arg)
        i += 1

    if pattern is None:
        raise ValueError("Expected -E <pattern>")
    return pattern, recursive, only_matching, color, paths


def collect_files(paths: List[str], recursive: bool) -> List[str]:
    files: List[str] = []
    for p in paths:
        if os.path.isdir(p):
            if not recursive:
                raise IsADirectoryError(f"{p}: Is a directory")
            for root, dirs, names in os.walk(p):
                dirs.sort()
                for name in sorted(names):
                    files.append(os.path.join(root, name))
        else:
            files.append(p)
    return files


def use_color_output(color_mode: str) -> bool:
    if color_mode == "always":
        return True
    if color_mode == "auto":
        return sys.stdout.isatty()
    return False


def process_lines(
    ast: Node,
    lines: List[str],
    prefix: str,
    only_matching: bool,
    color_enabled: bool,
) -> bool:
    found = False
    for line in lines:
        spans = find_all_matches(ast, line)
        if not spans:
            continue
        found = True
        if only_matching:
            for start, end in spans:
                matched = line[start:end]
                if color_enabled and matched:
                    matched = f"{HIGHLIGHT_START}{matched}{HIGHLIGHT_END}"
                sys.stdout.write(f"{prefix}{matched}\n")
        else:
            out_line = highlight_line(line, spans) if color_enabled else line
            sys.stdout.write(f"{prefix}{out_line}\n")
    return found


def main() -> None:
    try:
        pattern, recursive, only_matching, color_mode, paths = parse_args(sys.argv[1:])
        ast = compile_pattern(pattern)
    except ValueError as exc:
        print(f"grep: {exc}", file=sys.stderr)
        sys.exit(2)

    color_enabled = use_color_output(color_mode)
    any_match = False

    if not paths:
        data = sys.stdin.read()
        lines = data.splitlines()
        any_match = process_lines(ast, lines, "", only_matching, color_enabled)
    else:
        try:
            files = collect_files(paths, recursive)
        except OSError as exc:
            print(f"grep: {exc}", file=sys.stderr)
            sys.exit(2)
        show_prefix = recursive or len(files) > 1
        for filepath in files:
            try:
                with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError as exc:
                print(f"grep: {filepath}: {exc}", file=sys.stderr)
                sys.exit(2)
            prefix = f"{filepath}:" if show_prefix else ""
            if process_lines(ast, lines, prefix, only_matching, color_enabled):
                any_match = True

    sys.exit(0 if any_match else 1)


if __name__ == "__main__":
    main()
