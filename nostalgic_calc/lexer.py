from __future__ import annotations

import re
from dataclasses import dataclass

from .errors import LexError, SourcePos
from .tokens import TokType, Token


@dataclass(frozen=True)
class _Rule:
    typ: TokType
    pattern: re.Pattern[str]


class Lexer:
    _rules: tuple[_Rule, ...] = (
        _Rule(TokType.NUMBER, re.compile(r"\d+(?:\.\d+)?")),
        _Rule(TokType.IDENT, re.compile(r"[A-Za-z_][A-Za-z0-9_]*")),
        _Rule(TokType.PLUS, re.compile(r"\+")),
        _Rule(TokType.MINUS, re.compile(r"-")),
        _Rule(TokType.STAR, re.compile(r"\*")),
        _Rule(TokType.SLASH, re.compile(r"/")),
        _Rule(TokType.CARET, re.compile(r"\^")),
        _Rule(TokType.ASSIGN, re.compile(r"=")),
        _Rule(TokType.PERCENT, re.compile(r"%")),
        _Rule(TokType.LPAREN, re.compile(r"\(")),
        _Rule(TokType.RPAREN, re.compile(r"\)")),
    )

    _keywords = {
        "INPUT": TokType.INPUT,
        "PRINT": TokType.PRINT,
        "SQRT": TokType.SQRT,
    }

    def scan(self, source: str) -> list[Token]:
        tokens: list[Token] = []
        i = 0
        line = 1
        col = 1

        while i < len(source):
            ch = source[i]

            if ch in " \t\r":
                i += 1
                col += 1
                continue

            if ch == "\n":
                tokens.append(Token(TokType.NEWLINE, "\\n", line, col))
                i += 1
                line += 1
                col = 1
                continue

            if source.startswith("//", i):
                while i < len(source) and source[i] != "\n":
                    i += 1
                    col += 1
                continue

            typ_lex = self._match(source, i)
            if typ_lex is None:
                raise LexError(f"Invalid character {ch!r}", SourcePos(line, col))

            typ, lexeme = typ_lex

            if typ == TokType.IDENT:
                upper = lexeme.upper()
                typ = self._keywords.get(upper, TokType.IDENT)

            tokens.append(Token(typ, lexeme, line, col))
            i += len(lexeme)
            col += len(lexeme)

        tokens.append(Token(TokType.EOF, "", line, col))
        return tokens

    def _match(self, source: str, i: int) -> tuple[TokType, str] | None:
        best: tuple[TokType, str] | None = None
        for rule in self._rules:
            m = rule.pattern.match(source, i)
            if m is None:
                continue
            lexeme = m.group(0)
            if best is None or len(lexeme) > len(best[1]):
                best = (rule.typ, lexeme)
        return best
