from __future__ import annotations

import unittest

from nostalgic_calc.errors import LexError
from nostalgic_calc.lexer import Lexer
from nostalgic_calc.tokens import TokType


class LexerTests(unittest.TestCase):
    def test_keywords_are_case_insensitive(self) -> None:
        src = "input a\nPrInT a\n"
        toks = Lexer().scan(src)
        kinds = [t.typ for t in toks]
        self.assertEqual(
            kinds,
            [
                TokType.INPUT,
                TokType.IDENT,
                TokType.NEWLINE,
                TokType.PRINT,
                TokType.IDENT,
                TokType.NEWLINE,
                TokType.EOF,
            ],
        )

    def test_arithmetic_and_symbols(self) -> None:
        src = "X = sqrt(16) + 10% ^ 2 / 5 - 1\n"
        toks = Lexer().scan(src)
        kinds = [t.typ for t in toks]
        self.assertEqual(
            kinds,
            [
                TokType.IDENT,
                TokType.ASSIGN,
                TokType.SQRT,
                TokType.LPAREN,
                TokType.NUMBER,
                TokType.RPAREN,
                TokType.PLUS,
                TokType.NUMBER,
                TokType.PERCENT,
                TokType.CARET,
                TokType.NUMBER,
                TokType.SLASH,
                TokType.NUMBER,
                TokType.MINUS,
                TokType.NUMBER,
                TokType.NEWLINE,
                TokType.EOF,
            ],
        )

    def test_reports_invalid_character(self) -> None:
        with self.assertRaises(LexError) as ctx:
            Lexer().scan("A = 1 @ 2\n")
        msg = str(ctx.exception)
        self.assertIn("Invalid character", msg)
        self.assertIn("line 1", msg)
        self.assertIn("column 7", msg)


if __name__ == "__main__":
    unittest.main()

