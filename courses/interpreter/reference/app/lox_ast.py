"""AST node definitions for Lox expressions and statements."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .tokens import Token, format_number


# --------------------------------------------------------------------------- #
# Expressions (eq=False so every AST node has unique identity for the resolver)
# --------------------------------------------------------------------------- #
class Expr:
    pass


@dataclass(eq=False)
class Assign(Expr):
    name: Token
    value: Expr


@dataclass(eq=False)
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass(eq=False)
class Call(Expr):
    callee: Expr
    paren: Token
    arguments: list[Expr]


@dataclass(eq=False)
class Get(Expr):
    obj: Expr
    name: Token


@dataclass(eq=False)
class Grouping(Expr):
    expression: Expr


@dataclass(eq=False)
class Literal(Expr):
    value: Any


@dataclass(eq=False)
class Logical(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass(eq=False)
class SetExpr(Expr):
    obj: Expr
    name: Token
    value: Expr


@dataclass(eq=False)
class SuperExpr(Expr):
    keyword: Token
    method: Token


@dataclass(eq=False)
class ThisExpr(Expr):
    keyword: Token


@dataclass(eq=False)
class Unary(Expr):
    operator: Token
    right: Expr


@dataclass(eq=False)
class Variable(Expr):
    name: Token


# --------------------------------------------------------------------------- #
# Statements
# --------------------------------------------------------------------------- #
class Stmt:
    pass


@dataclass(eq=False)
class Block(Stmt):
    statements: list[Stmt]


@dataclass(eq=False)
class ClassStmt(Stmt):
    name: Token
    superclass: Variable | None
    methods: list[FunctionStmt]


@dataclass(eq=False)
class ExpressionStmt(Stmt):
    expression: Expr


@dataclass(eq=False)
class FunctionStmt(Stmt):
    name: Token
    params: list[Token]
    body: list[Stmt]


@dataclass(eq=False)
class IfStmt(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Stmt | None


@dataclass(eq=False)
class PrintStmt(Stmt):
    expression: Expr


@dataclass(eq=False)
class ReturnStmt(Stmt):
    keyword: Token
    value: Expr | None


@dataclass(eq=False)
class VarStmt(Stmt):
    name: Token
    initializer: Expr | None


@dataclass(eq=False)
class WhileStmt(Stmt):
    condition: Expr
    body: Stmt


# --------------------------------------------------------------------------- #
# AST Printer (S-expression format used by `parse`)
# --------------------------------------------------------------------------- #
def ast_to_string(expr: Expr) -> str:
    if isinstance(expr, Binary):
        return f"({expr.operator.lexeme} {ast_to_string(expr.left)} {ast_to_string(expr.right)})"
    if isinstance(expr, Grouping):
        return f"(group {ast_to_string(expr.expression)})"
    if isinstance(expr, Literal):
        if expr.value is None:
            return "nil"
        if isinstance(expr.value, bool):
            return "true" if expr.value else "false"
        if isinstance(expr.value, float):
            return format_number(expr.value)
        return str(expr.value)
    if isinstance(expr, Unary):
        return f"({expr.operator.lexeme} {ast_to_string(expr.right)})"
    raise TypeError(f"Cannot format expression node: {type(expr).__name__}")
