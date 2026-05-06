from __future__ import annotations

from dataclasses import dataclass

from .errors import SourcePos


@dataclass(frozen=True)
class Program:
    lines: list[Stmt]


class Stmt:
    pass


@dataclass(frozen=True)
class InputStmt(Stmt):
    name: str
    pos: SourcePos | None = None


@dataclass(frozen=True)
class PrintStmt(Stmt):
    expr: Expr
    pos: SourcePos | None = None


@dataclass(frozen=True)
class AssignStmt(Stmt):
    name: str
    expr: Expr
    pos: SourcePos | None = None


class Expr:
    pass


@dataclass(frozen=True)
class Num(Expr):
    value: float
    pos: SourcePos | None = None


@dataclass(frozen=True)
class Var(Expr):
    name: str
    pos: SourcePos | None = None


@dataclass(frozen=True)
class UnaryExpr(Expr):
    op: str
    value: Expr
    pos: SourcePos | None = None


@dataclass(frozen=True)
class BinaryExpr(Expr):
    left: Expr
    op: str
    right: Expr
    pos: SourcePos | None = None


@dataclass(frozen=True)
class PercentExpr(Expr):
    value: Expr
    pos: SourcePos | None = None


@dataclass(frozen=True)
class FuncCallExpr(Expr):
    name: str
    arg: Expr
    pos: SourcePos | None = None
