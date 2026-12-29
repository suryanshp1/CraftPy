"""CLI entry point for the reference Lox tree-walk interpreter."""

from __future__ import annotations

import sys

from .interpreter import Interpreter, LoxRuntimeError
from .lox_ast import ast_to_string
from .parser import Parser
from .resolver import Resolver
from .scanner import Scanner
from .tokens import stringify


def _emit_errors(errors: list[str]) -> None:
    for err in errors:
        print(err, file=sys.stderr)


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python -m app.main <command> <filename>", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command not in ("tokenize", "parse", "evaluate", "run"):
        print(f"Unknown command: {command}", file=sys.stderr)
        sys.exit(1)

    with open(filename, encoding="utf-8") as f:
        source = f.read()

    scanner = Scanner(source)
    tokens, scan_errors = scanner.scan_tokens()

    if command == "tokenize":
        _emit_errors(scan_errors)
        for token in tokens:
            print(token.format_token())
        if scan_errors:
            sys.exit(65)
        return

    if scan_errors:
        _emit_errors(scan_errors)
        sys.exit(65)

    parser = Parser(tokens)

    if command == "parse":
        expr = parser.parse_expression()
        if parser.errors or expr is None:
            _emit_errors(parser.errors)
            sys.exit(65)
        print(ast_to_string(expr))
        return

    if command == "evaluate":
        expr = parser.parse_expression()
        if parser.errors or expr is None:
            _emit_errors(parser.errors)
            sys.exit(65)
        interpreter = Interpreter()
        try:
            value = interpreter.evaluate(expr)
        except LoxRuntimeError as err:
            print(f"{err.message}\n[line {err.token.line}]", file=sys.stderr)
            sys.exit(70)
        print(stringify(value))
        return

    # command == "run"
    statements = parser.parse()
    if parser.errors:
        _emit_errors(parser.errors)
        sys.exit(65)

    resolver = Resolver()
    locals_map, resolve_errors = resolver.resolve(statements)
    if resolve_errors:
        _emit_errors(resolve_errors)
        sys.exit(65)

    interpreter = Interpreter(locals_map)
    try:
        interpreter.interpret(statements)
    except LoxRuntimeError as err:
        print(f"{err.message}\n[line {err.token.line}]", file=sys.stderr)
        sys.exit(70)


if __name__ == "__main__":
    main()
