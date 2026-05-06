from __future__ import annotations

import unittest

from nostalgic_calc.irgen import IRGenerator
from nostalgic_calc.lexer import Lexer
from nostalgic_calc.parser import Parser
from nostalgic_calc.semantic import SemanticAnalyzer


def build_ir(src: str):
    program = Parser(Lexer().scan(src)).parse()
    SemanticAnalyzer().analyze(program)
    return IRGenerator().generate(program)


class IRGenTests(unittest.TestCase):
    def test_input_assign_print_ir(self) -> None:
        src = "INPUT A\nSUM = A + 2\nPRINT SUM\n"
        ir = build_ir(src)
        ops = [q.op for q in ir.quads]
        self.assertIn("READ", ops)
        self.assertIn("ADD", ops)
        self.assertIn("MOV", ops)
        self.assertIn("WRITE", ops)

    def test_sqrt_percent_ir(self) -> None:
        src = "INPUT X\nRATE = 10%\nOUT = sqrt(X) * (1 + RATE)\nPRINT OUT\n"
        ir = build_ir(src)
        ops = [q.op for q in ir.quads]
        self.assertIn("SQRT", ops)
        self.assertIn("DIV", ops)
        self.assertIn("MUL", ops)

    def test_power_ir(self) -> None:
        src = "INPUT N\nP = (N + 1) ^ 2\nPRINT P\n"
        ir = build_ir(src)
        ops = [q.op for q in ir.quads]
        self.assertIn("POW", ops)


if __name__ == "__main__":
    unittest.main()
