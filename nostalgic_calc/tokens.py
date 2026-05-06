from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class TokType(Enum):
    IDENT = auto()
    NUMBER = auto()
    INPUT = auto()
    PRINT = auto()
    SQRT = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    CARET = auto()
    ASSIGN = auto()
    PERCENT = auto()
    LPAREN = auto()
    RPAREN = auto()
    NEWLINE = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    typ: TokType
    lexeme: str
    line: int
    column: int
