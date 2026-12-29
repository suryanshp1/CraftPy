"""Static semantic analysis and variable resolution pass for Lox."""

from __future__ import annotations

from enum import Enum, auto

from .lox_ast import (
    Assign,
    Binary,
    Block,
    Call,
    ClassStmt,
    Expr,
    ExpressionStmt,
    FunctionStmt,
    Get,
    Grouping,
    IfStmt,
    Literal,
    Logical,
    PrintStmt,
    ReturnStmt,
    SetExpr,
    Stmt,
    SuperExpr,
    ThisExpr,
    Unary,
    Variable,
    VarStmt,
    WhileStmt,
)
from .tokens import Token, TokenType


class FunctionType(Enum):
    NONE = auto()
    FUNCTION = auto()
    INITIALIZER = auto()
    METHOD = auto()


class ClassType(Enum):
    NONE = auto()
    CLASS = auto()
    SUBCLASS = auto()


class Resolver:
    def __init__(self) -> None:
        self.scopes: list[dict[str, bool]] = []
        self.locals: dict[Expr, int] = {}
        self.errors: list[str] = []
        self.current_function = FunctionType.NONE
        self.current_class = ClassType.NONE

    def resolve(self, statements: list[Stmt]) -> tuple[dict[Expr, int], list[str]]:
        for stmt in statements:
            self._resolve_stmt(stmt)
        return self.locals, self.errors

    def _error(self, token: Token, message: str) -> None:
        if token.type == TokenType.EOF:
            self.errors.append(f"[line {token.line}] Error at end: {message}")
        else:
            self.errors.append(f"[line {token.line}] Error at '{token.lexeme}': {message}")

    def _begin_scope(self) -> None:
        self.scopes.append({})

    def _end_scope(self) -> None:
        self.scopes.pop()

    def _declare(self, name: Token) -> None:
        if not self.scopes:
            return
        scope = self.scopes[-1]
        if name.lexeme in scope:
            self._error(name, "Already a variable with this name in this scope.")
        scope[name.lexeme] = False

    def _define(self, name: Token) -> None:
        if not self.scopes:
            return
        self.scopes[-1][name.lexeme] = True

    def _resolve_local(self, expr: Expr, name: Token) -> None:
        for i in range(len(self.scopes) - 1, -1, -1):
            if name.lexeme in self.scopes[i]:
                self.locals[expr] = len(self.scopes) - 1 - i
                return

    def _resolve_function(self, func: FunctionStmt, func_type: FunctionType) -> None:
        enclosing = self.current_function
        self.current_function = func_type
        self._begin_scope()
        for param in func.params:
            self._declare(param)
            self._define(param)
        for stmt in func.body:
            self._resolve_stmt(stmt)
        self._end_scope()
        self.current_function = enclosing

    def _resolve_stmt(self, stmt: Stmt) -> None:
        if isinstance(stmt, Block):
            self._begin_scope()
            for inner in stmt.statements:
                self._resolve_stmt(inner)
            self._end_scope()
        elif isinstance(stmt, ClassStmt):
            enclosing_class = self.current_class
            self.current_class = ClassType.CLASS
            self._declare(stmt.name)
            self._define(stmt.name)

            if stmt.superclass is not None:
                if stmt.name.lexeme == stmt.superclass.name.lexeme:
                    self._error(stmt.superclass.name, "A class can't inherit from itself.")
                self.current_class = ClassType.SUBCLASS
                self._resolve_expr(stmt.superclass)
                self._begin_scope()
                self.scopes[-1]["super"] = True

            self._begin_scope()
            self.scopes[-1]["this"] = True
            for method in stmt.methods:
                declaration = (
                    FunctionType.INITIALIZER
                    if method.name.lexeme == "init"
                    else FunctionType.METHOD
                )
                self._resolve_function(method, declaration)
            self._end_scope()

            if stmt.superclass is not None:
                self._end_scope()
            self.current_class = enclosing_class
        elif isinstance(stmt, ExpressionStmt):
            self._resolve_expr(stmt.expression)
        elif isinstance(stmt, FunctionStmt):
            self._declare(stmt.name)
            self._define(stmt.name)
            self._resolve_function(stmt, FunctionType.FUNCTION)
        elif isinstance(stmt, IfStmt):
            self._resolve_expr(stmt.condition)
            self._resolve_stmt(stmt.then_branch)
            if stmt.else_branch is not None:
                self._resolve_stmt(stmt.else_branch)
        elif isinstance(stmt, PrintStmt):
            self._resolve_expr(stmt.expression)
        elif isinstance(stmt, ReturnStmt):
            if self.current_function == FunctionType.NONE:
                self._error(stmt.keyword, "Can't return from top-level code.")
            if stmt.value is not None:
                if self.current_function == FunctionType.INITIALIZER:
                    self._error(stmt.keyword, "Can't return a value from an initializer.")
                self._resolve_expr(stmt.value)
        elif isinstance(stmt, VarStmt):
            self._declare(stmt.name)
            if stmt.initializer is not None:
                self._resolve_expr(stmt.initializer)
            self._define(stmt.name)
        elif isinstance(stmt, WhileStmt):
            self._resolve_expr(stmt.condition)
            self._resolve_stmt(stmt.body)

    def _resolve_expr(self, expr: Expr) -> None:
        if isinstance(expr, Assign):
            self._resolve_expr(expr.value)
            self._resolve_local(expr, expr.name)
        elif isinstance(expr, Binary):
            self._resolve_expr(expr.left)
            self._resolve_expr(expr.right)
        elif isinstance(expr, Call):
            self._resolve_expr(expr.callee)
            for arg in expr.arguments:
                self._resolve_expr(arg)
        elif isinstance(expr, Get):
            self._resolve_expr(expr.obj)
        elif isinstance(expr, Grouping):
            self._resolve_expr(expr.expression)
        elif isinstance(expr, Literal):
            return
        elif isinstance(expr, Logical):
            self._resolve_expr(expr.left)
            self._resolve_expr(expr.right)
        elif isinstance(expr, SetExpr):
            self._resolve_expr(expr.value)
            self._resolve_expr(expr.obj)
        elif isinstance(expr, SuperExpr):
            if self.current_class == ClassType.NONE:
                self._error(expr.keyword, "Can't use 'super' outside of a class.")
            elif self.current_class != ClassType.SUBCLASS:
                self._error(expr.keyword, "Can't use 'super' in a class with no superclass.")
            self._resolve_local(expr, expr.keyword)
        elif isinstance(expr, ThisExpr):
            if self.current_class == ClassType.NONE:
                self._error(expr.keyword, "Can't use 'this' outside of a class.")
                return
            self._resolve_local(expr, expr.keyword)
        elif isinstance(expr, Unary):
            self._resolve_expr(expr.right)
        elif isinstance(expr, Variable):
            if self.scopes and self.scopes[-1].get(expr.name.lexeme) is False:
                self._error(expr.name, "Can't read local variable in its own initializer.")
            self._resolve_local(expr, expr.name)
