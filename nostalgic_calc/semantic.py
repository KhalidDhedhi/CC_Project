from __future__ import annotations

from dataclasses import dataclass, field

from .ast import (
    AssignStmt,
    BinaryExpr,
    Expr,
    FuncCallExpr,
    InputStmt,
    Num,
    PercentExpr,
    PrintStmt,
    Program,
    UnaryExpr,
    Var,
)
from .errors import SemanticError


@dataclass
class SymbolTable:
    defined: set[str] = field(default_factory=set)

    def define(self, name: str) -> None:
        self.defined.add(name)

    def has(self, name: str) -> bool:
        return name in self.defined


class SemanticAnalyzer:
    def __init__(self) -> None:
        self.symbols = SymbolTable()

    def analyze(self, program: Program) -> None:
        for stmt in program.lines:
            if isinstance(stmt, InputStmt):
                self.symbols.define(stmt.name)
                continue

            if isinstance(stmt, AssignStmt):
                self._check_expr(stmt.expr)
                self.symbols.define(stmt.name)
                continue

            if isinstance(stmt, PrintStmt):
                self._check_expr(stmt.expr)
                continue

            raise SemanticError(f"Unsupported statement {type(stmt).__name__}")

    def _check_expr(self, expr: Expr) -> None:
        if isinstance(expr, Num):
            return

        if isinstance(expr, Var):
            if not self.symbols.has(expr.name):
                raise SemanticError(f"Undefined variable '{expr.name}'", expr.pos)
            return

        if isinstance(expr, UnaryExpr):
            self._check_expr(expr.value)
            return

        if isinstance(expr, BinaryExpr):
            self._check_expr(expr.left)
            self._check_expr(expr.right)
            return

        if isinstance(expr, PercentExpr):
            self._check_expr(expr.value)
            return

        if isinstance(expr, FuncCallExpr):
            self._check_expr(expr.arg)
            return

        raise SemanticError(f"Unsupported expression {type(expr).__name__}")
