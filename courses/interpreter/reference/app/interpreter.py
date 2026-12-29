"""Tree-walk interpreter for Lox."""

from __future__ import annotations

import time
from typing import Any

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
from .tokens import Token, TokenType, stringify


class LoxRuntimeError(Exception):
    def __init__(self, token: Token, message: str) -> None:
        super().__init__(message)
        self.token = token
        self.message = message


class ReturnSignal(Exception):
    def __init__(self, value: Any) -> None:
        super().__init__()
        self.value = value


class Environment:
    def __init__(self, enclosing: Environment | None = None) -> None:
        self.enclosing = enclosing
        self.values: dict[str, Any] = {}

    def define(self, name: str, value: Any) -> None:
        self.values[name] = value

    def ancestor(self, distance: int) -> Environment:
        env: Environment = self
        for _ in range(distance):
            assert env.enclosing is not None
            env = env.enclosing
        return env

    def get(self, name: Token) -> Any:
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        if self.enclosing is not None:
            return self.enclosing.get(name)
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")

    def get_at(self, distance: int, name: str) -> Any:
        return self.ancestor(distance).values[name]

    def assign(self, name: Token, value: Any) -> None:
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")

    def assign_at(self, distance: int, name: Token, value: Any) -> None:
        self.ancestor(distance).values[name.lexeme] = value


class LoxCallable:
    def arity(self) -> int:
        raise NotImplementedError

    def call(self, interpreter: Interpreter, arguments: list[Any]) -> Any:
        raise NotImplementedError


class ClockCallable(LoxCallable):
    def arity(self) -> int:
        return 0

    def call(self, interpreter: Interpreter, arguments: list[Any]) -> float:
        return time.time()

    def __str__(self) -> str:
        return "<native fn>"


class LoxFunction(LoxCallable):
    def __init__(
        self,
        declaration: FunctionStmt,
        closure: Environment,
        is_initializer: bool = False,
    ) -> None:
        self.declaration = declaration
        self.closure = closure
        self.is_initializer = is_initializer

    def bind(self, instance: LoxInstance) -> LoxFunction:
        env = Environment(self.closure)
        env.define("this", instance)
        return LoxFunction(self.declaration, env, self.is_initializer)

    def arity(self) -> int:
        return len(self.declaration.params)

    def call(self, interpreter: Interpreter, arguments: list[Any]) -> Any:
        env = Environment(self.closure)
        for param, arg in zip(self.declaration.params, arguments):
            env.define(param.lexeme, arg)
        try:
            interpreter._execute_block(self.declaration.body, env)
        except ReturnSignal as ret:
            if self.is_initializer:
                return self.closure.get_at(0, "this")
            return ret.value
        if self.is_initializer:
            return self.closure.get_at(0, "this")
        return None

    def __str__(self) -> str:
        return f"<fn {self.declaration.name.lexeme}>"


class LoxClass(LoxCallable):
    def __init__(
        self,
        name: str,
        superclass: LoxClass | None,
        methods: dict[str, LoxFunction],
    ) -> None:
        self.name = name
        self.superclass = superclass
        self.methods = methods

    def find_method(self, name: str) -> LoxFunction | None:
        if name in self.methods:
            return self.methods[name]
        if self.superclass is not None:
            return self.superclass.find_method(name)
        return None

    def arity(self) -> int:
        initializer = self.find_method("init")
        return initializer.arity() if initializer is not None else 0

    def call(self, interpreter: Interpreter, arguments: list[Any]) -> LoxInstance:
        instance = LoxInstance(self)
        initializer = self.find_method("init")
        if initializer is not None:
            initializer.bind(instance).call(interpreter, arguments)
        return instance

    def __str__(self) -> str:
        return self.name


class LoxInstance:
    def __init__(self, klass: LoxClass) -> None:
        self.klass = klass
        self.fields: dict[str, Any] = {}

    def get(self, name: Token) -> Any:
        if name.lexeme in self.fields:
            return self.fields[name.lexeme]
        method = self.klass.find_method(name.lexeme)
        if method is not None:
            return method.bind(self)
        raise LoxRuntimeError(name, f"Undefined property '{name.lexeme}'.")

    def set(self, name: Token, value: Any) -> None:
        self.fields[name.lexeme] = value

    def __str__(self) -> str:
        return f"{self.klass.name} instance"


