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
    Stmt,
    UnaryExpr,
    Var,
)
from .errors import ParseError, SourcePos
from .tokens import TokType, Token


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.cur = 0

    def parse(self) -> Program:
        lines: list[Stmt] = []

        while not self._at_end():
            while self._match(TokType.NEWLINE):
                pass

            if self._at_end():
                break

            lines.append(self._statement())
            while self._match(TokType.NEWLINE):
                pass

        return Program(lines)

    def _statement(self) -> Stmt:
        if self._match(TokType.INPUT):
            key = self._prev()
            ident = self._consume(TokType.IDENT, "Expected identifier after INPUT")
            return InputStmt(ident.lexeme, SourcePos(key.line, key.column))

        if self._match(TokType.PRINT):
            key = self._prev()
            return PrintStmt(self._expr(), SourcePos(key.line, key.column))

        if self._check(TokType.IDENT) and self._check_next(TokType.ASSIGN):
            ident = self._advance()
            self._advance()
            return AssignStmt(
                ident.lexeme,
                self._expr(),
                SourcePos(ident.line, ident.column),
            )

        tok = self._peek()
        raise ParseError(
            f"Invalid statement start {tok.lexeme!r}",
            SourcePos(tok.line, tok.column),
        )

    def _expr(self) -> Expr:
        return self._additive()

    def _additive(self) -> Expr:
        left = self._multiplicative()
        while self._match(TokType.PLUS, TokType.MINUS):
            op_tok = self._prev()
            right = self._multiplicative()
            left = BinaryExpr(left, op_tok.lexeme, right, SourcePos(op_tok.line, op_tok.column))
        return left

    def _multiplicative(self) -> Expr:
        left = self._power()
        while self._match(TokType.STAR, TokType.SLASH):
            op_tok = self._prev()
            right = self._power()
            left = BinaryExpr(left, op_tok.lexeme, right, SourcePos(op_tok.line, op_tok.column))
        return left

    def _power(self) -> Expr:
        left = self._unary()
        if self._match(TokType.CARET):
            op_tok = self._prev()
            right = self._power()
            left = BinaryExpr(left, op_tok.lexeme, right, SourcePos(op_tok.line, op_tok.column))
        return left

    def _unary(self) -> Expr:
        if self._match(TokType.PLUS, TokType.MINUS):
            op_tok = self._prev()
            return UnaryExpr(op_tok.lexeme, self._unary(), SourcePos(op_tok.line, op_tok.column))
        return self._postfix()

    def _postfix(self) -> Expr:
        out = self._primary()
        while self._match(TokType.PERCENT):
            p_tok = self._prev()
            out = PercentExpr(out, SourcePos(p_tok.line, p_tok.column))
        return out

    def _primary(self) -> Expr:
        if self._match(TokType.NUMBER):
            tok = self._prev()
            return Num(float(tok.lexeme), SourcePos(tok.line, tok.column))

        if self._match(TokType.IDENT):
            tok = self._prev()
            return Var(tok.lexeme, SourcePos(tok.line, tok.column))

        if self._match(TokType.SQRT):
            tok = self._prev()
            self._consume(TokType.LPAREN, "Expected '(' after sqrt")
            arg = self._expr()
            self._consume(TokType.RPAREN, "Expected ')' after sqrt argument")
            return FuncCallExpr("sqrt", arg, SourcePos(tok.line, tok.column))

        if self._match(TokType.LPAREN):
            inner = self._expr()
            self._consume(TokType.RPAREN, "Expected ')' after expression")
            return inner

        tok = self._peek()
        raise ParseError(
            f"Expected expression but found {tok.lexeme!r}",
            SourcePos(tok.line, tok.column),
        )

    def _consume(self, typ: TokType, msg: str) -> Token:
        if self._check(typ):
            return self._advance()
        tok = self._peek()
        raise ParseError(msg, SourcePos(tok.line, tok.column))

    def _match(self, *kinds: TokType) -> bool:
        for k in kinds:
            if self._check(k):
                self._advance()
                return True
        return False

    def _check(self, kind: TokType) -> bool:
        if self._at_end():
            return False
        return self._peek().typ == kind

    def _check_next(self, kind: TokType) -> bool:
        if self.cur + 1 >= len(self.tokens):
            return False
        return self.tokens[self.cur + 1].typ == kind

    def _advance(self) -> Token:
        if not self._at_end():
            self.cur += 1
        return self._prev()

    def _at_end(self) -> bool:
        return self._peek().typ == TokType.EOF

    def _peek(self) -> Token:
        return self.tokens[self.cur]

    def _prev(self) -> Token:
        return self.tokens[self.cur - 1]
