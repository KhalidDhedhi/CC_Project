from __future__ import annotations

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
from .ir import IRBundle, Quad


class IRGenerator:
    def __init__(self) -> None:
        self._count = 0
        self._quads: list[Quad] = []

    def generate(self, program: Program) -> IRBundle:
        self._count = 0
        self._quads = []

        for stmt in program.lines:
            if isinstance(stmt, InputStmt):
                self._quads.append(Quad("READ", stmt.name, None, None))
                continue

            if isinstance(stmt, AssignStmt):
                rhs = self._emit_expr(stmt.expr)
                self._quads.append(Quad("MOV", rhs, None, stmt.name))
                continue

            if isinstance(stmt, PrintStmt):
                value = self._emit_expr(stmt.expr)
                self._quads.append(Quad("WRITE", value, None, None))
                continue

            raise TypeError(f"Unsupported statement type: {type(stmt)!r}")

        return IRBundle(list(self._quads))

    def _emit_expr(self, expr: Expr) -> str:
        if isinstance(expr, Num):
            temp = self._new_temp()
            self._quads.append(Quad("CONST", str(expr.value), None, temp))
            return temp

        if isinstance(expr, Var):
            temp = self._new_temp()
            self._quads.append(Quad("LOAD", expr.name, None, temp))
            return temp

        if isinstance(expr, UnaryExpr):
            val = self._emit_expr(expr.value)
            temp = self._new_temp()
            op = "UPLUS" if expr.op == "+" else "UNEG"
            self._quads.append(Quad(op, val, None, temp))
            return temp

        if isinstance(expr, BinaryExpr):
            left = self._emit_expr(expr.left)
            right = self._emit_expr(expr.right)
            temp = self._new_temp()
            op_map = {
                "+": "ADD",
                "-": "SUB",
                "*": "MUL",
                "/": "DIV",
                "^": "POW",
            }
            self._quads.append(Quad(op_map[expr.op], left, right, temp))
            return temp

        if isinstance(expr, PercentExpr):
            v = self._emit_expr(expr.value)
            c = self._new_temp()
            out = self._new_temp()
            self._quads.append(Quad("CONST", "100.0", None, c))
            self._quads.append(Quad("DIV", v, c, out))
            return out

        if isinstance(expr, FuncCallExpr):
            arg = self._emit_expr(expr.arg)
            temp = self._new_temp()
            self._quads.append(Quad("SQRT", arg, None, temp))
            return temp

        raise TypeError(f"Unsupported expression type: {type(expr)!r}")

    def _new_temp(self) -> str:
        self._count += 1
        return f"r{self._count}"