class Interpreter:
    def __init__(self, locals_map: dict[Expr, int] | None = None) -> None:
        self.globals = Environment()
        self.environment = self.globals
        self.locals: dict[Expr, int] = locals_map or {}
        self.globals.define("clock", ClockCallable())

    def interpret(self, statements: list[Stmt]) -> None:
        for stmt in statements:
            self._execute(stmt)

    def evaluate(self, expr: Expr) -> Any:
        return self._evaluate(expr)

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _is_truthy(value: Any) -> bool:
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        return True

    @staticmethod
    def _is_equal(a: Any, b: Any) -> bool:
        if a is None and b is None:
            return True
        if a is None or b is None:
            return False
        if type(a) is not type(b):
            return False
        return a == b

    @staticmethod
    def _is_number(value: Any) -> bool:
        return isinstance(value, float)

    def _check_number_operand(self, operator: Token, operand: Any) -> None:
        if self._is_number(operand):
            return
        raise LoxRuntimeError(operator, "Operand must be a number.")

    def _check_number_operands(self, operator: Token, left: Any, right: Any) -> None:
        if self._is_number(left) and self._is_number(right):
            return
        raise LoxRuntimeError(operator, "Operands must be numbers.")

    def _lookup_variable(self, name: Token, expr: Expr) -> Any:
        distance = self.locals.get(expr)
        if distance is not None:
            return self.environment.get_at(distance, name.lexeme)
        return self.globals.get(name)

    # ------------------------------------------------------------------ #
    # Statements
    # ------------------------------------------------------------------ #
    def _execute(self, stmt: Stmt) -> None:
        if isinstance(stmt, Block):
            self._execute_block(stmt.statements, Environment(self.environment))
        elif isinstance(stmt, ClassStmt):
            superclass: LoxClass | None = None
            if stmt.superclass is not None:
                sc = self._evaluate(stmt.superclass)
                if not isinstance(sc, LoxClass):
                    raise LoxRuntimeError(stmt.superclass.name, "Superclass must be a class.")
                superclass = sc

            self.environment.define(stmt.name.lexeme, None)

            if stmt.superclass is not None:
                self.environment = Environment(self.environment)
                self.environment.define("super", superclass)

            methods: dict[str, LoxFunction] = {}
            for method in stmt.methods:
                func = LoxFunction(
                    method,
                    self.environment,
                    is_initializer=(method.name.lexeme == "init"),
                )
                methods[method.name.lexeme] = func

            klass = LoxClass(stmt.name.lexeme, superclass, methods)

            if stmt.superclass is not None:
                assert self.environment.enclosing is not None
                self.environment = self.environment.enclosing

            self.environment.assign(stmt.name, klass)
        elif isinstance(stmt, ExpressionStmt):
            self._evaluate(stmt.expression)
        elif isinstance(stmt, FunctionStmt):
            func = LoxFunction(stmt, self.environment, is_initializer=False)
            self.environment.define(stmt.name.lexeme, func)
        elif isinstance(stmt, IfStmt):
            if self._is_truthy(self._evaluate(stmt.condition)):
                self._execute(stmt.then_branch)
            elif stmt.else_branch is not None:
                self._execute(stmt.else_branch)
        elif isinstance(stmt, PrintStmt):
            value = self._evaluate(stmt.expression)
            print(stringify(value))
        elif isinstance(stmt, ReturnStmt):
            value = self._evaluate(stmt.value) if stmt.value is not None else None
            raise ReturnSignal(value)
        elif isinstance(stmt, VarStmt):
            value = self._evaluate(stmt.initializer) if stmt.initializer is not None else None
            self.environment.define(stmt.name.lexeme, value)
        elif isinstance(stmt, WhileStmt):
            while self._is_truthy(self._evaluate(stmt.condition)):
                self._execute(stmt.body)

    def _execute_block(self, statements: list[Stmt], environment: Environment) -> None:
        previous = self.environment
        try:
            self.environment = environment
            for stmt in statements:
                self._execute(stmt)
        finally:
            self.environment = previous

    # ------------------------------------------------------------------ #
    # Expressions
    # ------------------------------------------------------------------ #
    def _evaluate(self, expr: Expr) -> Any:
        if isinstance(expr, Literal):
            return expr.value
        if isinstance(expr, Grouping):
            return self._evaluate(expr.expression)
        if isinstance(expr, Unary):
            right = self._evaluate(expr.right)
            if expr.operator.type == TokenType.BANG:
                return not self._is_truthy(right)
            if expr.operator.type == TokenType.MINUS:
                self._check_number_operand(expr.operator, right)
                return -right
            return None
        if isinstance(expr, Binary):
            left = self._evaluate(expr.left)
            right = self._evaluate(expr.right)
            op = expr.operator.type
            if op == TokenType.PLUS:
                if self._is_number(left) and self._is_number(right):
                    return left + right
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
                raise LoxRuntimeError(
                    expr.operator, "Operands must be two numbers or two strings."
                )
            if op == TokenType.MINUS:
                self._check_number_operands(expr.operator, left, right)
                return left - right
            if op == TokenType.STAR:
                self._check_number_operands(expr.operator, left, right)
                return left * right
            if op == TokenType.SLASH:
                self._check_number_operands(expr.operator, left, right)
                if right == 0.0:
                    if left == 0.0:
                        return float("nan")
                    return float("inf") if (left > 0) == (str(right) != "-0.0") else float("-inf")
                return left / right
            if op == TokenType.GREATER:
                self._check_number_operands(expr.operator, left, right)
                return left > right
            if op == TokenType.GREATER_EQUAL:
                self._check_number_operands(expr.operator, left, right)
                return left >= right
            if op == TokenType.LESS:
                self._check_number_operands(expr.operator, left, right)
                return left < right
            if op == TokenType.LESS_EQUAL:
                self._check_number_operands(expr.operator, left, right)
                return left <= right
            if op == TokenType.BANG_EQUAL:
                return not self._is_equal(left, right)
            if op == TokenType.EQUAL_EQUAL:
                return self._is_equal(left, right)
            return None
        if isinstance(expr, Logical):
            left = self._evaluate(expr.left)
            if expr.operator.type == TokenType.OR:
                if self._is_truthy(left):
                    return left
            else:
                if not self._is_truthy(left):
                    return left
            return self._evaluate(expr.right)
        if isinstance(expr, Variable):
            return self._lookup_variable(expr.name, expr)
        if isinstance(expr, Assign):
            value = self._evaluate(expr.value)
            distance = self.locals.get(expr)
            if distance is not None:
                self.environment.assign_at(distance, expr.name, value)
            else:
                self.globals.assign(expr.name, value)
            return value
        if isinstance(expr, Call):
            callee = self._evaluate(expr.callee)
            arguments = [self._evaluate(arg) for arg in expr.arguments]
            if not isinstance(callee, LoxCallable):
                raise LoxRuntimeError(expr.paren, "Can only call functions and classes.")
            if len(arguments) != callee.arity():
                raise LoxRuntimeError(
                    expr.paren,
                    f"Expected {callee.arity()} arguments but got {len(arguments)}.",
                )
            return callee.call(self, arguments)
        if isinstance(expr, Get):
            obj = self._evaluate(expr.obj)
            if isinstance(obj, LoxInstance):
                return obj.get(expr.name)
            raise LoxRuntimeError(expr.name, "Only instances have properties.")
        if isinstance(expr, SetExpr):
            obj = self._evaluate(expr.obj)
            if not isinstance(obj, LoxInstance):
                raise LoxRuntimeError(expr.name, "Only instances have fields.")
            value = self._evaluate(expr.value)
            obj.set(expr.name, value)
            return value
        if isinstance(expr, SuperExpr):
            distance = self.locals[expr]
            superclass = self.environment.get_at(distance, "super")
            instance = self.environment.get_at(distance - 1, "this")
            method = superclass.find_method(expr.method.lexeme)
            if method is None:
                raise LoxRuntimeError(expr.method, f"Undefined property '{expr.method.lexeme}'.")
            return method.bind(instance)
        if isinstance(expr, ThisExpr):
            return self._lookup_variable(expr.keyword, expr)
        raise TypeError(f"Unknown expression node: {type(expr).__name__}")
