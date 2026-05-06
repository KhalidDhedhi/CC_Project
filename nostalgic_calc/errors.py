from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SourcePos:
    line: int
    column: int


class NCalcError(Exception):
    def __init__(self, message: str, pos: SourcePos | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.pos = pos

    def __str__(self) -> str:
        if self.pos is None:
            return self.message
        return f"{self.message} at line {self.pos.line}, column {self.pos.column}"


class LexError(NCalcError):
    pass


class ParseError(NCalcError):
    pass


class SemanticError(NCalcError):
    pass


