from __future__ import annotations

import unittest

from nostalgic_calc.ast import AssignStmt, BinaryExpr, InputStmt, PercentExpr, PrintStmt, Program
from nostalgic_calc.errors import ParseError
from nostalgic_calc.lexer import Lexer
from nostalgic_calc.parser import Parser


class ParserTests(unittest.TestCase):
    def test_parses_input_assign_print_program(self) -> None:
        src = "INPUT A\nINPUT B\nSUM = A + B\nPRINT SUM\n"
        program = Parser(Lexer().scan(src)).parse()

        self.assertIsInstance(program, Program)
        self.assertEqual(len(program.lines), 4)
        self.assertIsInstance(program.lines[0], InputStmt)
        self.assertIsInstance(program.lines[1], InputStmt)
        self.assertIsInstance(program.lines[2], AssignStmt)
        self.assertIsInstance(program.lines[3], PrintStmt)

    def test_parses_percent_and_power(self) -> None:
        src = "RATE = 10%\nOUT = (1 + RATE) ^ 2\nPRINT OUT\n"
        program = Parser(Lexer().scan(src)).parse()

        assign_rate = program.lines[0]
        assign_out = program.lines[1]

        self.assertIsInstance(assign_rate, AssignStmt)
        self.assertIsInstance(assign_rate.expr, PercentExpr)

        self.assertIsInstance(assign_out, AssignStmt)
        self.assertIsInstance(assign_out.expr, BinaryExpr)
        self.assertEqual(assign_out.expr.op, "^")

    def test_reports_missing_closing_paren(self) -> None:
        src = "X = sqrt(9\nPRINT X\n"
        with self.assertRaises(ParseError) as ctx:
            Parser(Lexer().scan(src)).parse()

        msg = str(ctx.exception)
        self.assertIn("Expected ')'", msg)
        self.assertIn("line", msg)


if __name__ == "__main__":
    unittest.main()
