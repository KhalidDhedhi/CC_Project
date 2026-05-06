from __future__ import annotations

import unittest

from nostalgic_calc.errors import SemanticError
from nostalgic_calc.lexer import Lexer
from nostalgic_calc.parser import Parser
from nostalgic_calc.semantic import SemanticAnalyzer


class SemanticTests(unittest.TestCase):
    def _analyze(self, src: str) -> None:
        program = Parser(Lexer().scan(src)).parse()
        SemanticAnalyzer().analyze(program)

    def test_valid_with_input_assignment_and_print(self) -> None:
        src = "INPUT A\nB = A + 2\nPRINT B\n"
        self._analyze(src)

    def test_valid_with_sqrt_and_percent(self) -> None:
        src = "INPUT X\nRATE = 10%\nY = sqrt(X) * (1 + RATE)\nPRINT Y\n"
        self._analyze(src)

    def test_undefined_variable_in_assignment(self) -> None:
        src = "TOTAL = PRICE + 1\nPRINT TOTAL\n"
        with self.assertRaises(SemanticError) as ctx:
            self._analyze(src)

        msg = str(ctx.exception)
        self.assertIn("Undefined variable 'PRICE'", msg)

    def test_undefined_variable_in_print(self) -> None:
        src = "PRINT Z\n"
        with self.assertRaises(SemanticError) as ctx:
            self._analyze(src)

        msg = str(ctx.exception)
        self.assertIn("Undefined variable 'Z'", msg)


if __name__ == "__main__":
    unittest.main()
